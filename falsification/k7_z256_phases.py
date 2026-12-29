#!/usr/bin/env python3
"""K7: Z256 phases with straight-through estimator — 8-bit quantized phases.

Tests whether 8-bit quantized phases with STE are within 0.03 bpb of float phases.
From §12 H4. (Citation corrected 2026-12-29: the old docstring also cited
§14 K11, but §14 K11 is V8 multipole bins, not phase encoding.)

From the plan:
  - Train looped model with Z256 phases + STE, compare to float phases
  - Expected: Within 0.03 bpb of float phases
  - Kill criterion: Gap >0.05 bpb

FIXED per the 2026-12-27 falsification audit. The original had:
  1. Data: one ~450 B block repeated 500x, split in half — train/test
     overlap 1.000, and only train[:10000] was used.
  2. PhaseBlock.forward multiplied x by cos of a CONSTANT per-channel
     phase (the same value at every position and every block) plus an
     input projection — no cross-time mixing and no learned phase
     dynamics, so both arms were per-byte functions of the current byte.
     The "gap 0.0000" was noise. Per the audit fix, both arms now use
     the shared causal backbone (falsification/seq_backbone.py): the Z256
     arm quantizes its phase increment to 256 levels with a
     straight-through estimator, the control arm uses the unquantized
     float increment. Both are genuinely causal.

Usage:
    uv run python falsification/k7_z256_phases.py
"""

from __future__ import annotations

import os

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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


def main() -> None:
    print("=" * 70)
    print("K7: Z256 phases with straight-through estimator")
    print("=" * 70)
    set_seed(SEED)
    torch.manual_seed(SEED)

    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES:TRAIN_BYTES + TEST_BYTES]
    frac = overlap_fraction(train, test)
    print(f"  Train {len(train):,} / test {len(test):,} bytes | "
          f"overlap (32-byte windows): {frac:.4f}")

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    device = torch.device("cpu")

    t0 = time.time()
    arms = {}
    for name, mode in (("Z256", "z256_ste"), ("float32", "plain")):
        print(f"\n  Training {name} arm (phase mode = {mode})...")
        ta = time.time()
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
            "train_s": round(time.time() - ta, 1),
        }
        print(f"    {name}: bpb={bpb:.4f} | params={arms[name]['n_params']:,} | "
              f"{arms[name]['train_s']}s")

    gap = abs(arms["Z256"]["bpb"] - arms["float32"]["bpb"])
    elapsed = time.time() - t0

    # Kill criterion (verbatim from the plan): gap > 0.05 bpb.
    kill = gap > 0.05

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Z256 (STE): bpb={arms['Z256']['bpb']:.4f}")
    print(f"  Float32:    bpb={arms['float32']['bpb']:.4f}")
    print(f"  Gap:        {gap:.4f} bpb")
    print(f"  Kill criterion (gap >0.05 bpb): {'PASS' if not kill else 'KILL'}")
    print(f"\n  Time: {elapsed:.1f}s")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    output = {
        "test": "k7_z256_phases",
        "description": "Z256 STE-quantized phase vs float phase (audit-fixed: causal backbone)",
        "seed": SEED,
        "Z256": {"bpb": arms["Z256"]["bpb"], "n_params": arms["Z256"]["n_params"]},
        "float32": {"bpb": arms["float32"]["bpb"], "n_params": arms["float32"]["n_params"]},
        "z256_bpb": arms["Z256"]["bpb"],
        "gap": gap,
        "overlap_fraction": round(frac, 4),
        "kill": kill,
        "elapsed_s": round(elapsed, 1),
    }
    results_file = results_dir / "k7_z256_phases.json"
    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — Z256 gap is {gap:.4f} bpb (> 0.05).")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Z256 gap is {gap:.4f} bpb (<= 0.05).")
        sys.exit(0)


if __name__ == "__main__":
    main()