"""Suite 20: Model Variants Benchmark (component-level, 4 axes).

Tests 15 model families at small dims for 4-axis component metrics:
  1. Throughput (tok/s) — forward pass speed
  2. Loss per step — numerical stability
  3. L3 cache pressure (MB) — param + activation size
  4. TPS/LPS ratio — throughput per loss unit

Usage:
    uv run python -m tinylab.bench.suites.model_variants_bench --seq-len 256 512
    uv run python -m tinylab.bench.suites.model_variants_bench --smoke
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import torch

from .suite_results import FourAxisComponentResult


name: str = "model_variants_bench"
description: str = "Model variants benchmark: 15 families x 4 axes"
catalog_components = tuple()  # Not a component timer — measures full families


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run 4-axis model variant benchmarks and return results dict."""
    if config is None:
        config = {}

    seq_lens = config.get("seq_lens", [256, 512])
    d_model = config.get("d_model", 32)
    n_layers = config.get("n_layers", 2)
    batch_size = 1
    vocab_size = 256

    families = [
        "v0", "v1", "v2", "hybrid", "sandwich",
        "composition", "rlt", "coconut", "lotus",
        "codi", "simcot", "fprm", "best_block",
        "chain_pool", "spec_router", "ultra",
    ]

    # Reuse build_model from bench_all_families
    from .bench_all_families import build_model, _estimate_l3_mb

    results: dict[str, Any] = {}

    for family_name in families:
        try:
            overrides = {"fp_thresh": 0.01, "max_iter": 10} if family_name in ("fprm", "v0-fprm") else {}
            model, mask = build_model(
                family_name,
                d_model=d_model,
                n_layers=n_layers,
                cfg_overrides=overrides,
            )
        except Exception as e:
            results[family_name] = {"status": "error", "error": str(e)}
            continue

        family_results: dict[str, Any] = {}
        family_results["status"] = "pass"
        family_results["model_type"] = type(model).__name__
        family_results["d_model"] = d_model
        family_results["n_layers"] = n_layers

        # Per-seq-len metrics
        seq_data: dict[str, dict[str, float]] = {}
        for seq_len in seq_lens:
            idx = torch.randint(0, vocab_size, (batch_size, seq_len))

            # Axis 1: Forward throughput
            t0 = time.perf_counter()
            steps = 20
            out = None
            for _ in range(steps):
                if mask is not None:
                    out = model.body(idx, mask)
                else:
                    out = model.body(idx, None)
            elapsed_ms = (time.perf_counter() - t0) / steps * 1000
            fwd_ms = round(elapsed_ms, 3)
            tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1) if fwd_ms > 0 else 0

            # Axis 2: Loss per step
            out_tensor: torch.Tensor | None = out
            if out_tensor is not None and out_tensor.numel() > 0:
                out_mean = out_tensor.float().mean()
                if out_mean.is_floating_point():
                    device = out_tensor.device
                    target = torch.zeros((), device=device)
                    loss = torch.nn.functional.mse_loss(out_mean, target).item()
                else:
                    loss = 0.0
            else:
                loss = 0.0
            lps = round(loss, 6)

            # Axis 3: L3 cache MB
            l3_mb = round(_estimate_l3_mb(model), 2)

            # Axis 4: TPS/LPS ratio
            tps_lps = round(tok_s / lps, 2) if lps > 0 else 0

            seq_data[f"seq_{seq_len}"] = {
                "forward_ms": fwd_ms,
                "tok_s": tok_s,
                "loss_step": lps,
                "l3_cache_mb": l3_mb,
                "tps_lps_ratio": tps_lps,
                "seq_len": seq_len,
            }

        family_results["seq_results"] = seq_data
        results[family_name] = family_results

    return results
