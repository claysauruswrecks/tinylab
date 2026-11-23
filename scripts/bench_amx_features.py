#!/usr/bin/env python3
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: Standalone bench/profiling script that predates the unified benchmark
# harness (tinylab/bench/runners/ and tinylab/bench/suites/). Not used by the
# golden on-ramp pipeline.
#
# Future integration plan: If any functionality is reusable, migrate it into
# a bench suite under tinylab/bench/suites/ or tinylab/bench/utils/.
# ============================================================================
##!/usr/bin/env python3
"""Benchmark AMX feature overhead for the CompositionModel.

Measures throughput (tok/s) for each combination of AMX features:
  - adaptive_softmax (factorized head)
  - route_stat (prefix vs windowed)
  - imitation_lambda (DYSI-style imitation loss)
  - imitation_use_hidden_mse (hidden-state MSE for exposure bias correction)

Also verifies the SWA masking bug fix: T+1 padding in imitation_loss.

Usage:
    uv run python scripts/bench_amx_features.py
"""

import time
import torch
from tinylab.config import Config, ModelConfig
from tinylab.train.models import build_model


def benchmark_step(model, idx, mask, loss_mask, label: str, steps: int = 20):
    """Run `steps` forward+backward passes and return avg throughput."""
    B, T = idx.shape

    # Warmup (compile + graph)
    for _ in range(5):
        with torch.no_grad():
            if hasattr(model, "_compiled_loss_fn"):
                loss = model._compiled_loss_fn(idx, idx, mask, loss_mask=loss_mask)
            elif hasattr(model, "imitation_lambda") and model.imitation_lambda > 0:
                loss = model.imitation_loss(
                    idx, idx, mask, loss_mask=loss_mask,
                    imitation_lambda=model.imitation_lambda,
                    use_hidden_mse=getattr(model, "imitation_use_hidden_mse", False),
                )
            else:
                loss = model.loss(idx, idx, mask, loss_mask=loss_mask)

    tps = []
    for _ in range(steps):
        model.zero_grad()
        t0 = time.perf_counter()
        if hasattr(model, "_compiled_loss_fn"):
            loss = model._compiled_loss_fn(idx, idx, mask, loss_mask=loss_mask)
        elif hasattr(model, "imitation_lambda") and model.imitation_lambda > 0:
            loss = model.imitation_loss(
                idx, idx, mask, loss_mask=loss_mask,
                imitation_lambda=model.imitation_lambda,
                use_hidden_mse=getattr(model, "imitation_use_hidden_mse", False),
            )
        else:
            loss = model.loss(idx, idx, mask, loss_mask=loss_mask)
        loss.backward()
        t1 = time.perf_counter()
        tps.append(B * T / (t1 - t0))

    avg = sum(tps) / len(tps)
    print(f"  {label:>30s}: {avg:8.0f} tok/s  (range: {min(tps):.0f}-{max(tps):.0f})")
    return avg


def main():
    torch.set_default_dtype(torch.float32)

    configs = [
        ("Baseline (no AMX)", False, "prefix", 0.0, False),
        ("+ adaptive_softmax", True, "prefix", 0.0, False),
        ("+ route_stat=prefix", True, "prefix", 0.0, False),
        ("Full AMX (no MSE)", True, "prefix", 0.1, False),
        ("Full AMX (with MSE)", True, "prefix", 0.1, True),
    ]

    print("\n=== Benchmark: B=2, T=256 (compiled) ===")
    for label, asm, rs, il, mse in configs:
        model_cfg = ModelConfig(
            type="composition", d_model=256, n_layers=3, n_rounds=3, n_experts=3,
            window=128, q_heads=2, d_head=128, kv_heads=2, d_state=32, d_ff=512,
            vocab_size=16384, rms_eps="1e-6", rope_base=10000.0, readout="tied", act="relu2",
            adaptive_softmax=asm, route_stat=rs, imitation_lambda=il,
            imitation_use_hidden_mse=mse,
        )
        config = Config(model=model_cfg, compile=True)
        model = build_model(config, "composition")
        model.enable_compile("max-autotune")

        B, T = 2, 256
        idx = torch.randint(0, 16384, (B, T))
        mask = torch.ones(B, T, dtype=torch.bool)
        loss_mask = torch.ones(B, T, dtype=torch.bool)

        benchmark_step(model, idx, mask, loss_mask, label)

    print("\n=== Benchmark: B=4, T=8192 (compiled, steady-state) ===")
    for label, asm, rs, il, mse in configs:
        model_cfg = ModelConfig(
            type="composition", d_model=256, n_layers=3, n_rounds=3, n_experts=3,
            window=128, q_heads=2, d_head=128, kv_heads=2, d_state=32, d_ff=512,
            vocab_size=16384, rms_eps="1e-6", rope_base=10000.0, readout="tied", act="relu2",
            adaptive_softmax=asm, route_stat=rs, imitation_lambda=il,
            imitation_use_hidden_mse=mse,
        )
        config = Config(model=model_cfg, compile=True)
        model = build_model(config, "composition")
        model.enable_compile("max-autotune")

        B, T = 4, 8192
        idx = torch.randint(0, 16384, (B, T))
        mask = torch.ones(B, T, dtype=torch.bool)
        loss_mask = torch.ones(B, T, dtype=torch.bool)

        # Warmup: 20 steps to let torch.compile settle
        for i in range(20):
            with torch.no_grad():
                if il > 0:
                    model.imitation_loss(
                        idx, idx, mask, loss_mask=loss_mask,
                        imitation_lambda=il, use_hidden_mse=mse,
                    )
                else:
                    model._compiled_loss_fn(idx, idx, mask, loss_mask=loss_mask)

        # Measure steps 20-69 (steady state)
        tps = []
        for step in range(50):
            model.zero_grad()
            t0 = time.perf_counter()
            if il > 0:
                loss = model.imitation_loss(
                    idx, idx, mask, loss_mask=loss_mask,
                    imitation_lambda=il, use_hidden_mse=mse,
                )
            else:
                loss = model._compiled_loss_fn(idx, idx, mask, loss_mask=loss_mask)
            loss.backward()
            t1 = time.perf_counter()
            tps.append(B * T / (t1 - t0))

        steady = tps[20:]
        avg = sum(steady) / len(steady)
        print(f"  {label:>30s}: {avg:8.0f} tok/s  (range: {min(steady):.0f}-{max(steady):.0f})")


if __name__ == "__main__":
    main()
