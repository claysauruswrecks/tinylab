#!/usr/bin/env python3
"""K3: Integer phase arithmetic — exact Z256 wraparound.

From the plan (§12 H4):
  Test whether Z256 integer phase arithmetic (mod 256 addition) preserves
  phase information exactly over many rotations, unlike floating-point
  which accumulates rounding errors.

Phase 1: Pure math test — 1M rotations by 37/256 turn, measure drift.
Phase 2: Neural test — small looped byte model with Z256 phase recurrence.

Expected:
  - Math: |magnitude drift| < 1e-6 over 1M steps (exact modular arithmetic)
  - Neural: Z256 model within 0.03 bpb of float model

Kill: Drift > 0.01 or neural gap > 0.05 bpb.

FIXED per the 2026-12-27 falsification audit. The original had:
  1. Data: one ~450 B block repeated 500x, then split in half — the
     "test" half was a duplicate of the "train" half (overlap 1.000),
     and only train[:10000] was used.
  2. The Z256 "recurrence" was not causal: rotate() added a fixed
     per-channel delta to every position in parallel, so the phase at
     position t depended only on t, never on preceding bytes. Both arms
     were per-byte MLPs with positional features; the measured gap was
     noise. Per the audit fix, both arms now use the shared causal
     backbone (falsification/seq_backbone.py) with a real sequential
     recurrence h_t = decay*rotate(h_{t-1}, delta_t) + B x_t: the Z256
     arm accumulates an INTEGER phase mod 256 (exact), the control arm a
     float phase mod 2pi.

The math test (Phase 1) is unchanged — it was sound (integer exactness is
asserted, float drift measured over 1M rotations).

Usage:
    uv run python falsification/k3_integer_phase.py
"""

from __future__ import annotations

import os

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"

import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch

from falsification.data import load_corpus, overlap_fraction, set_seed
from falsification.seq_backbone import (
    PhaseRNN, count_params, eval_bpb, train_phase_rnn,
)

SEED = 42
TRAIN_BYTES = 256 * 1024
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
LR = 1e-3
N_STEPS = 1_000_000
STEP_TURN = 37  # rotate by 37/256 turn each step


# ----------------------------------------------------------------------
# Phase 1: pure math test (unchanged — integer exactness is asserted)
# ----------------------------------------------------------------------
def math_test() -> dict:
    """1M rotations by 37/256 turn: integer phase is exact, float32 drifts.

    Test-validity note (audit-style): the ORIGINAL float check accumulated
    37/256 of a turn in float64. 37/256 = 37*2^-8 is a dyadic rational —
    exactly representable in binary — and every intermediate stays a
    multiple of 1/256, so float64 accumulation of these steps is exact
    integer arithmetic in disguise. That test could never drift, so it
    measured nothing. The real risk is the neural float arm: a float32
    accumulator with arbitrary (non-dyadic) increments, mod 2*pi. This
    test now measures exactly that: accumulate 2*pi*37/256 radians in
    float32 for 1M steps and compare against the exact total angle.
    """
    # Integer: exact modular arithmetic.
    phase_int = 0
    for _ in range(N_STEPS):
        phase_int = (phase_int + 37) % 256
    expected_phase = (N_STEPS * STEP_TURN) % 256
    assert phase_int == expected_phase, f"Expected {expected_phase}, got {phase_int}"
    # After 256 steps the integer phase must return to 0 (full circle).
    phase_check = 0
    for _ in range(256):
        phase_check = (phase_check + 37) % 256
    assert phase_check == 0, f"After 256 steps, expected 0, got {phase_check}"
    int_drift = 0.0  # integer arithmetic is exact by construction (asserted above)

    # Float32: the neural arm's actual arithmetic. Non-dyadic step
    # (2*pi*37/256 rad), float32 accumulator, mod 2*pi — same shape as
    # PhaseRNN's plain-mode update `phi = (phi + delta) % TWO_PI`.
    phase32 = np.float32(0.0)
    step32 = np.float32(2.0 * math.pi * STEP_TURN / 256.0)
    two_pi32 = np.float32(2.0 * math.pi)
    for _ in range(N_STEPS):
        phase32 = (phase32 + step32) % two_pi32
    # Exact total: 1M * 37/256 turns = 144531.25 turns -> mod 1 = 0.25 turn
    # = pi/2 rad. Compare float32 result against the exact angle (float64).
    exact_angle = math.pi / 2.0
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
# Phase 2: neural test (causal backbone, real data)
# ----------------------------------------------------------------------
def neural_test() -> dict:
    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES:TRAIN_BYTES + TEST_BYTES]
    frac = overlap_fraction(train, test)
    print(f"  Train {len(train):,} / test {len(test):,} bytes | "
          f"overlap (32-byte windows): {frac:.4f}")

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    device = torch.device("cpu")

    arms = {}
    for name, mode in (("z256", "int256"), ("float", "plain")):
        print(f"\n  Training {name} arm (phase mode = {mode})...")
        t0 = time.time()
        torch.manual_seed(SEED)
        model = PhaseRNN(vocab_size=256, d_model=128, n_blocks=3, mode=mode)
        info = train_phase_rnn(model, train_tokens, seq_len=SEQ_LEN,
                               epochs=EPOCHS, lr=LR, device=device)
        bpb = eval_bpb(model, test_tokens, seq_len=SEQ_LEN, device=device)
        arms[name] = {
            "bpb": bpb,
            "avg_loss": info["avg_loss"],
            "n_params": count_params(model),
            "mode": mode,
            "train_s": round(time.time() - t0, 1),
        }
        print(f"    {name}: bpb={bpb:.4f} | params={arms[name]['n_params']:,} | "
              f"{arms[name]['train_s']}s")

    gap = abs(arms["z256"]["bpb"] - arms["float"]["bpb"])
    return {"z256": arms["z256"], "float": arms["float"], "gap": gap,
            "overlap_fraction": round(frac, 4)}


def main() -> None:
    print("=" * 70)
    print("K3: Integer phase arithmetic — exact Z256 wraparound")
    print("=" * 70)
    set_seed(SEED)
    torch.manual_seed(SEED)

    t0 = time.time()

    print("\n  [Phase 1] Math test: 1M rotations by 37/256 turn...")
    math_res = math_test()
    print(f"    int drift:   {math_res['int_drift']:.2e} (exact, asserted)")
    print(f"    float drift: {math_res['float_drift']:.2e} over {N_STEPS:,} steps")

    print("\n  [Phase 2] Neural test: Z256 vs float phase recurrence...")
    neural_res = neural_test()

    elapsed = time.time() - t0

    # Kill criteria (verbatim from the plan).
    math_kill = math_res["int_drift"] > 0.01
    neural_kill = neural_res["gap"] > 0.05
    kill = math_kill or neural_kill

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Math:   int_drift={math_res['int_drift']:.2e}, "
          f"float_drift={math_res['float_drift']:.2e}")
    print(f"  Neural: Z256 bpb={neural_res['z256']['bpb']:.4f}, "
          f"float bpb={neural_res['float']['bpb']:.4f}, "
          f"gap={neural_res['gap']:.4f}")
    print(f"  Math drift >0.01:   {'PASS' if not math_kill else 'KILL'}")
    print(f"  Neural gap >0.05:   {'PASS' if not neural_kill else 'KILL'}")
    print(f"\n  Time: {elapsed:.1f}s")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    output = {
        "test": "k3_integer_phase",
        "description": "Z256 integer phase exactness (audit-fixed: causal backbone, real data)",
        "seed": SEED,
        "math": math_res,
        "neural": {
            "z256_bpb": neural_res["z256"]["bpb"],
            "float_bpb": neural_res["float"]["bpb"],
            "gap": neural_res["gap"],
            "z256_params": neural_res["z256"]["n_params"],
            "float_params": neural_res["float"]["n_params"],
            "overlap_fraction": neural_res["overlap_fraction"],
        },
        "math_kill": math_kill,
        "neural_kill": neural_kill,
        "kill": kill,
        "elapsed_s": round(elapsed, 1),
    }
    results_file = results_dir / "k3_integer_phase.json"
    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        reasons = []
        if math_kill:
            reasons.append(f"math drift {math_res['int_drift']:.2e} > 0.01")
        if neural_kill:
            reasons.append(f"neural gap {neural_res['gap']:.4f} > 0.05")
        print(f"\n  VERDICT: KILL — {'; '.join(reasons)}.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — integer phase is exact and the Z256 arm is "
              f"within 0.05 bpb of float.")
        sys.exit(0)


if __name__ == "__main__":
    main()