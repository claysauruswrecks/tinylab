"""Suite 23: Speed Scaling Benchmark.

Measures model speed across scaling dimensions:
  1. Forward throughput (tok/s) at increasing d_model
  2. Training throughput (tok/s) at increasing d_model
  3. Wall time per step (ms)
  4. Efficiency (tok/s per million params)

Tests V0 and V1 models at multiple scales.

Usage:
    uv run python -m tinylab.bench.suites.speed_scaling --d-models 32 64 128
    uv run python -m tinylab.bench.suites.speed_scaling --smoke
"""

from __future__ import annotations

import time
from typing import Any

import torch

from ...config import ModelConfig
from ...model.core import Model
from ...model.v1.config import V1Config
from ...model.v1.core import V1Model
from ...model.swa import swa_mask


name: str = "speed_scaling"
description: str = "Speed scaling: throughput and efficiency across model sizes"


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run speed scaling benchmarks and return results dict."""
    if config is None:
        config = {}

    d_models = config.get("d_models", [32, 64, 128])
    n_layers = config.get("n_layers", 2)
    seq_len = config.get("seq_len", 128)
    batch_size = 1
    vocab_size = 256
    n_steps = config.get("n_steps", 10)

    results: dict[str, Any] = {}

    for d_model in d_models:
        for model_type in ("v0", "v1"):
            key = f"{model_type}_d{d_model}"
            scale_results: dict[str, Any] = {}
            scale_results["model_type"] = model_type
            scale_results["d_model"] = d_model
            scale_results["status"] = "pass"

            try:
                # Build model
                if model_type == "v0":
                    layer_types = ("lin", "swa", "swa", "lin", "swa", "lin")[:n_layers]
                    cfg = ModelConfig(
                        d_model=d_model,
                        n_layers=n_layers,
                        d_ff=max(d_model * 4, 256),
                        layer_types=layer_types,
                        q_heads=max(1, d_model // 64),
                        kv_heads=1,
                        vocab_size=vocab_size,
                        readout="tied",
                        act="relu2",
                    )
                    model = Model(cfg)
                    mask = swa_mask(cfg, dtype=torch.float32)
                else:
                    layer_types = ("vectorized_lin", "banded_swa") * (n_layers // 2 + 1)
                    cfg = V1Config(
                        d_model=d_model,
                        n_layers=n_layers,
                        d_ff=max(d_model * 4, 256),
                        layer_types=layer_types[:n_layers],
                        q_heads=max(1, d_model // 64),
                        kv_heads=1,
                        vocab_size=vocab_size,
                        readout="tied",
                        act="relu2",
                    )
                    model = V1Model(cfg)
                    mask = None

                n_params = sum(p.numel() for p in model.parameters())

                # Prepare input
                idx = torch.randint(0, vocab_size, (batch_size, seq_len))

                # --- Axis 1: Forward throughput ---
                t0 = time.perf_counter()
                for _ in range(n_steps):
                    if mask is not None:
                        _ = model.body(idx, mask)
                    else:
                        _ = model.body(idx, None)
                fwd_ms = (time.perf_counter() - t0) / n_steps * 1000
                fwd_tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1) if fwd_ms > 0 else 0

                # --- Axis 2: Training throughput (forward + backward) ---
                model.train()
                t0 = time.perf_counter()
                for _ in range(n_steps):
                    if mask is not None:
                        out = model.body(idx, mask)
                    else:
                        out = model.body(idx, None)
                    loss = torch.nn.functional.mse_loss(out.mean(), torch.zeros_like(out.mean()))
                    loss.backward()
                train_ms = (time.perf_counter() - t0) / n_steps * 1000
                train_tok_s = round((batch_size * seq_len) / (train_ms / 1000), 1) if train_ms > 0 else 0

                # --- Axis 3: Wall time per step (ms) ---
                wall_ms = round(train_ms, 3)

                # --- Axis 4: Efficiency (tok/s per M params) ---
                n_params_m = n_params / 1e6
                efficiency = round(fwd_tok_s / n_params_m, 2) if n_params_m > 0 else 0

                scale_results["n_params"] = n_params
                scale_results["forward_ms"] = round(fwd_ms, 3)
                scale_results["forward_tok_s"] = fwd_tok_s
                scale_results["train_ms"] = round(train_ms, 3)
                scale_results["train_tok_s"] = train_tok_s
                scale_results["wall_ms"] = wall_ms
                scale_results["efficiency_tok_s_per_m_params"] = efficiency

            except Exception as e:
                scale_results["status"] = "error"
                scale_results["error"] = str(e)

            results[key] = scale_results

    return results
