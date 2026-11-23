#!/usr/bin/env python3

# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: One-off profiling scripts for debugging throughput, memory, and data loading. They use hardcoded paths and ad-hoc logic.
#
# Future integration plan: If any profiling methodology is reusable, capture it as a bench suite in tinylab/bench/suites/bench_profile.py instead.
# ============================================================================
#"""Benchmark compiled vs non-compiled loss paths for CompositionModel.

Uses config params from train-composition-ramp (d_model=256, n_layers=3,
n_rounds=3, vocab_size=16384, adaptive_softmax=True) with sequence length
255 (so T+1=256 is a multiple of window=128 for imitation loss).

Note: mask=None for body() to avoid a pre-existing SWA bug where a non-None
attention mask [B,T] gets used as a [W,2W] chunk mask. The attention mask
is all-ones anyway, and loss_mask is handled by full_loss/compiled_loss.

Tests:
  1. non-compiled loss (no mask)
  2. non-compiled loss (with loss_mask)
  3. compiled loss — mode=default, no mask
  4. compiled loss — mode=default, with loss_mask
  5. compiled loss — mode=reduce-overhead, no mask
  6. compiled loss — mode=reduce-overhead, with loss_mask
  7. compiled loss — mode=max-autotune, no mask
  8. compiled loss — mode=max-autotune, with loss_mask
  9. imitation loss (with hidden MSE, with loss_mask)

All times in ms. Warmup runs excluded from timing.
"""

import time
import torch

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel

# ---- Config matching train-composition-ramp ----
c = ModelConfig(
    d_model=256,
    n_layers=3,
    vocab_size=16384,
    rms_eps=1e-6,
    rope_base=10000.0,
    readout="tied",
    act="relu2",
    adaptive_softmax=True,
)

B, T = 4, 255  # T+1=256 = 2*128, good for imitation loss body
x = torch.randint(0, 16384, (B, T))
t = torch.randint(0, 16384, (B, T))
mask = None
lm = torch.ones(B, T)
lm[0, :64] = 0  # mask out first quarter of batch 0

MODES = ["default", "reduce-overhead", "max-autotune"]


def bench(fn, iters=5):
    """Run fn iters times, return median time in ms."""
    for _ in range(3):
        fn()
    times = []
    for _ in range(iters):
        start = time.perf_counter()
        fn()
        end = time.perf_counter()
        times.append((end - start) * 1000)
    return sorted(times)[len(times) // 2]


def main():
    print(f"CompositionModel benchmark  d_model=256  layers=3  B={B}  T={T}")
    print(f"  adaptive_softmax=True  vocab=16384  window=128")
    print(f"  loss_mask: batch 0 positions 0-63 zeroed")
    print()

    results = []

    # --- Non-compiled ---
    m_nc = CompositionModel(c, n_rounds=3, n_experts=3)
    t1 = bench(lambda: m_nc.full_loss(x, t, mask, loss_mask=None))
    results.append(("NC  loss (no mask)", t1))
    print(f"  NC  loss (no mask)      : {t1:.1f} ms")

    t2 = bench(lambda: m_nc.full_loss(x, t, mask, loss_mask=lm))
    results.append(("NC  loss (with loss_mask)", t2))
    print(f"  NC  loss (with loss_mask): {t2:.1f} ms")

    t3 = bench(lambda: m_nc.imitation_loss(x, t, mask, loss_mask=lm, imitation_lambda=0.1, use_hidden_mse=True))
    results.append(("NC  imitation (hidden MSE)", t3))
    print(f"  NC  imitation (hidden MSE): {t3:.1f} ms")

    # --- Compiled ---
    for mode in MODES:
        m = CompositionModel(c, n_rounds=3, n_experts=3)
        m.enable_compile(mode)

        t4 = bench(lambda: m._compiled_loss_fn(x, t, mask, loss_mask=None))
        results.append((f"compiled={mode}  loss (no mask)", t4))
        print(f"  compiled={mode:16s} loss (no mask): {t4:.1f} ms")

        t5 = bench(lambda: m._compiled_loss_fn(x, t, mask, loss_mask=lm))
        results.append((f"compiled={mode}  loss (with loss_mask)", t5))
        print(f"  compiled={mode:16s} loss (with loss_mask): {t5:.1f} ms")

    print()
    print("Summary:")
    nc_no_mask = results[0][1]
    for name, t_ms in results:
        speedup = nc_no_mask / t_ms if t_ms > 0 else float("inf")
        print(f"  {name:40s} {t_ms:8.1f} ms  ({speedup:.2f}x vs NC)")


if __name__ == "__main__":
    main()
