#!/usr/bin/env python3
"""Suite 24: All Component Benchmarks — comprehensive latency suite.

Runs latency benchmarks for every model component in the catalog:
- Core: SWA, LinearAttention, GLU-MLP, RMSNorm
- V1: BandedSWA, VectorizedLinear, BottleneckFFN, QKNorm, CastedLinear, SpectralNorm
- Architecture-specific: PoolAttention, MoRRouter, MoEMLP, LoopBlock, ScalarRMSNorm, AdaptiveSoftmax
- Context extension: YaRN RoPE, NoPEAttention

This is the full benchmark suite for the nemotron plan.
"""

from __future__ import annotations

from typing import Any

from .suite_results import ComponentBenchResult


name: str = "component_bench_all"
description: str = "All v0/v1/architecture/context-extension component latencies"
catalog_components = (
    "swa_block",
    "linear_attention_block",
    "rmsnorm",
    "scalar_rmsnorm",
    "bottleneck_ffn",
    "qk_norm",
    "casted_linear",
    "vectorized_linear_attention",
    "banded_swa",
    "spectral_normed_linear",
    "pool_attention",
    "mor_router",
    "loop_block",
    "adaptive_softmax_head",
    "yarn_rope",
    "nope_attention",
    "glu_mlp",
    "moe_mlp",
)


def run(config: dict[str, Any] | None = None) -> ComponentBenchResult:
    """Run all component benchmarks and return results dict."""
    if config is None:
        config = {}

    from tinylab.bench.suites.bench_layers import run_benchmarks
    from tinylab.config import ModelConfig

    cfg = ModelConfig()
    # Use small seq_len for quick benchmark
    seq_lens = [64, 128, 256]
    results = run_benchmarks(cfg, seq_lens=seq_lens, output_dir="tinylab/bench")

    # Extract key metrics for the result struct
    component_times = {}
    for r in results:
        comp = r.get("component", "")
        if comp in catalog_components:
            component_times[f"{comp}_mean_ms"] = r.get("mean_ms")

    return ComponentBenchResult(
        swa_block_forward_ms=component_times.get("swa_block_mean_ms"),
        lin_block_forward_ms=component_times.get("linear_attention_mean_ms"),
        glu_mlp_forward_ms=component_times.get("glu_mlp_mean_ms"),
        rmsnorm_forward_ms=component_times.get("rmsnorm_mean_ms"),
        scalar_rmsnorm_forward_ms=component_times.get("scalar_rmsnorm_mean_ms"),
        status="pass",
    )
