#!/usr/bin/env python3
"""K7: Z256 phases with straight-through estimator — 8-bit quantized phases.

From the plan (§12 H4, §5 Phase 0b): can 8-bit quantized phases trained
with a straight-through estimator match float phases?

  H4 prediction: Z256 STE is within 0.03 bpb of float phases.

Phase 0b fix (plan §5). The 2026-12-28 run used `gap = abs(z256 - float)`,
which is direction-blind (the plan's K7 row assumed it was "already
signed" — it was not). This revision uses the SIGNED gap and 3 seeds:

      gap = bpb_z256 - bpb_float          (negative = Z256 better)

      KILL  if mean gap > +0.05 (Z256 clearly worse)
      PASS  if mean gap <= +0.03 (§12 H4 prediction) and no arm diverged
      INCONCLUSIVE in between.

Both arms use the shared causal backbone (falsification/seq_backbone.py):
the Z256 arm quantizes its phase increment to 256 levels with a
straight-through estimator, the control arm uses the unquantized float
increment. Both are genuinely causal.

3 seeds (harness.SEEDS). --size 256k is comparability; default --size 1m
is the plan's verdict size for K7.

Usage:
    uv run python falsification/k7_z256_phases.py              # verdict: 1 MiB
    uv run python falsification/k7_z256_phases.py --size 256k  # comparability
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
D_MODEL = 128
N_BLOCKS = 3

# Plan §5 K7 verdict thresholds on the SIGNED gap (z256 - float).
KILL_GAP = 0.05   # mean gap > +0.05 -> KILL (Z256 clearly worse)
PASS_GAP = 0.03   # mean gap <= +0.03 -> PASS (§12 H4)

# Neural test; long-tier execution not wired in issue #17 — smoke only
# until a later issue adds a long-context variant (plan 2.3).
TIERS = ("smoke",)


def _train_arm(mode: str, train_tokens, test_tokens, seed: int) -> dict:
    torch.manual_seed(seed)
    t0 = time.time()
    model = PhaseRNN(vocab_size=256, d_model=D_MODEL, n_blocks=N_BLOCKS, mode=mode)
    info = train_phase_rnn(model, train_tokens, seq_len=SEQ_LEN,
                           epochs=EPOCHS, lr=LR, device=torch.device("cpu"))
    bpb = eval_bpb(model, test_tokens, seq_len=SEQ_LEN, device=torch.device("cpu"))
    return {"bpb": bpb, "avg_loss": info["avg_loss"],
            "n_params": count_params(model), "mode": mode,
            "train_s": round(time.time() - t0, 1)}


def _finite(x: float) -> bool:
    return x is not None and math.isfinite(x)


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
            "k7_z256_phases",
            {"test": "k7_z256_phases",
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
    parser = argparse.ArgumentParser(description="K7 Z256 STE phases (signed gap)")
    parser.add_argument("--size", choices=sorted(SIZES), default="1m",
                        help="train size: 256k (comparability), 1m (verdict), 4m (confirm)")
    parser.add_argument("--seeds", type=int, default=len(SEEDS))
    args = parser.parse_args()
    train_bytes = SIZES[args.size]
    seeds = list(SEEDS[: args.seeds])

    print("=" * 70)
    print(f"K7: Z256 STE phases — signed gap  (size={args.size}, seeds={seeds})")
    print("=" * 70)

    t0 = time.time()
    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:train_bytes]
    test = corpus[train_bytes:train_bytes + TEST_BYTES]
    frac = overlap_fraction(train, test)
    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    print(f"  Train {len(train):,} / test {len(test):,} | overlap {frac:.4f}")

    per_seed = []
    for seed in seeds:
        print(f"\n  --- seed {seed} ---")
        set_seed(seed)
        z = _train_arm("z256_ste", train_tokens, test_tokens, seed)
        f = _train_arm("plain", train_tokens, test_tokens, seed)
        gap = z["bpb"] - f["bpb"]  # signed
        per_seed.append({
            "seed": seed,
            "z256_bpb": z["bpb"],
            "float_bpb": f["bpb"],
            "gap_signed": gap,
            "z256_params": z["n_params"],
            "float_params": f["n_params"],
        })
        print(f"    z256={z['bpb']:.4f} | float={f['bpb']:.4f} | "
              f"gap={gap:+.4f} (params {z['n_params']:,} vs {f['n_params']:,})")

    elapsed = time.time() - t0

    gaps = [r["gap_signed"] for r in per_seed]
    mean_gap = sum(gaps) / len(gaps)
    std_gap = (sum((g - mean_gap) ** 2 for g in gaps) / (len(gaps) - 1)) ** 0.5 \
        if len(gaps) > 1 else float("inf")
    diverged = any(not _finite(r[k]) for r in per_seed
                   for k in ("z256_bpb", "float_bpb"))

    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  signed gap (z256 - float): {mean_gap:+.4f} bpb (std {std_gap:.4f})")
    print(f"  KILL if gap > +{KILL_GAP} | PASS if gap <= +{PASS_GAP}")

    thresholds = {"kill_gap": KILL_GAP, "pass_gap": PASS_GAP}
    if diverged:
        verdict, reason = "KILL", "an arm diverged (non-finite bpb)"
    elif mean_gap > KILL_GAP:
        verdict, reason = "KILL", f"Z256 worse than float (gap {mean_gap:+.4f} > +{KILL_GAP})"
    elif mean_gap <= PASS_GAP:
        verdict, reason = "PASS", f"Z256 within {PASS_GAP} of float (gap {mean_gap:+.4f}) — §12 H4"
    else:
        verdict, reason = "INCONCLUSIVE", f"gap {mean_gap:+.4f} in (+{PASS_GAP}, +{KILL_GAP}]"

    payload = base_payload(
        "k7_z256_phases",
        "Z256 STE-quantized phase vs float phase; SIGNED gap + 3 seeds "
        "(plan §5 fix, was direction-blind abs())",
        ["§12 H4"],
        seeds, train_bytes, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "size": args.size,
        "per_seed": per_seed,
        "mean_signed_gap": mean_gap,
        "std_signed_gap": std_gap,
        "diverged": diverged,
        "overlap_fraction": round(frac, 4),
        "thresholds": thresholds,
        "note": "gap = bpb_z256 - bpb_float (negative = Z256 better).",
        "elapsed_s": elapsed,
    }
    finish("k7_z256_phases", payload, verdict, reason)


if __name__ == "__main__":
    main()