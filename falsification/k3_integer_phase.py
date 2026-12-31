#!/usr/bin/env python3
"""K3: Integer phase arithmetic — exact Z256 wraparound.

From the plan (§12 H4, §5 Phase 0b):
  Does Z256 integer phase arithmetic (mod 256 addition) preserve phase
  information exactly over many rotations, unlike float which drifts?

  Phase 1 — math gate (unchanged): 1M rotations by 37/256 turn. Integer
  drift must be EXACTLY 0 (asserted); float32 drift measured over the
  non-dyadic step the neural arm actually uses.

  Phase 2 — neural (signed gap, plan §5 fix): the 2026-12-28 run used
  `gap = abs(z256 - float)`, which KILLed a mechanism that WON by 0.4287
  (direction-blind). This revision uses the SIGNED gap:

      gap = bpb_z256 - bpb_float          (negative = Z256 better)

      KILL  if mean gap > +0.05   (Z256 worse)
      PASS  if mean gap <= +0.03  (§12 H4 prediction)
      INCONCLUSIVE in between.

  Today's -0.4287 is a PASS under the signed rule. A reported-only
  "int256 magnitude 4-bit" arm (H4 spec: magnitudes are 4-bit) is also
  run and logged; it does not affect the verdict.

  Math part is a hard gate: integer drift must be exactly 0.

3 seeds (harness.SEEDS). --size 256k is the comparability protocol; the
default --size 1m is the plan's verdict size for K3.

FIXED per the 2026-12-27 falsification audit (data leakage, non-causal
recurrence) — see git history. This revision replaces the direction-blind
abs() verdict with the plan's signed gap.

Usage:
    uv run python falsification/k3_integer_phase.py                 # verdict: 1 MiB, 3 seeds
    uv run python falsification/k3_integer_phase.py --size 256k     # comparability
"""

from __future__ import annotations

import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading, set_torch_threads

setup_threading(12)  # OMP/MKL/OPENBLAS/NUMEXPR=12 + macOS P-core QoS (before torch)

import numpy as np
import torch

set_torch_threads(12)  # intra-op parallelism across the 12 performance cores

from falsification.data import load_corpus, overlap_fraction, set_seed
from falsification.harness import SEEDS, base_payload, finish
from falsification.seq_backbone import (
    PhaseRNN, count_params, eval_bpb, train_phase_rnn,
)

SIZES = {"256k": 256 * 1024, "1m": 1024 * 1024, "4m": 4 * 1024 * 1024}
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
LR = 1e-3
N_STEPS = 1_000_000
STEP_TURN = 37  # rotate by 37/256 turn each step

# Plan §5 K3 verdict thresholds on the SIGNED gap (z256 - float).
PASS_GAP = 0.03   # mean gap <= +0.03 -> PASS (§12 H4 prediction)
KILL_GAP = 0.05   # mean gap > +0.05  -> KILL (Z256 worse)

# Neural test; long-tier execution not wired in issue #17 — smoke only
# until a later issue adds a long-context variant (plan 2.3).
TIERS = ("smoke",)


# ----------------------------------------------------------------------
# Phase 1: math gate (unchanged — integer exactness is asserted)
# ----------------------------------------------------------------------
def math_test() -> dict:
    """1M rotations by 37/256 turn: integer phase exact, float32 drifts.

    Test-validity note: the ORIGINAL float check accumulated 37/256 of a
    turn in float64 — a dyadic rational, exactly representable, so it
    could never drift and measured nothing. The real risk is the neural
    float arm: a float32 accumulator with a non-dyadic increment mod 2pi.
    This measures exactly that.
    """
    phase_int = 0
    for _ in range(N_STEPS):
        phase_int = (phase_int + 37) % 256
    expected_phase = (N_STEPS * STEP_TURN) % 256
    assert phase_int == expected_phase, f"Expected {expected_phase}, got {phase_int}"
    phase_check = 0
    for _ in range(256):
        phase_check = (phase_check + 37) % 256
    assert phase_check == 0, f"After 256 steps, expected 0, got {phase_check}"
    int_drift = 0.0  # integer arithmetic is exact by construction (asserted)

    phase32 = np.float32(0.0)
    step32 = np.float32(2.0 * math.pi * STEP_TURN / 256.0)
    two_pi32 = np.float32(2.0 * math.pi)
    for _ in range(N_STEPS):
        phase32 = (phase32 + step32) % two_pi32
    exact_angle = math.pi / 2.0  # 1M * 37/256 turns mod 1 = 0.25 turn
    float_drift = abs(float(phase32) - exact_angle)

    return {
        "n_steps": N_STEPS,
        "step_turn": f"{STEP_TURN}/256",
        "int_drift": int_drift,
        "float_drift": float_drift,
        "float_dtype": "float32, non-dyadic step (2*pi*37/256 rad)",
        "int_exact": True,
    }


# ----------------------------------------------------------------------
# Phase 2: neural test (causal backbone, signed gap)
# ----------------------------------------------------------------------
def _train_arm(name: str, mode: str, train_tokens, test_tokens, seed: int,
               delta_bits: int | None = None) -> dict:
    torch.manual_seed(seed)
    t0 = time.time()
    model = PhaseRNN(vocab_size=256, d_model=128, n_blocks=3, mode=mode,
                     delta_bits=delta_bits)
    info = train_phase_rnn(model, train_tokens, seq_len=SEQ_LEN,
                           epochs=EPOCHS, lr=LR, device=torch.device("cpu"))
    bpb = eval_bpb(model, test_tokens, seq_len=SEQ_LEN, device=torch.device("cpu"))
    n_params = count_params(model)
    print(f"    {name}: bpb={bpb:.4f} | params={n_params:,} | "
          f"{round(time.time() - t0, 1)}s")
    return {"bpb": bpb, "avg_loss": info["avg_loss"], "n_params": n_params,
            "mode": mode, "delta_bits": delta_bits}


def main() -> None:
    # Issue #17 task 3b guard: run_all delivers the requested tier through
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
            "k3_integer_phase",
            {"test": "k3_integer_phase",
             "requested_tiers": requested,
             "declared_tiers": list(TIERS)},
            "INCONCLUSIVE",
            "requested tier(s) " + ",".join(requested) + " are not declared "
            "by this test; neural test — long-tier execution not wired in "
            "issue #17, smoke only until a later issue adds a long-context "
            "variant (plan 2.3)",
            tier=first_long,
            tier_status="not_applicable",
        )
    parser = argparse.ArgumentParser(description="K3 integer phase (signed gap)")
    parser.add_argument("--size", choices=sorted(SIZES), default="1m",
                        help="train size: 256k (comparability), 1m (verdict), 4m (confirm)")
    parser.add_argument("--seeds", type=int, default=len(SEEDS))
    args = parser.parse_args()
    train_bytes = SIZES[args.size]
    seeds = list(SEEDS[: args.seeds])

    print("=" * 70)
    print(f"K3: Integer phase — signed gap  (size={args.size}, seeds={seeds})")
    print("=" * 70)

    t0 = time.time()
    print("\n  [Phase 1] Math gate: 1M rotations by 37/256 turn...")
    math_res = math_test()
    print(f"    int drift:   {math_res['int_drift']:.2e} (exact, asserted)")
    print(f"    float drift: {math_res['float_drift']:.2e} over {N_STEPS:,} steps")
    # Hard gate: integer drift must be exactly 0 (asserted above; if the
    # assertion ever fails this raises -> ERROR, never a silent PASS).
    assert math_res["int_drift"] == 0.0, "integer phase drift is not zero"

    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:train_bytes]
    test = corpus[train_bytes:train_bytes + TEST_BYTES]
    frac = overlap_fraction(train, test)
    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    print(f"\n  [Phase 2] Neural: train {len(train):,} / test {len(test):,} | "
          f"overlap {frac:.4f}")

    per_seed = []
    for seed in seeds:
        print(f"\n  --- seed {seed} ---")
        set_seed(seed)
        z256 = _train_arm("z256 (int256)", "int256", train_tokens, test_tokens, seed)
        float_arm = _train_arm("float (plain)", "plain", train_tokens, test_tokens, seed)
        # Reported-only 4-bit magnitude arm (seed 0 of the run only).
        arm4 = None
        if seed == seeds[0]:
            arm4 = _train_arm("int256 4-bit (report)", "int256", train_tokens,
                              test_tokens, seed, delta_bits=4)
        gap = z256["bpb"] - float_arm["bpb"]  # SIGNED (negative = Z256 better)
        per_seed.append({
            "seed": seed,
            "z256_bpb": z256["bpb"],
            "float_bpb": float_arm["bpb"],
            "gap_signed": gap,
            "z256_params": z256["n_params"],
            "float_params": float_arm["n_params"],
            "arm4_bpb": arm4["bpb"] if arm4 else None,
        })
        print(f"    signed gap (z256 - float) = {gap:+.4f} bpb")

    elapsed = time.time() - t0

    gaps = [r["gap_signed"] for r in per_seed]
    mean_gap = sum(gaps) / len(gaps)
    std_gap = (sum((g - mean_gap) ** 2 for g in gaps) / max(len(gaps) - 1, 1)) ** 0.5

    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  per-seed signed gaps: {[f'{g:+.4f}' for g in gaps]}")
    print(f"  mean gap = {mean_gap:+.4f} bpb  (std {std_gap:.4f})")
    print(f"  PASS <= {PASS_GAP:+.2f} | KILL > {KILL_GAP:+.2f} | else INCONCLUSIVE")

    thresholds = {"pass_gap": PASS_GAP, "kill_gap": KILL_GAP}
    if mean_gap > KILL_GAP:
        verdict, reason = "KILL", f"mean signed gap {mean_gap:+.4f} > +{KILL_GAP} (Z256 worse)"
    elif mean_gap <= PASS_GAP:
        verdict, reason = "PASS", (
            f"mean signed gap {mean_gap:+.4f} <= +{PASS_GAP} "
            f"(§12 H4: integer phase matches/beats float)")
    else:
        verdict, reason = "INCONCLUSIVE", (
            f"mean signed gap {mean_gap:+.4f} in (+{PASS_GAP}, +{KILL_GAP}]")

    payload = base_payload(
        "k3_integer_phase",
        "Z256 integer phase exactness; SIGNED gap z256-float (plan §5 fix, "
        "was direction-blind abs()); math gate int drift == 0",
        ["§12 H4"],
        seeds, train_bytes, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "size": args.size,
        "math": math_res,
        "per_seed": per_seed,
        "mean_signed_gap": mean_gap,
        "std_signed_gap": std_gap,
        "arm4_report_bpb": per_seed[0]["arm4_bpb"],
        "overlap_fraction": round(frac, 4),
        "thresholds": thresholds,
        "note": ("gap = bpb_z256 - bpb_float (negative = Z256 better). The "
                 "4-bit magnitude arm is reported-only (seed 0), per plan §5."),
        "elapsed_s": elapsed,
    }
    finish("k3_integer_phase", payload, verdict, reason)


if __name__ == "__main__":
    main()