#!/usr/bin/env python3
"""K0: Memory-only baseline — counting memory on real held-out text.

Tests whether a counting memory can reach the neural-net threshold
(<= 2.0 bpb) on held-out text.

FIXED per the 2026-12-27 falsification audit. The original version
repeated two short synthetic blocks (~450 B prose + ~250 B code) to
fill 2 MB, so train and test were duplicates and the memory scored an
impossible 0.6222 bpb at EVERY table size (0.26 -> 28 MiB) — the
smoking gun that all four verdicts were invalid.

Two lines, one split (disjoint by construction, verified via
data.overlap_fraction):

  Line 1 (PRIMARY — the hypothesis): HashNGramBaseline, the ground-truth
    hashed counting model (memory_model.py calls it the "ground truth
    baseline for counting memory tests"). Fixed 10.4 MB train, memory
    budget varied by max order (measured mem_bytes: 0.05 / 0.48 / 2.79 /
    11.18 / 33.54 MiB for orders 1-5). Kill if the LARGEST budget
    (>28 MiB class) exceeds 2.0 bpb. Audit reference: real English with
    a hashed counting model scores ~1.77 bpb at 28 MiB; expected
    1.7-1.9 bpb.

  Line 2 (SECONDARY — the bounded online system): CountMemory at four
    table caps (5K / 20K / 70K / 500K contexts per order), same split,
    streamed online. Reported for its trajectory; NOT the kill line.
    CountMemory is a different system from Line 1 (online bounded table
    with sum-mixing + add-1 smoothing vs exact hashed counts with
    adaptive mixing). Its gap to Line 1 (~0.7 bpb measured) is a
    mixing-scheme finding, not a verdict on the counting-memory
    hypothesis. The old "28 MiB" label was fictional for CountMemory
    (Python dict overhead makes the real footprint far larger), so
    Line 2 reports context counts, not MiB.

Usage:
    uv run python falsification/k0_memory_baseline.py
"""

from __future__ import annotations

# Set threading BEFORE importing torch
import os

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import json
import math
import sys
import time
from pathlib import Path

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from falsification.data import load_corpus, overlap_fraction, set_seed, train_test_split
from falsification.harness import finish
from falsification.memory_model import CountMemory, HashNGramBaseline

SEED = 42
TEST_BYTES = 256 * 1024  # held-out tail of the corpus
KILL_BPB = 2.0  # neural-net threshold from the plan

# Memory/C test — smoke only per plan §2.3 (issue #17).
TIERS = ("smoke",)


def run_line1(train: bytes, test: bytes) -> dict:
    """Primary line: HashNGramBaseline at increasing memory budgets.

    Memory budget is varied by max context order on a FIXED training
    set, so bpb differences are attributable to memory size, not data
    seen. mem_bytes is measured (numpy table sizes), not assumed.
    """
    print("  Line 1: HashNGramBaseline (ground-truth hashed counting model)")
    data = np.frombuffer(train, dtype=np.uint8)
    td = np.frombuffer(test, dtype=np.uint8)

    results = {}
    for order in range(1, 6):
        t0 = time.time()
        model = HashNGramBaseline(order=order)
        model.fit(data)
        fit_s = time.time() - t0

        t0 = time.time()
        total_lp = 0.0
        for i in range(order, len(td)):
            total_lp += model.log_prob(td[i - order : i], int(td[i]))
        n = len(td) - order
        bpb = -total_lp / (n * math.log(2))
        eval_s = time.time() - t0

        mem_mib = model.memory_mb()
        results[f"order_{order}"] = {
            "order": order,
            "mem_mib": round(mem_mib, 2),
            "bpb": round(bpb, 4),
            "fit_s": round(fit_s, 1),
            "eval_s": round(eval_s, 1),
        }
        print(f"    order {order}: {mem_mib:7.2f} MiB | bpb = {bpb:.4f} | "
              f"(fit {fit_s:.1f}s, eval {eval_s:.1f}s)")
    return results


def run_line2(train: bytes, test: bytes) -> dict:
    """Secondary line: CountMemory bounded online tables at four caps.

    Same disjoint split as Line 1. Trajectory only — see module
    docstring for why this line does not carry the kill criterion.
    """
    print("\n  Line 2: CountMemory (bounded online table, sum-mixing)")
    caps = [
        ("5K contexts", 5_000),
        ("20K contexts", 20_000),
        ("70K contexts", 70_000),
        ("500K contexts", 500_000),
    ]

    results = {}
    for name, max_ctx in caps:
        t0 = time.time()
        memory = CountMemory(max_contexts=max_ctx, max_orders=6, smoothing=1.0)

        # Train: stream online (record only)
        context: list[int] = []
        for byte in train:
            if context:
                memory.record(context, byte)
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]

        # Test: held-out bytes, context carried across the whole test
        context = []
        total_lp = 0.0
        n_tokens = 0
        for byte in test:
            if context:
                total_lp += memory.log_prob(context, byte)
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]
            n_tokens += 1

        elapsed = time.time() - t0
        bpb = -total_lp / (n_tokens * math.log(2)) if n_tokens else float("inf")
        results[name] = {
            "max_contexts": max_ctx,
            "bpb": round(bpb, 4),
            "table_sizes": memory.table_sizes(),
            "elapsed_s": round(elapsed, 1),
        }
        print(f"    {name:>13s}: bpb = {bpb:.4f} | tables = {memory.table_sizes()} | "
              f"{elapsed:.0f}s")
    return results


def main() -> None:
    # Issue #17 task 3a guard: run_all delivers the requested tier through
    # the FALSIFICATION_TIER env variable (plan section 2.2). This test
    # declares smoke only (TIERS above), so a request for any other tier
    # is not applicable: write the result with tier_status "not_applicable"
    # and exit 3 (INCONCLUSIVE), never 0 (plan section 2.3). The guard runs
    # before any corpus or training work.
    requested = [t.strip() for t in os.environ.get("FALSIFICATION_TIER", "smoke").split(",")]
    requested = [t for t in requested if t] or ["smoke"]
    if requested != ["smoke"]:
        first_long = next((t for t in requested if t != "smoke"), "smoke")
        finish(
            "k0_memory_baseline",
            {"test": "k0_memory_baseline",
             "requested_tiers": requested,
             "declared_tiers": list(TIERS)},
            "INCONCLUSIVE",
            "requested tier(s) " + ",".join(requested) + " are not declared "
            "by this test; it declares smoke only per plan section 2.3 "
            "(issue #17)",
            tier=first_long,
            tier_status="not_applicable",
        )
    print("=" * 70)
    print("K0: Memory-only baseline — counting memory on real held-out text")
    print("=" * 70)
    set_seed(SEED)

    corpus = load_corpus(100, 2600, 2701, 1342)
    train, test = train_test_split(corpus, TEST_BYTES)
    frac = overlap_fraction(train, test)
    print(f"  Corpus: {len(corpus):,} bytes | train {len(train):,} / test {len(test):,}")
    print(f"  Train/test overlap (32-byte windows): {frac:.4f} (audit found 1.000)")
    if frac > 0.01:
        print("  WARNING: split hygiene broken — refusing to run")
        sys.exit(2)

    t0 = time.time()
    line1 = run_line1(train, test)
    line2 = run_line2(train, test)
    elapsed = time.time() - t0

    # Verdict: kill line is Line 1's LARGEST memory budget (>28 MiB class).
    largest = max(line1.values(), key=lambda r: r["mem_mib"])
    bpb_largest = largest["bpb"]
    kill = bpb_largest > KILL_BPB

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Line 1 largest budget: order {largest['order']} "
          f"({largest['mem_mib']} MiB) -> {bpb_largest:.4f} bpb")
    in_window = 1.7 <= bpb_largest <= 1.9
    print(f"  Audit verification window (1.7-1.9 bpb): {'HIT' if in_window else 'MISS'}")
    print(f"  Kill threshold: > {KILL_BPB} bpb at largest budget")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k0_memory_baseline.json"

    output = {
        "test": "k0_memory_baseline",
        "description": "Counting memory on real held-out text (audit-fixed)",
        "seed": SEED,
        "corpus_bytes": len(corpus),
        "train_bytes": len(train),
        "test_bytes": len(test),
        "overlap_fraction": round(frac, 4),
        "line1_hash_ngram": line1,
        "line2_count_memory": line2,
        "kill_line": "line1 largest budget (HashNGramBaseline)",
        "bpb_largest_budget": bpb_largest,
        "kill_threshold": KILL_BPB,
        "kill": kill,
        "audit_window_hit": in_window,
        "elapsed_s": round(elapsed, 1),
    }
    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — counting memory reaches {bpb_largest:.4f} bpb "
              f"at the largest budget (> {KILL_BPB}). The bet fails.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — counting memory reaches {bpb_largest:.4f} bpb "
              f"at the largest budget (<= {KILL_BPB}).")
        sys.exit(0)


if __name__ == "__main__":
    main()