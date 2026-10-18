"""Suite 14: Component Benchmarks (SWA, LinearAttention, GLU-MLP, RMSNorm).

Times forward pass for SWA block, LinearAttentionBlock, GLU-MLP,
RMSNorm, and ScalarRMSNorm.
"""

from __future__ import annotations

import time
import torch
import torch.nn as nn
import torch.nn.functional as F

from typing import Any

from m2r.bench.suites.suite_results import ComponentBenchResult


name: str = "component_benchmarks"
description: str = "Component benchmarks: SWA, LinearAttention, GLU-MLP, RMSNorm, ScalarRMSNorm forward timing"
# Already timed in run(). The string must match m2r.catalog.COMPONENTS.
catalog_components = ("linear_attention_block",)


def run(config: dict[str, Any] | None = None) -> ComponentBenchResult:
    """Run component benchmarks and return results dict."""
    if config is None:
        config = {}

    from m2r.config import ModelConfig
    from m2r.model.core import Block, LinearAttentionBlock
    from m2r.model.mlp import RMSNorm, ScalarRMSNorm

    class SimpleGLUMLP(nn.Module):
        def __init__(self, d):
            super().__init__()
            self.proj = nn.Linear(d, d * 2)
            self.out = nn.Linear(d, d)

        def forward(self, x):
            gated = self.proj(x)
            x_glu = gated[:, :, : x.shape[-1]] * F.gelu(gated[:, :, x.shape[-1] :])
            return self.out(x_glu)

    cfg_comp = ModelConfig(
        vocab_size=64,
        d_model=16,
        n_layers=1,
        readout="tied",
        layer_types=("swa",),
    )

    components = {}

    # SWA block
    swa_block = Block(cfg_comp, "swa").to("cpu")
    x_swa = torch.randn(1, 4, cfg_comp.d_model, device="cpu")
    mask_swa = torch.ones(1, 1, 4, 4, dtype=torch.float32, device="cpu")
    t_swa_s = time.perf_counter()
    _ = swa_block(x_swa, mask_swa)
    components["swa_block_forward_ms"] = (time.perf_counter() - t_swa_s) * 1000

    # LinearAttentionBlock
    lin_block = LinearAttentionBlock(cfg_comp, max_seq_len=16).to("cpu")
    t_lin_s = time.perf_counter()
    _ = lin_block(x_swa, None)
    components["lin_block_forward_ms"] = (time.perf_counter() - t_lin_s) * 1000

    # GLU-MLP
    glu_mlp = SimpleGLUMLP(cfg_comp.d_model).to("cpu")
    t_glu_s = time.perf_counter()
    _ = glu_mlp(x_swa)
    components["glu_mlp_forward_ms"] = (time.perf_counter() - t_glu_s) * 1000

    # RMSNorm
    rms_norm = RMSNorm(cfg_comp.d_model, cfg_comp.rms_eps).to("cpu")
    t_rms_s = time.perf_counter()
    _ = rms_norm(x_swa)
    components["rmsnorm_forward_ms"] = (time.perf_counter() - t_rms_s) * 1000

    # ScalarRMSNorm
    scalar_rms = ScalarRMSNorm(cfg_comp.d_model, cfg_comp.rms_eps).to("cpu")
    t_srms_s = time.perf_counter()
    _ = scalar_rms(x_swa)
    components["scalar_rmsnorm_forward_ms"] = (time.perf_counter() - t_srms_s) * 1000

    return ComponentBenchResult(
        swa_block_forward_ms=components.get("swa_block_forward_ms"),
        lin_block_forward_ms=components.get("lin_block_forward_ms"),
        glu_mlp_forward_ms=components.get("glu_mlp_forward_ms"),
        rmsnorm_forward_ms=components.get("rmsnorm_forward_ms"),
        scalar_rmsnorm_forward_ms=components.get("scalar_rmsnorm_forward_ms"),
        status="pass",
    )
