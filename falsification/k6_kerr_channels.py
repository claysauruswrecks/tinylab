#!/usr/bin/env python3
"""K6: Kerr channels — complex exponential phase rotation.

From the plan (§12 H5, §5 Phase 0b):
  Replace the MLP of a small looped byte model with Kerr channel mixing.
  h = γ · exp(i(ω + κ·amp(h)²)) · h + Bx
  The phase is ω + κ·amp², a nonlinear phase shift that depends on signal
  strength — like a Kerr medium in optics.

  Phase 0b fix (plan §5): the 2026-12-28 run used `gap = abs(kerr - plain)`,
  which KILLed a mechanism that WON by 0.3449 (direction-blind). This
  revision uses the SIGNED gap and a param-ratio-matched arm:

      gap = bpb_kerr - bpb_plain            (negative = Kerr better)

      KILL  if any arm diverged, or mean gap > +0.10 (Kerr clearly worse)
      PASS  if the param-ratio<=0.70 arm has mean gap <= +0.05 (§12 H5)
      INCONCLUSIVE in between.

  Three arms: plain (control, d=128), kerr (d=128, ratio ~0.87 today), and
  kerr_narrow (width searched so Kerr/plain param ratio <= 0.70). Today's
  -0.3449 at ratio 0.872 is INCONCLUSIVE until the <=0.70 arm runs; the
  narrow arm is what can PASS (Kerr parity with <=70% of the params).

  The amplitude feedback stays SATURATING, delta = omega + kappa*a/(1+a)
  with a = |h| (flag F4): the unbounded quadratic kappa*|h|^2 diverged to
  nan in training. The bounded form keeps the mechanism and is trainable.
  This is noted in the results JSON.

  Both arms use the shared causal backbone (falsification/seq_backbone.py);
  the recurrence is genuinely causal (sequential over t).

3 seeds (harness.SEEDS). --size 256k is comparability; default --size 1m
is the plan's verdict size for K6.

Usage:
    uv run python falsification/k6_kerr_channels.py              # verdict: 1 MiB, 3 seeds
    uv run python falsification/k6_kerr_channels.py --size 256k  # comparability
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

# Plan §5 K6 verdict thresholds on the SIGNED gap (kerr - plain).
KILL_GAP = 0.10   # mean gap > +0.10 -> KILL (Kerr clearly worse)
PASS_GAP = 0.05   # narrow-arm mean gap <= +0.05 -> PASS (§12 H5)
RATIO_TARGET = 0.70  # param ratio the PASS arm must meet

# Neural test; long-tier execution not wired in issue #17 — smoke only
# until a later issue adds a long-context variant (plan 2.3).
TIERS = ("smoke",)


def find_narrow_kerr(plain_params: int, target_ratio: float = RATIO_TARGET):
    """Largest d_model (n_blocks=3) whose Kerr/plain param ratio <= target.

    Instantiates models only to count params (no training) — cheap. Gives
    the narrow Kerr arm the most capacity that still meets the ratio bar,
    i.e. the fairest test of the mechanism at <= target params.
    """
    for d in range(D_MODEL, 16, -1):
        m = PhaseRNN(vocab_size=256, d_model=d, n_blocks=N_BLOCKS, mode="kerr")
        n = count_params(m)
        if n / plain_params <= target_ratio:
            return d, n, n / plain_params
    raise RuntimeError("could not find a Kerr width meeting the ratio target")


def _train_arm(mode: str, d_model: int, train_tokens, test_tokens, seed: int) -> dict:
    torch.manual_seed(seed)
    t0 = time.time()
    model = PhaseRNN(vocab_size=256, d_model=d_model, n_blocks=N_BLOCKS, mode=mode)
    info = train_phase_rnn(model, train_tokens, seq_len=SEQ_LEN,
                           epochs=EPOCHS, lr=LR, device=torch.device("cpu"))
    bpb = eval_bpb(model, test_tokens, seq_len=SEQ_LEN, device=torch.device("cpu"))
    n_params = count_params(model)
    return {"bpb": bpb, "avg_loss": info["avg_loss"], "n_params": n_params,
            "mode": mode, "d_model": d_model,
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
            "k6_kerr_channels",
            {"test": "k6_kerr_channels",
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
    parser = argparse.ArgumentParser(description="K6 Kerr channels (signed gap)")
    parser.add_argument("--size", choices=sorted(SIZES), default="1m",
                        help="train size: 256k (comparability), 1m (verdict), 4m (confirm)")
    parser.add_argument("--seeds", type=int, default=len(SEEDS))
    args = parser.parse_args()
    train_bytes = SIZES[args.size]
    seeds = list(SEEDS[: args.seeds])

    print("=" * 70)
    print(f"K6: Kerr channels — signed gap  (size={args.size}, seeds={seeds})")
    print("=" * 70)

    t0 = time.time()
    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:train_bytes]
    test = corpus[train_bytes:train_bytes + TEST_BYTES]
    frac = overlap_fraction(train, test)
    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    # Control param count + narrow Kerr width (ratio <= 0.70).
    plain_ref = PhaseRNN(vocab_size=256, d_model=D_MODEL, n_blocks=N_BLOCKS, mode="plain")
    plain_params = count_params(plain_ref)
    narrow_d, narrow_params, narrow_ratio = find_narrow_kerr(plain_params)
    print(f"  plain params={plain_params:,} | narrow Kerr d={narrow_d} "
          f"params={narrow_params:,} ratio={narrow_ratio:.3f} (<= {RATIO_TARGET})")
    print(f"  Train {len(train):,} / test {len(test):,} | overlap {frac:.4f}")

    per_seed = []
    for seed in seeds:
        print(f"\n  --- seed {seed} ---")
        set_seed(seed)
        plain = _train_arm("plain", D_MODEL, train_tokens, test_tokens, seed)
        kerr = _train_arm("kerr", D_MODEL, train_tokens, test_tokens, seed)
        narrow = _train_arm("kerr", narrow_d, train_tokens, test_tokens, seed)
        gap_872 = kerr["bpb"] - plain["bpb"]      # signed, ratio ~0.87
        gap_70 = narrow["bpb"] - plain["bpb"]     # signed, ratio <= 0.70
        per_seed.append({
            "seed": seed,
            "plain_bpb": plain["bpb"],
            "kerr_bpb": kerr["bpb"],
            "kerr_narrow_bpb": narrow["bpb"],
            "gap_signed_872": gap_872,
            "gap_signed_70": gap_70,
            "kerr_params": kerr["n_params"],
            "kerr_narrow_params": narrow["n_params"],
            "plain_params": plain["n_params"],
        })
        print(f"    plain={plain['bpb']:.4f} | kerr(d128)={kerr['bpb']:.4f} "
              f"(gap {gap_872:+.4f}) | kerr(d{narrow_d})={narrow['bpb']:.4f} "
              f"(gap {gap_70:+.4f})")

    elapsed = time.time() - t0

    def mean(key):
        vals = [r[key] for r in per_seed]
        return sum(vals) / len(vals)

    diverged = any(not _finite(r[k]) for r in per_seed
                   for k in ("plain_bpb", "kerr_bpb", "kerr_narrow_bpb"))
    mean_872 = mean("gap_signed_872")
    mean_70 = mean("gap_signed_70")
    ratio_872 = per_seed[0]["kerr_params"] / per_seed[0]["plain_params"]

    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  signed gap @ ratio {ratio_872:.3f}: {mean_872:+.4f} bpb")
    print(f"  signed gap @ ratio {narrow_ratio:.3f}: {mean_70:+.4f} bpb")
    print(f"  KILL if diverged or gap > +{KILL_GAP} | PASS if narrow gap <= +{PASS_GAP}")

    thresholds = {"kill_gap": KILL_GAP, "pass_gap": PASS_GAP,
                  "ratio_target": RATIO_TARGET}
    if diverged:
        verdict, reason = "KILL", "an arm diverged (non-finite bpb)"
    elif mean_872 > KILL_GAP or mean_70 > KILL_GAP:
        verdict, reason = "KILL", (
            f"Kerr worse than plain (gap@0.87 {mean_872:+.4f}, "
            f"gap@{narrow_ratio:.2f} {mean_70:+.4f}) > +{KILL_GAP}")
    elif mean_70 <= PASS_GAP:
        verdict, reason = "PASS", (
            f"narrow Kerr ({narrow_ratio:.3f} params) matches plain "
            f"(gap {mean_70:+.4f} <= +{PASS_GAP}) — §12 H5 confirmed")
    else:
        verdict, reason = "INCONCLUSIVE", (
            f"narrow-arm gap {mean_70:+.4f} in (+{PASS_GAP}, +{KILL_GAP}]; "
            f"cannot PASS at ratio <= {RATIO_TARGET} yet")

    payload = base_payload(
        "k6_kerr_channels",
        "Kerr amplitude-dependent phase vs plain recurrence; SIGNED gap + "
        "param-ratio<=0.70 arm (plan §5 fix, was direction-blind abs())",
        ["§12 H5"],
        seeds, train_bytes, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "size": args.size,
        "per_seed": per_seed,
        "mean_signed_gap_872": mean_872,
        "mean_signed_gap_70": mean_70,
        "narrow_kerr_d_model": narrow_d,
        "narrow_kerr_param_ratio": round(narrow_ratio, 3),
        "kerr_param_ratio_872": round(ratio_872, 3),
        "diverged": diverged,
        "saturating_feedback": True,
        "overlap_fraction": round(frac, 4),
        "thresholds": thresholds,
        "note": ("gap = bpb_kerr - bpb_plain (negative = Kerr better). Amplitude "
                 "feedback is saturating a/(1+a) (flag F4; unbounded kappa*|h|^2 "
                 "diverged to nan). PASS requires the ratio<=0.70 arm."),
        "elapsed_s": elapsed,
    }
    finish("k6_kerr_channels", payload, verdict, reason)


if __name__ == "__main__":
    main()