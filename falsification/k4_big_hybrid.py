#!/usr/bin/env python3
"""K4-big: hybrid with STRONG count memory — the plan's stop-rule gate.

From the plan (§5 Phase 0b, §7 stop rules):
  K4-big = HashNGramBaseline(order=5) fit on the FULL train split
  (~10.4 MB), neural net on 1 MiB. This gives the count-memory pathway
  far more data than K4's SimpleMemory(order=4) on 256 KiB, so the
  hybrid-vs-best-single comparison is no longer limited by a weak
  memory.

  Rule (plan §5 K4, unchanged): PASS if hybrid <= best_single - 0.05.
  STOP RULE: if K4-big FAILS that bar with this strong memory, the
  count-memory pathway adds < 0.05 bpb over the best single model, so
  the count-memory-dependent later tests (K25, K28, K30, K34) are
  skipped and the work is written up memory-only.

  KILL  if hybrid does not beat the best single at all (improvement <= 0)
  PASS  if mean improvement >= 0.05 (hybrid beats best single by >= 0.05)
  INCONCLUSIVE in between.

Data hygiene: memory fits on train_test_split(corpus, TEST)[0] (the
train side ONLY), the net trains on the first 1 MiB of that same train
side, and both are evaluated on the held-out test tail. The memory
therefore never sees the test bytes (no leakage), while still getting
~10x more training data than the net.

3 seeds (harness.SEEDS). The memory fit and its logits are
seed-independent (HashNGramBaseline is deterministic), so they are
computed once; only the net/hybrid training is re-run per seed.

Usage:
    uv run python falsification/k4_big_hybrid.py
"""

from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading, set_torch_threads

setup_threading(12)  # OMP/MKL/OPENBLAS/NUMEXPR=12 + macOS P-core QoS (before torch)

import math

import numpy as np
import torch

set_torch_threads(12)

from falsification.data import load_corpus, overlap_fraction, set_seed, train_test_split
from falsification.memory_model import HashNGramBaseline
from falsification.harness import SEEDS, base_payload, finish

# Reuse K4's audit-fixed hybrid/net/training pieces (they are memory-agnostic:
# the hybrid consumes PRECOMPUTED memory logits, so swapping SimpleMemory for
# HashNGramBaseline only changes how those logits are produced).
from falsification.k4_hybrid import (
    HybridModel, NetOnly, create_standard_model, train_and_eval,
)

TEST_BYTES = 256 * 1024        # held-out tail (same convention as K0)
NET_TRAIN_BYTES = 1024 * 1024  # net trains on 1 MiB (plan: "net on 1 MiB")
MEMORY_ORDER = 5               # HashNGramBaseline order (plan: "order=5")
PASS_MARGIN = 0.05

# K4-big is the registered suite reference and the #17 baseline (plan Task 3,
# N4); --tier wiring lands in slice 3c.
TIERS = ("smoke", "16k", "128k", "1m")


def precompute_mem_logits(mem: HashNGramBaseline, tokens: torch.Tensor) -> torch.Tensor:
    """Memory log-prob logits for every position, ALIGNED WITH THE NET.

    Position t predicts token t+1 (same target as the net's tied_logits),
    using the last `order` bytes tokens[t-order+1 : t+1] as context.
    Positions t < order-1 have no full context and get zeros (uniform).
    """
    n = tokens.shape[0]
    order = mem.order
    out = torch.zeros(n, 256)
    arr = np.frombuffer(tokens.numpy().tobytes(), dtype=np.uint8)
    for t in range(order - 1, n):
        ctx = arr[t - order + 1: t + 1]
        probs = mem.predict(ctx)
        out[t] = torch.log(torch.from_numpy(probs).float())
    return out


def memory_only_bpb(mem: HashNGramBaseline, test: bytes) -> float:
    """HashNGramBaseline bpb on held-out test bytes (K0 evaluation pattern)."""
    td = np.frombuffer(test, dtype=np.uint8)
    order = mem.order
    total_lp = 0.0
    n = 0
    for i in range(order, len(td)):
        total_lp += mem.log_prob(td[i - order: i], int(td[i]))
        n += 1
    return -total_lp / (n * math.log(2)) if n else float("inf")


def main() -> None:
    # Issue #17 task 3b guard (declaration only): run_all delivers the
    # requested tier through the FALSIFICATION_TIER env variable (plan
    # section 2.2). K4-big declares all four tiers, but long-tier execution
    # is not wired in this branch yet (that lands in slice 3c), so a request
    # beyond plain smoke is not applicable for now: write the result with
    # tier_status "not_applicable" and exit 3 (INCONCLUSIVE), never 0
    # (plan section 2.3). The guard runs before any corpus or training work.
    requested = [t.strip() for t in os.environ.get("FALSIFICATION_TIER", "smoke").split(",")]
    requested = [t for t in requested if t] or ["smoke"]
    if requested != ["smoke"]:
        first_long = next((t for t in requested if t != "smoke"), "smoke")
        finish(
            "k4_big_hybrid",
            {"test": "k4_big_hybrid",
             "requested_tiers": requested,
             "declared_tiers": list(TIERS)},
            "INCONCLUSIVE",
            "long-tier execution not wired yet in this branch; K4-big "
            "declares 16k/128k/1m per plan Task 3 — wiring lands in slice 3c",
            tier=first_long,
            tier_status="not_applicable",
        )
    print("=" * 70)
    print(f"K4-big: strong-memory hybrid  (order={MEMORY_ORDER}, "
          f"net={NET_TRAIN_BYTES:,}, seeds={list(SEEDS)})")
    print("=" * 70)

    t0 = time.time()
    corpus = load_corpus(100, 2600, 2701, 1342)
    train, test = train_test_split(corpus, TEST_BYTES)
    frac = overlap_fraction(train, test)
    print(f"  corpus {len(corpus):,} | train {len(train):,} / test {len(test):,} "
          f"| overlap {frac:.4f}")
    if frac > 0.01:
        print("  split hygiene broken — refusing to run")
        sys.exit(2)

    # --- Strong count memory: fit ONCE on the full train side (deterministic) ---
    mem = HashNGramBaseline(order=MEMORY_ORDER)
    t_fit = time.time()
    mem.fit(np.frombuffer(train, dtype=np.uint8))
    print(f"  HashNGramBaseline(order={MEMORY_ORDER}) fit on {len(train):,} B "
          f"({mem.memory_mb():.2f} MiB, {time.time() - t_fit:.0f}s)")

    mem_bpb = memory_only_bpb(mem, test)
    print(f"  Memory-only bpb (on test) = {mem_bpb:.4f}")

    # Net trains on the first 1 MiB of the train side.
    net_train = train[:NET_TRAIN_BYTES]
    net_train_tokens = torch.tensor(list(net_train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    # Memory logits for the net's train window + the test window (once).
    t_pre = time.time()
    print("  Precomputing aligned memory logits (net-train + test) ...")
    mem_train_logits = precompute_mem_logits(mem, net_train_tokens)
    mem_test_logits = precompute_mem_logits(mem, test_tokens)
    mem_zeros_train = torch.zeros(net_train_tokens.shape[0], 256)
    mem_zeros_test = torch.zeros(test_tokens.shape[0], 256)
    print(f"    precompute {time.time() - t_pre:.0f}s")

    per_seed = []
    for seed in SEEDS:
        print(f"\n  --- seed {seed} ---")
        set_seed(seed)
        torch.manual_seed(seed)

        # Net-only baseline (1 MiB).
        t_net = time.time()
        torch.manual_seed(seed)
        net_model = NetOnly(create_standard_model())
        net_res = train_and_eval(net_model, net_train_tokens, test_tokens,
                                 mem_zeros_train, mem_zeros_test)
        net_s = time.time() - t_net

        # Hybrid (net 1 MiB + strong memory logits).
        t_hy = time.time()
        torch.manual_seed(seed)
        hybrid_model = HybridModel(create_standard_model(), mem)
        hy_res = train_and_eval(hybrid_model, net_train_tokens, test_tokens,
                                mem_train_logits, mem_test_logits)
        hy_s = time.time() - t_hy
        gate_alpha = torch.sigmoid(hybrid_model.gate).item()

        best_single = min(mem_bpb, net_res["bpb"])
        improvement = best_single - hy_res["bpb"]
        per_seed.append({
            "seed": seed,
            "mem_bpb": mem_bpb,
            "net_bpb": net_res["bpb"],
            "hybrid_bpb": hy_res["bpb"],
            "best_single": best_single,
            "improvement": improvement,
            "gate_alpha": round(gate_alpha, 4),
            "net_s": round(net_s, 1),
            "hybrid_s": round(hy_s, 1),
        })
        print(f"    net={net_res['bpb']:.4f} | hybrid={hy_res['bpb']:.4f} | "
              f"best_single={best_single:.4f} | improvement={improvement:+.4f} "
              f"| gate α={gate_alpha:.3f}")

    elapsed = time.time() - t0

    def mean(key):
        vals = [r[key] for r in per_seed]
        return sum(vals) / len(vals)

    mean_improvement = mean("improvement")
    mean_net = mean("net_bpb")
    mean_hybrid = mean("hybrid_bpb")

    if mean_improvement >= PASS_MARGIN:
        verdict = "PASS"
        reason = f"hybrid beats best single by {mean_improvement:+.4f} >= {PASS_MARGIN}"
    elif mean_improvement <= 0.0:
        verdict = "KILL"
        reason = f"hybrid does not beat best single ({mean_improvement:+.4f} <= 0)"
    else:
        verdict = "INCONCLUSIVE"
        reason = (f"improvement {mean_improvement:+.4f} in (0, {PASS_MARGIN}) — "
                  f"strong memory adds less than the {PASS_MARGIN} bar")

    stop_rule = mean_improvement < PASS_MARGIN
    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  memory-only={mem_bpb:.4f} | net={mean_net:.4f} | hybrid={mean_hybrid:.4f}")
    print(f"  mean improvement over best single: {mean_improvement:+.4f} bpb")
    print(f"  PASS if >= {PASS_MARGIN} | KILL if <= 0")
    if stop_rule:
        print(f"  STOP RULE: strong memory adds < {PASS_MARGIN} bpb -> "
              f"skip K25/K28/K30/K34, write up memory-only")

    payload = base_payload(
        "k4_big_hybrid",
        "Hybrid with strong count memory (HashNGramBaseline order=5 on full "
        "train split) + net on 1 MiB; the plan's stop-rule gate (§5 K4)",
        ["§12 H10"],
        list(SEEDS), NET_TRAIN_BYTES, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "memory_order": MEMORY_ORDER,
        "memory_train_bytes": len(train),
        "memory_mib": round(mem.memory_mb(), 2),
        "net_train_bytes": NET_TRAIN_BYTES,
        "memory_only_bpb": mem_bpb,
        "mean_net_bpb": mean_net,
        "mean_hybrid_bpb": mean_hybrid,
        "mean_improvement": mean_improvement,
        "per_seed": [{k: (round(v, 4) if isinstance(v, float) else v)
                      for k, v in r.items()} for r in per_seed],
        "pass_margin": PASS_MARGIN,
        "stop_rule_triggered": stop_rule,
        "overlap_fraction": round(frac, 4),
        "elapsed_s": round(elapsed, 1),
    }
    finish("k4_big_hybrid", payload, verdict, reason)


if __name__ == "__main__":
    main()