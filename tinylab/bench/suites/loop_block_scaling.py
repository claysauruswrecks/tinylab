"""Suite 22: LoopBlock Scaling Benchmark.

Measures LoopBlock scaling across 4 axes:
  1. Throughput (tok/s) at different loop depths
  2. Loss per step (numerical stability)
  3. Memory pressure (param + activation size)
  4. Depth efficiency (tok/s per loop depth)

Tests LoopBlock with varying R (loop depth) and re_inject settings.

Usage:
    uv run python -m tinylab.bench.suites.loop_block_scaling --depths 2 4 8 12
    uv run python -m tinylab.bench.suites.loop_block_scaling --smoke
"""

from __future__ import annotations

import time
from typing import Any

import torch
import torch.nn.functional as F

from ...model.loop_block import LoopBlock
from ...model.swa import SlidingWindowAttention
from ...config import ModelConfig


name: str = "loop_block_scaling"
description: str = "LoopBlock scaling: throughput, loss, memory, depth efficiency"


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run LoopBlock scaling benchmarks and return results dict."""
    if config is None:
        config = {}

    d_model = config.get("d_model", 32)
    batch_size = config.get("batch_size", 2)
    seq_len = config.get("seq_len", 64)
    n_steps = config.get("n_steps", 10)
    depths_list = config.get("depths_list", [2, 4, 8, 12])

    results: dict[str, Any] = {}

    for R in depths_list:
        depth_results: dict[str, Any] = {}
        depth_results["R"] = R
        depth_results["status"] = "pass"

        try:
            cfg = ModelConfig(
                d_model=d_model,
                vocab_size=64,
                n_layers=1,
                layer_types=("swa",),
            )

            inner = SlidingWindowAttention(cfg)
            lb = LoopBlock(
                inner_block=inner,
                R=R,
                re_inject=True,
                deeploop_scale=False,
            )

            x = torch.randn(batch_size, seq_len, d_model)
            mask = torch.tril(torch.ones(seq_len, seq_len)).unsqueeze(0).unsqueeze(0)

            # --- Axis 1: Throughput ---
            t0 = time.perf_counter()
            for _ in range(n_steps):
                out = lb(x, mask)
            elapsed_ms = (time.perf_counter() - t0) / n_steps * 1000
            fwd_ms = round(elapsed_ms, 3)
            tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1) if fwd_ms > 0 else 0
            depth_results["forward_ms"] = fwd_ms
            depth_results["tok_s"] = tok_s

            # --- Axis 2: Loss per step ---
            loss = F.mse_loss(out.mean(), torch.zeros_like(out.mean())).item()
            lps = round(loss, 6)
            depth_results["loss_step"] = lps

            # --- Axis 3: Memory pressure ---
            param_bytes = sum(p.numel() * p.element_size() for p in lb.parameters())
            activation_bytes = out.element_size() * out.numel()
            total_mb = round((param_bytes + activation_bytes) / 1e6, 4)
            depth_results["memory_mb"] = total_mb

            # --- Axis 4: Depth efficiency ---
            depth_eff = round(tok_s / R, 1) if R > 0 else 0
            depth_results["depth_efficiency"] = depth_eff

        except Exception as e:
            depth_results["status"] = "error"
            depth_results["error"] = str(e)

        results[f"R_{R}"] = depth_results

    return results
