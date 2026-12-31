#!/usr/bin/env python3
"""K1: Count cap / decay at topic switch — bounded count tables.

From the plan (§14 V7, §5 Phase 0b): does per-slot count decay (caps) let
a bounded count table adapt faster after a real topic switch?

Phase 0b rewrite (plan §5). The 2026-12-27 review version used a
spike/recovery criterion; the plan replaces it with an average-bpb gain
over controlled cap arms and switch-pair "seeds":

  - Arms: per-slot count cap C in {30, 60, 120, 255, inf}. Table size is
    held CONSTANT (50K contexts/order) so only the decay policy varies.
  - Seeds = the plan's three topic-switch pairs (K12 does the full V7
    sweep): Shakespeare->novels, novels->Shakespeare, War and
    Peace->code. Each pair is one "seed".
  - gain = avg_bpb(inf) - avg_bpb(best cap) over domain B, per pair.
    PASS if mean gain >= 0.005 and above noise; KILL if every capped arm
    is >= the uncapped arm (mean gain <= 0); else INCONCLUSIVE. Spike
    existence is REPORTED but is not the verdict.
  - Confound logged: CountMemory eviction at 50,000 contexts is itself a
    forgetting mechanism, so evictions are logged per window.

Memory stays ACTIVE ONLINE across the boundary: domain A warms the table
(record only), then domain B is eval-then-record per byte in one
continuous stream (context carries over). Window bpb divides by the
window's ACTUAL token count (the original audit bug divided by a fixed
1 MiB, producing -7 bpb spikes).

Usage:
    uv run python falsification/k1_count_cap_decay.py
"""

from __future__ import annotations

import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading

setup_threading(12)  # OMP/MKL/OPENBLAS/NUMEXPR=12 + macOS P-core QoS

from falsification.data import load_book, load_code_corpus, load_corpus, overlap_fraction
from falsification.harness import base_payload, decide, finish, paired_gain
from falsification.memory_model import CountMemory

TABLE_CONTEXTS = 50_000   # FIXED across arms — only the decay policy varies
MAX_ORDERS = 6
WINDOW_BYTES = 64 * 1024
CAPS = (30, 60, 120, 255)  # per-slot count caps; None (inf) is the control
PASS_GAIN = 0.005          # plan §5 K1: PASS if mean gain >= 0.005 + above noise
CODE_BYTES = 4 * 1024 * 1024

# Memory/C test — smoke only per plan §2.3 (issue #17).
TIERS = ("smoke",)


def switch_pairs() -> list[tuple[str, bytes, bytes]]:
    """The plan's three topic-switch pairs, used as K1's 'seeds' (§5 K1)."""
    shakespeare = load_book(100)
    novels = load_corpus(2600, 2701, 1342)
    war_peace = load_book(2600)
    code, _meta = load_code_corpus(max_bytes=CODE_BYTES)
    return [
        ("shakespeare->novels", shakespeare, novels),
        ("novels->shakespeare", novels, shakespeare),
        ("war_and_peace->code", war_peace, code),
    ]


def run_arm(domain_a: bytes, domain_b: bytes, count_cap: int | None,
            arm_name: str) -> dict:
    """One count-cap arm: warm on A (record only), eval-then-record on B."""
    memory = CountMemory(
        max_contexts=TABLE_CONTEXTS, max_orders=MAX_ORDERS,
        smoothing=1.0, count_cap=count_cap,
    )

    # Phase 1: warm on domain A (record only).
    t0 = time.time()
    context: list[int] = []
    for byte in domain_a:
        if context:
            memory.record(context, byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
    warm_s = time.time() - t0
    warm_evict = memory.evict_count

    # Phase 2: continuous stream into domain B — eval-then-record.
    t0 = time.time()
    windows: list[dict] = []
    window_lp = 0.0
    window_tokens = 0
    total_lp = 0.0
    total_tokens = 0
    evict_at_window_start = memory.evict_count

    for i, byte in enumerate(domain_b):
        if context:
            lp = memory.log_prob(context, byte)
            total_lp += lp
            total_tokens += 1
            window_lp += lp
            window_tokens += 1
        memory.record(context, byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]

        if window_tokens >= WINDOW_BYTES or i == len(domain_b) - 1:
            if window_tokens > 0:
                windows.append({
                    "window": len(windows),
                    "bpb": round(-window_lp / (window_tokens * math.log(2)), 4),
                    "tokens": window_tokens,
                    "evictions": memory.evict_count - evict_at_window_start,
                })
                evict_at_window_start = memory.evict_count
            window_lp = 0.0
            window_tokens = 0

    eval_s = time.time() - t0
    avg_bpb = -total_lp / (total_tokens * math.log(2)) if total_tokens else float("inf")

    # Spike: worst window minus the domain-B average (reported, not verdict).
    bpbs = [w["bpb"] for w in windows]
    max_spike = max(bpbs) - avg_bpb if bpbs else 0.0
    total_evict = memory.evict_count - warm_evict

    print(f"    {arm_name:>8s}: avg={avg_bpb:.4f} | first={bpbs[0]:.4f} | "
          f"spike={max_spike:.4f} | evict={total_evict:,} | "
          f"({warm_s:.0f}s warm, {eval_s:.0f}s eval)")

    return {
        "count_cap": count_cap if count_cap is not None else "inf",
        "avg_bpb": round(avg_bpb, 4),
        "first_window_bpb": bpbs[0] if bpbs else None,
        "max_spike": round(max_spike, 4),
        "total_evictions": total_evict,
        "n_windows": len(windows),
        "windows": windows,
        "warm_s": round(warm_s, 1),
        "eval_s": round(eval_s, 1),
    }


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
            "k1_count_cap_decay",
            {"test": "k1_count_cap_decay",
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
    print("K1: Count cap / decay at topic switch (plan §5: gain over cap arms)")
    print("=" * 70)

    t_start = time.time()
    pairs = switch_pairs()
    results: dict[tuple[str, str], dict] = {}

    for pair_name, domain_a, domain_b in pairs:
        frac = overlap_fraction(domain_a, domain_b)
        print(f"\n  --- switch pair: {pair_name} ---")
        print(f"    A={len(domain_a):,} B={len(domain_b):,} | "
              f"A/B overlap {frac:.4f} | table {TABLE_CONTEXTS:,}/order")
        for cap in list(CAPS) + [None]:
            arm = f"cap={cap}" if cap is not None else "cap=inf"
            results[(pair_name, arm)] = run_arm(domain_a, domain_b, cap, arm)

    # Per-pair gain = avg_bpb(inf) - avg_bpb(best cap).
    per_pair = []
    for pair_name, _, _ in pairs:
        inf_bpb = results[(pair_name, "cap=inf")]["avg_bpb"]
        cap_bpbs = {c: results[(pair_name, f"cap={c}")]["avg_bpb"] for c in CAPS}
        best_cap = min(cap_bpbs, key=cap_bpbs.get)
        best_bpb = cap_bpbs[best_cap]
        per_pair.append({
            "pair": pair_name,
            "inf_bpb": inf_bpb,
            "best_cap": best_cap,
            "best_cap_bpb": best_bpb,
            "gain": round(inf_bpb - best_bpb, 4),
            "all_cap_bpbs": cap_bpbs,
        })
        print(f"\n  {pair_name}: inf={inf_bpb:.4f} | best cap={best_cap} "
              f"({best_bpb:.4f}) | gain={inf_bpb - best_bpb:+.4f}")

    gain = paired_gain([p["inf_bpb"] for p in per_pair],
                       [p["best_cap_bpb"] for p in per_pair])
    verdict, reason = decide(gain, pass_at=PASS_GAIN, kill_below=0.0)

    print(f"\n{'=' * 70}")
    print("AGGREGATE (across switch pairs)")
    print("=" * 70)
    print(f"  mean gain (inf - best cap): {gain['mean']:+.4f} bpb "
          f"(std {gain['std']:.4f}, above_noise={gain['above_noise']})")
    print(f"  PASS if gain >= {PASS_GAIN} + above noise | KILL if gain <= 0")

    elapsed = time.time() - t_start
    payload = base_payload(
        "k1_count_cap_decay",
        "Per-slot count caps vs uncapped at topic switches; avg-bpb gain "
        "verdict (plan §5 rewrite; spike now reported-only)",
        ["§14 V7"],
        [0, 1, 2],  # three switch pairs are the 'seeds'
        sum(len(a) + len(b) for _, a, b in pairs),
        sum(len(b) for _, _, b in pairs),
    )
    payload |= {
        "size": "full two-domain corpora (no 256k/1m split for memory tests)",
        "switch_pairs": [
            {"pair": p["pair"], "inf_bpb": p["inf_bpb"], "best_cap": p["best_cap"],
             "best_cap_bpb": p["best_cap_bpb"], "gain": p["gain"],
             "all_cap_bpbs": p["all_cap_bpbs"]}
            for p in per_pair
        ],
        "caps": list(CAPS) + ["inf"],
        "table_contexts": TABLE_CONTEXTS,
        "mean_gain": gain["mean"],
        "gain_std": gain["std"],
        "above_noise": gain["above_noise"],
        "pass_gain_threshold": PASS_GAIN,
        "max_spike_report_only": max(r["max_spike"] for r in results.values()),
        "evictions_note": ("CountMemory eviction at 50K contexts is itself a "
                           "forgetting mechanism; per-window evictions logged."),
        "per_arm": {
            f"{pair}|{arm}": {k: v for k, v in r.items() if k != "windows"}
            for (pair, arm), r in results.items()
        },
        "window_series": {
            f"{pair}|{arm}": r["windows"] for (pair, arm), r in results.items()
        },
        "elapsed_s": elapsed,
    }
    finish("k1_count_cap_decay", payload, verdict, reason)


if __name__ == "__main__":
    main()