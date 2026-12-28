#!/usr/bin/env python3
"""K6: Kerr channels — complex exponential phase rotation.

From the plan (§12 H5):
  Replace the MLP of a small looped byte model with Kerr channel mixing.
  h = γ · exp(i(ω + κ·amp(h)²)) · h + Bx
  The key insight: the phase is ω + κ·amp², where amp is the magnitude
  of the hidden state. This creates a nonlinear phase shift that depends
  on the signal strength — like a Kerr medium in optics.
  Compare at equal parameter count. Expected: within 0.05 bpb at 30%
  fewer parameters. Kill: gap >0.1 bpb.

FIXED per the 2026-12-27 falsification audit. The original had:
  1. Data: one ~450 B block repeated 500x, split in half — train/test
     overlap 1.000, and only train[:10000] was used.
  2. KerrChannel.forward applied the phase rotation element-wise across
     all T positions in parallel — no cross-time mixing, so each position
     was predicted from the current byte alone. The "MLP baseline" was
     also per-position. The comparison measured noise, not the Kerr
     mechanism. Per the audit fix, both arms now use the shared causal
     backbone (falsification/seq_backbone.py): the Kerr arm uses the
     amplitude-dependent phase delta = ω + κ·|h|², the control arm uses
     the plain learned input-dependent phase delta = W_delta·x. Both are
     genuinely causal (sequential recurrence over t). The amplitude feedback
    is saturating, delta = omega + kappa * a/(1+a) with a = |h|: the
    unbounded quadratic kappa*|h|^2 diverged to nan in training (gradient
    through |h|^2 grows with |h|; BPTT exploded). The bounded form keeps
    the mechanism (amplitude-dependent phase) and is trainable.

Note: the plan's "MLP baseline" is replaced by the plain-recurrent
control, because an MLP cannot be a causal sequence model (that was the
original bug). The Kerr arm has fewer parameters than the control (no
input projection for the phase increment), which is the "fewer
parameters" side of the hypothesis; both parameter counts are reported.

Usage:
    uv run python falsification/k6_kerr_channels.py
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
    print("K6: Kerr channels — amplitude-dependent phase rotation")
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
    for name, mode in (("kerr", "kerr"), ("plain", "plain")):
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

    kerr_bpb = arms["kerr"]["bpb"]
    plain_bpb = arms["plain"]["bpb"]
    # nan-safe verdict. The original code did `kill = gap > 0.1`, which is
    # False for nan — so a diverged (nan) Kerr arm printed PASS. A diverged
    # arm produces no usable bpb and must KILL.
    diverged = math.isnan(kerr_bpb) or math.isnan(plain_bpb)
    gap = float("nan") if diverged else abs(kerr_bpb - plain_bpb)
    param_ratio = arms["kerr"]["n_params"] / arms["plain"]["n_params"]
    elapsed = time.time() - t0

    # Kill criterion (verbatim from the plan): gap > 0.1 bpb.
    # nan (divergence) is treated as a kill, never as a pass.
    kill = diverged or not (gap <= 0.1)

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    if diverged:
        print(f"  Kerr:  bpb={kerr_bpb} | params={arms['kerr']['n_params']:,}"
              f"  <-- DIVERGED (nan)")
        print(f"  Plain: bpb={plain_bpb:.4f} | params={arms['plain']['n_params']:,}")
        print("  Kill criterion (gap >0.1 bpb): KILL (arm diverged; no usable bpb)")
    else:
        print(f"  Kerr:  bpb={kerr_bpb:.4f} | params={arms['kerr']['n_params']:,}")
        print(f"  Plain: bpb={plain_bpb:.4f} | params={arms['plain']['n_params']:,}")
        print(f"  Gap:          {gap:.4f} bpb")
        print(f"  Kill criterion (gap >0.1 bpb): {'PASS' if not kill else 'KILL'}")
    print(f"  Param ratio:  Kerr/Plain = {param_ratio:.2f} "
          f"({'fewer' if param_ratio < 1 else 'more'} params for Kerr)")
    print(f"\n  Time: {elapsed:.1f}s")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    output = {
        "test": "k6_kerr_channels",
        "description": "Kerr amplitude-dependent phase vs plain recurrence (audit-fixed)",
        "seed": SEED,
        "kerr_bpb": None if diverged else arms["kerr"]["bpb"],
        "mlp_bpb": arms["plain"]["bpb"],  # key name kept for run_all compatibility
        "gap": None if diverged else gap,
        "diverged": diverged,
        "kerr_params": arms["kerr"]["n_params"],
        "plain_params": arms["plain"]["n_params"],
        "param_ratio": round(param_ratio, 3),
        "overlap_fraction": round(frac, 4),
        "kill": kill,
        "elapsed_s": round(elapsed, 1),
    }
    results_file = results_dir / "k6_kerr_channels.json"
    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if diverged:
        print("\n  VERDICT: KILL — Kerr arm diverged (nan bpb); the mechanism "
              "is not trainable as implemented.")
        sys.exit(1)
    if kill:
        print(f"\n  VERDICT: KILL — Kerr channels are {gap:.4f} bpb from plain "
              f"(> 0.1).")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Kerr gap is {gap:.4f} bpb (<= 0.1)"
              + (f" at {param_ratio:.0%} of plain's params." if param_ratio < 1 else "."))
        sys.exit(0)


if __name__ == "__main__":
    main()