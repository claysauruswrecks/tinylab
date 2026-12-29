#!/usr/bin/env python3
"""K1: Count cap / decay at topic switch — bounded count tables.

Tests whether per-slot count decay (caps) lets a bounded count table
adapt faster after a real topic switch. From §14 V7: counting
memory 'forgives' topic switches because old counts decay.
(Citation corrected 2026-12-29: the old docstring said §13 H8 (J13);
decay/count-caps is §14 V7.)

FIXED per the 2026-12-27 falsification audit. The original version had
three independent bugs:
  1. Data: two synthetic blocks (~700 B each) repeated to 4 MB, and
     both "topics" were slices of the same pool; the declared switch
     position (len//3) was not even at the train/eval boundary (len//2).
  2. Hypothesis: the "caps" (60/120/inf) were passed as max_contexts —
     TABLE SIZE — not per-slot count caps. Count decay was never
     actually tested.
  3. Metric: each window's log-prob was divided by a fixed 1 MiB
     (window_bytes), including the short final window, and the average
     by (len - len(context)) — producing spikes around -7 bpb.

Fixed protocol:
  - Real two-domain corpus (data.two_domain_split): domain A =
    Shakespeare (~5.4 MB), domain B = three novels (~5.2 MB), >4 MB
    per side as the plan requires.
  - Memory stays ACTIVE ONLINE across the boundary: domain A warms the
    table (record only), then domain B is eval-then-record per byte in
    one continuous stream (context carries over).
  - TRUE per-slot count halving via CountMemory(count_cap=C). Table
    size is held CONSTANT across arms (50K contexts/order) so only the
    decay policy varies.
  - Window bpb divides by the window's ACTUAL token count.
  - Windows: 64 KB over domain B (~82 windows).

Verdict (2026-12-27 review fix — directional):
  Precondition (the plan's original check): at least one arm must
  spike > 0.02 bpb at the switch. If NO arm spikes there is no
  switch shock to forgive and the hypothesis is moot -> KILL.
  Directional check (missing from the original criterion): some
  capped arm must beat the uncapped control (cap=inf) on post-switch
  adaptation — strictly smaller max_spike, OR strictly earlier
  recovery with avg bpb within DECAY_QUALITY_TOL of the control (a
  faster recovery to a much worse plateau is stabilizing at a lower
  ceiling, not helping). Otherwise -> KILL.
  Rationale: the original criterion tested only spike EXISTENCE, so
  it PASSed even when the uncapped control dominated every capped arm
  on both average bpb and spike (review, 2026-12-27).

Usage:
    uv run python falsification/k1_count_cap_decay.py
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

from falsification.data import overlap_fraction, set_seed, two_domain_split
from falsification.memory_model import CountMemory

SEED = 42
TABLE_CONTEXTS = 50_000  # FIXED across arms — only the decay policy varies
WINDOW_BYTES = 64 * 1024
MAX_ORDERS = 6
SPIKE_THRESHOLD = 0.02
RECOVERY_TOLERANCE = 0.05  # bpb above tail mean that still counts as "recovered"
TAIL_WINDOWS = 8  # windows averaged for the domain-B tail baseline
DECAY_QUALITY_TOL = 0.05  # max avg-bpb gap vs control for a "recovering" cap to count


def run_arm(
    domain_a: bytes,
    domain_b: bytes,
    count_cap: int | None,
    arm_name: str,
) -> dict:
    """Run one count-cap arm: warm on A, eval-then-record across B."""
    memory = CountMemory(
        max_contexts=TABLE_CONTEXTS,
        max_orders=MAX_ORDERS,
        smoothing=1.0,
        count_cap=count_cap,
    )

    # Phase 1: warm the table on domain A (record only, no eval).
    t0 = time.time()
    context: list[int] = []
    for byte in domain_a:
        if context:
            memory.record(context, byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
    warm_s = time.time() - t0

    # Phase 2: continuous stream into domain B — eval-then-record.
    # Context carries over the boundary (one continuous stream).
    t0 = time.time()
    windows: list[dict] = []
    window_lp = 0.0
    window_tokens = 0
    total_lp = 0.0
    total_tokens = 0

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
                })
            window_lp = 0.0
            window_tokens = 0

    eval_s = time.time() - t0
    avg_bpb = -total_lp / (total_tokens * math.log(2)) if total_tokens else float("inf")

    # Spike: worst window minus the domain-B average (criterion unchanged).
    bpbs = [w["bpb"] for w in windows]
    max_spike = max(bpbs) - avg_bpb if bpbs else 0.0

    # Recovery: first window from which the next TAIL_WINDOWS windows all
    # sit within RECOVERY_TOLERANCE of the domain-B tail mean.
    tail_mean = sum(bpbs[-TAIL_WINDOWS:]) / min(TAIL_WINDOWS, len(bpbs)) if bpbs else 0.0
    recovery = None
    for w in range(len(bpbs)):
        lookahead = bpbs[w : w + TAIL_WINDOWS]
        if all(b <= tail_mean + RECOVERY_TOLERANCE for b in lookahead):
            recovery = w
            break

    print(f"    {arm_name}: avg={avg_bpb:.4f} | first={bpbs[0]:.4f} | "
          f"tail={tail_mean:.4f} | spike={max_spike:.4f} | "
          f"recovery@window {recovery} | ({warm_s:.0f}s warm, {eval_s:.0f}s eval)")

    return {
        "count_cap": count_cap if count_cap is not None else "inf",
        "table_contexts": TABLE_CONTEXTS,
        "avg_bpb": round(avg_bpb, 4),
        "first_window_bpb": bpbs[0] if bpbs else None,
        "tail_mean_bpb": round(tail_mean, 4),
        "max_spike": round(max_spike, 4),
        "recovery_window": recovery,
        "n_windows": len(windows),
        "windows": windows,
        "warm_s": round(warm_s, 1),
        "eval_s": round(eval_s, 1),
    }


def main() -> None:
    print("=" * 70)
    print("K1: Count cap / decay at topic switch")
    print("=" * 70)
    set_seed(SEED)

    domain_a, domain_b = two_domain_split()
    frac = overlap_fraction(domain_a, domain_b)
    print(f"  Domain A (warmup): {len(domain_a):,} bytes (Shakespeare)")
    print(f"  Domain B (eval):   {len(domain_b):,} bytes (3 novels)")
    print(f"  A/B overlap (32-byte windows): {frac:.4f}")
    print(f"  Table size FIXED at {TABLE_CONTEXTS:,} contexts/order across arms")

    arms = {
        "cap=60": 60,
        "cap=120": 120,
        "cap=inf": None,  # no per-slot decay — the control arm
    }

    results = {}
    for name, cap in arms.items():
        results[name] = run_arm(domain_a, domain_b, cap, name)

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    for name, r in results.items():
        rec = r["recovery_window"]
        rec_s = f"{rec * WINDOW_BYTES / 1024:.0f} KB into B" if rec is not None else "never"
        print(f"  {name:>8s}: avg bpb={r['avg_bpb']:.4f} | spike={r['max_spike']:.4f} | "
              f"recovered: {rec_s}")

    # Verdict (2026-12-27 review fix — directional). The original
    # criterion only asked "does any arm spike > 0.02 at the switch?" —
    # an existence test that always PASSed, even when the uncapped
    # control dominated every capped arm on average bpb AND spike.
    control = results["cap=inf"]
    capped = {k: v for k, v in results.items() if k != "cap=inf"}

    any_spike = max(r["max_spike"] for r in results.values()) > SPIKE_THRESHOLD

    def beats_on_spike(r: dict) -> bool:
        return r["max_spike"] < control["max_spike"]

    def beats_on_recovery(r: dict) -> bool:
        if r["recovery_window"] is None:
            return False
        if control["recovery_window"] is None:
            return True  # control never recovered; any recovery is a gain
        earlier = r["recovery_window"] < control["recovery_window"]
        comparable = r["avg_bpb"] <= control["avg_bpb"] + DECAY_QUALITY_TOL
        return earlier and comparable

    spike_gain = any(beats_on_spike(r) for r in capped.values())
    recovery_gain = any(beats_on_recovery(r) for r in capped.values())
    decay_helps = spike_gain or recovery_gain
    kill = (not any_spike) or (not decay_helps)

    print(f"\n  Max spike across all arms: "
          f"{max(r['max_spike'] for r in results.values()):.4f}")
    print(f"  Precondition (some arm spikes > {SPIKE_THRESHOLD}): "
          f"{'yes' if any_spike else 'NO'}")
    print("  Directional check (a cap beats cap=inf on adaptation):")
    print(f"    spike gain (cap spike < {control['max_spike']:.4f}): "
          f"{'yes' if spike_gain else 'no'}")
    print(f"    recovery gain (earlier + avg within {DECAY_QUALITY_TOL}): "
          f"{'yes' if recovery_gain else 'no'}")
    print(f"  Verdict criterion: {'PASS' if not kill else 'KILL'}")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k1_count_cap_decay.json"

    output = {
        "test": "k1_count_cap_decay",
        "description": "Per-slot count decay at a real topic boundary (audit-fixed)",
        "seed": SEED,
        "domain_a_bytes": len(domain_a),
        "domain_b_bytes": len(domain_b),
        "ab_overlap_fraction": round(frac, 4),
        "table_contexts": TABLE_CONTEXTS,
        "window_bytes": WINDOW_BYTES,
        "spike_threshold": SPIKE_THRESHOLD,
        "results": {
            name: {k: v for k, v in r.items() if k != "windows"}
            for name, r in results.items()
        },
        "window_series": {name: r["windows"] for name, r in results.items()},
        "verdict": "KILL" if kill else "PASS",
        "verdict_detail": {
            "any_spike": any_spike,
            "spike_gain": spike_gain,
            "recovery_gain": recovery_gain,
            "decay_helps": decay_helps,
            "control_arm": "cap=inf",
            "quality_tolerance": DECAY_QUALITY_TOL,
        },
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if not any_spike:
        print("\n  VERDICT: KILL — no arm spikes > 0.02 bpb at the switch.")
        print("  There is no switch shock to forgive; the decay hypothesis is moot.")
        sys.exit(1)
    if kill:
        print("\n  VERDICT: KILL — decay does not help: no capped arm beats the")
        print(f"  uncapped control (spike {control['max_spike']:.4f}, "
              f"avg {control['avg_bpb']:.4f}) on switch shock,")
        print("  or on recovery at comparable average quality.")
        sys.exit(1)
    print("\n  VERDICT: PASS — decay helps: a capped arm beats the uncapped control")
    print("  on switch shock, or on recovery at comparable average quality.")
    sys.exit(0)


if __name__ == "__main__":
    main()