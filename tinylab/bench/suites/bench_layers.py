#!/usr/bin/env python3
"""Benchmark individual M2R v0 model components.

Measures forward pass latency for:
- SlidingWindowAttention (3 layers)
- LinearAttention (3 layers)
- GLU-MLP (6 layers)
- RMSNorm (12 blocks + 1 final)
- Full model forward pass
- Full model backward pass (if memory permits)
- BandedSlidingWindowAttention (v1)
- VectorizedLinearAttention (v1)
- BottleneckFFN (v1)
- QKNorm (v1)
- CastedLinear (v1)
- SpectralNormedLinear (v1)
- PoolAttention (lotus)
- MoRRouter (mixture of recursions)
- MoEMLP (mixture of experts)
- LoopBlock (looped block)
- ScalarRMSNorm (MoE variant)
- AdaptiveSoftmaxHead (factorized softmax)
- YaRN RoPE (context extension)
- NoPEAttention (full attention, no RoPE)

All times are in milliseconds. Results written to CSV.

Usage:
    python tinylab/bench/suites/bench_layers.py [--seq-len 64 128 256 512 1024]
"""

import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

from ...config import ModelConfig
from ...model.core import Model
from ...model.swa import SlidingWindowAttention
from ...model.lin_attn import LinearAttention
from ...model.mlp import RMSNorm, ScalarRMSNorm
from ..results_struct import (
    BenchmarkResult,
    FullModelBenchmarkResult,
    ParamCountResult,
)


def benchmark_swa(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark SlidingWindowAttention in isolation.

    SWA requires seq_len % 64 == 0. We round up to the nearest multiple of 64.
    """
    model = SlidingWindowAttention(config)
    # Align seq_len to 64 boundary (SWA internal requirement)
    aligned = ((seq_len + 63) // 64) * 64
    x = torch.randn(1, aligned, config.d_model, device=device)
    mask = torch.zeros(1, aligned, dtype=torch.float32, device=device)

    # Warmup
    _ = model(x, mask)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        _ = model(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms

    return BenchmarkResult(
        component="sliding_window_attention",
        seq_len=aligned,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_lin_attn(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark LinearAttention in isolation.

    LA requires seq_len % chunk == 0 where chunk = min(64, max(1, T//2)).
    We round up to the nearest multiple of 64.
    """
    model = LinearAttention(config)
    # Align seq_len to chunk boundary (CHUNK=64)
    aligned = ((seq_len + 63) // 64) * 64
    x = torch.randn(1, aligned, config.d_model, device=device)

    # Warmup
    _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="linear_attention",
        seq_len=aligned,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_mlp(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark GLU-MLP in isolation (gate, up, down)."""
    d_ff = config.d_ff
    g = nn.Linear(config.d_model, d_ff, bias=False)
    u = nn.Linear(config.d_model, d_ff, bias=False)
    d = nn.Linear(d_ff, config.d_model, bias=False)

    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = d(torch.nn.functional.silu(g(x)) * u(x))
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = d(torch.nn.functional.silu(g(x)) * u(x))
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="glu_mlp",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_rmsnorm(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark RMSNorm in isolation."""
    model = RMSNorm(config.d_model, config.rms_eps)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="rmsnorm",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


# ──────────────────────────────────────────────────────────────────
# V1 component benchmarks
# ──────────────────────────────────────────────────────────────────


def benchmark_banded_swa(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark BandedSlidingWindowAttention (v1) in isolation."""
    from ...model.v1.banded_swa import BandedSlidingWindowAttention

    model = BandedSlidingWindowAttention(config)
    x = torch.randn(1, seq_len, config.d_model, device=device)
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x, mask)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="banded_swa",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_vectorized_lin(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark VectorizedLinearAttention (v1) in isolation."""
    from ...model.v1.vectorized_lin import VectorizedLinearAttention

    model = VectorizedLinearAttention(config)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="vectorized_linear",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_bottleneck_ffn(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark BottleneckFFN (v1) in isolation."""
    from ...model.v1.bottleneck_ffn import BottleneckFFN

    model = BottleneckFFN(config)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="bottleneck_ffn",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_qk_norm(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark QKNorm (v1) in isolation.

    QKNorm normalizes Q and K before attention dot product.
    """
    from ...model.v1.qk_norm import QKNorm

    model = QKNorm(config)
    q = torch.randn(2, config.q_heads, seq_len, config.d_head, device=device)
    k = torch.randn(2, config.kv_heads, seq_len, config.d_head, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(q, k)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(q, k)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="qk_norm",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_casted_linear(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark CastedLinear (v1) vs nn.Linear in isolation.

    CastedLinear casts weights to bf16 internally.
    """
    from ...model.v1.bottleneck_ffn import CastedLinear

    in_f, out_f = config.d_model, config.d_model
    cl = CastedLinear(in_f, out_f, bias=False)
    lin = nn.Linear(in_f, out_f, bias=False)

    with torch.no_grad():
        lin.weight.copy_(cl.weight)

    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = cl(x)
        _ = lin(x)
    torch.compiler.reset()

    # Benchmark CastedLinear
    times_cl = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = cl(x)
        t1 = time.perf_counter()
        times_cl.append((t1 - t0) * 1000)

    # Benchmark nn.Linear
    times_lin = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = lin(x)
        t1 = time.perf_counter()
        times_lin.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="casted_linear",
        seq_len=seq_len,
        mean_ms=sum(times_cl) / len(times_cl),
        min_ms=min(times_cl),
        max_ms=max(times_cl),
        p95_ms=sorted(times_cl)[int(len(times_cl) * 0.95)],
    )


def benchmark_spectral_norm(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark SpectralNormedLinear (v1) in isolation."""
    from ...model.v1.spectral_norm import spectral_normed_linear

    model = spectral_normed_linear(config.d_model, config.d_model, bias=False)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="spectral_normed_linear",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


# ──────────────────────────────────────────────────────────────────
# Architecture-specific component benchmarks
# ──────────────────────────────────────────────────────────────────


def benchmark_pool_attention(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark PoolAttention (lotus) in isolation.

    PoolAttention runs self-attention over pooled chain states [B, n_chains, d_model].
    """
    from ...model.lotus_model import PoolAttention

    model = PoolAttention(config)
    # Pool attention takes [B, n_chains, d_model] — use seq_len as n_chains
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="pool_attention",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_mor_router(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark MoRRouter in isolation.

    MoRRouter maps each token to a discrete loop depth.
    """
    from ...model.mor_router import MoRRouter

    model = MoRRouter(config.d_model, n_levels=4)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="mor_router",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_moe_mlp(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark MoEMLP (mixture of experts) in isolation."""
    from ...model.moe import MoEMLP

    # MoE requires d_ff_e > 0 and n_experts > 0; set sensible defaults for benchmarking
    moe_config = config.model_copy(update={"d_ff_e": 128, "n_experts": 8, "k_experts": 2})

    model = MoEMLP(moe_config)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="moe_mlp",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_shared_expert_ffn(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark MoEMLP with shared experts (n_shared > 0) in isolation.

    Shared expert FFN (DeepSeekMoE) keeps n_shared experts always active
    and routes the rest to top-k experts. This tests the shared expert
    code path specifically.
    """
    from ...model.moe import MoEMLP

    # n_shared=2 means 2 always-active experts + routing to remaining
    moe_config = config.model_copy(update={"d_ff_e": 128, "n_experts": 8, "k_experts": 2, "n_shared": 2})

    model = MoEMLP(moe_config)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="shared_expert_ffn",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_loop_block(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark LoopBlock in isolation.

    LoopBlock repeats an inner Block R times with input re-injection.
    """
    from ...model.loop_block import LoopBlock
    from ...model.core import Block

    # Use a Block (not raw SWA) because LoopBlock reads inner.n1.weight for scaling
    inner = Block(config, kind="swa")
    model = LoopBlock(inner, R=4, re_inject=True, deeploop_scale=True)
    x = torch.randn(1, seq_len, config.d_model, device=device)
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x, mask)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="loop_block",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_scalar_rmsnorm(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark ScalarRMSNorm in isolation.

    ScalarRMSNorm uses ONE gain for all channels (MoE variant).
    """
    model = ScalarRMSNorm(config.d_model, config.rms_eps)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="scalar_rmsnorm",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_adaptive_softmax(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark AdaptiveSoftmaxHead in isolation.

    Factorized softmax with cluster-based decomposition.
    """
    from ...model.adaptive_softmax import AdaptiveSoftmaxHead

    model = AdaptiveSoftmaxHead(config.vocab_size, config.d_model, n_clusters=8)
    # AdaptiveSoftmaxHead requires set_embeddings() before forward to initialize centroids
    emb = torch.randn(config.vocab_size, config.d_model, device=device)
    model.set_embeddings(emb)
    h = torch.randn(1, seq_len, config.d_model, device=device)
    targets = torch.randint(0, config.vocab_size, (1, seq_len), device=device)

    # Warmup
    with torch.no_grad():
        _ = model(h.reshape(-1, config.d_model), targets.reshape(-1))
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(h.reshape(-1, config.d_model), targets.reshape(-1))
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="adaptive_softmax_head",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


# ──────────────────────────────────────────────────────────────────
# Context extension benchmarks (new for nemotron plan)
# ──────────────────────────────────────────────────────────────────


def benchmark_yarn_rope(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100,
                        yarn_factor: float = 2.0) -> BenchmarkResult:
    """Benchmark YaRN RoPE frequency rescaling in isolation.

    Compares baseline RoPE vs YaRN-rescaled RoPE at the same seq_len
    to measure the overhead of the YaRN ramp function.
    """
    from ...model.rope import rope, rope_with_ntk

    d_model = config.d_model

    # Create dummy input tensor for RoPE (shape [1, seq_len, d_model])
    dummy_x = torch.ones(1, seq_len, d_model, device=device)
    # RoPE expects pos of shape [B] (1D). We pass [seq_len] so each position
    # gets its own angle — the rope function broadcasts to match x's dims.
    positions = torch.arange(seq_len, device=device)  # [T]

    # Warmup + numerical diff check
    with torch.no_grad():
        out_std = rope(dummy_x, positions, config.rope_base, rope_window=None)
        out_yarn = rope_with_ntk(dummy_x, positions, config.rope_base,
                                  rope_window=None, ntk_factor=yarn_factor)
    torch.compiler.reset()

    # Benchmark standard RoPE
    times_std = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = rope(dummy_x, positions, config.rope_base, rope_window=None)
        t1 = time.perf_counter()
        times_std.append((t1 - t0) * 1000)

    # Benchmark YaRN RoPE
    times_yarn = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = rope_with_ntk(dummy_x, positions, config.rope_base,
                              rope_window=None, ntk_factor=yarn_factor)
        t1 = time.perf_counter()
        times_yarn.append((t1 - t0) * 1000)

    # Compute numerical difference between standard and YaRN RoPE
    diff = (out_std - out_yarn).abs().max().item()

    return BenchmarkResult(
        component="yarn_rope",
        seq_len=seq_len,
        mean_ms=sum(times_yarn) / len(times_yarn),
        min_ms=min(times_yarn),
        max_ms=max(times_yarn),
        p95_ms=sorted(times_yarn)[int(len(times_yarn) * 0.95)],
        yarn_factor=yarn_factor,
        std_mean_ms=sum(times_std) / len(times_std),
        max_diff=diff,
    )


def benchmark_nope_attention(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark NoPEAttention (full attention, no RoPE) in isolation.

    NoPE layers provide unrestricted global attention without positional encodings.
    This is the key SWAN component for long-range context.
    """
    # Import here to avoid circular deps
    from ...model.swa import SlidingWindowAttention

    # Create a SWA block but disable the window cap for NoPE
    # We reuse SlidingWindowAttention but pass a window >= seq_len
    nope_config = config.model_copy(update={"window": seq_len})

    model = SlidingWindowAttention(nope_config)
    x = torch.randn(1, seq_len, config.d_model, device=device)
    # Full causal mask (no window cap)
    mask = torch.tril(torch.ones(seq_len, seq_len, device=device)).unsqueeze(0).unsqueeze(0)  # [1, 1, T, T]

    # Warmup
    with torch.no_grad():
        _ = model(x, mask)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="nope_attention",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


# ──────────────────────────────────────────────────────────────────
# CompositionModel frontier component benchmarks
# ──────────────────────────────────────────────────────────────────


def benchmark_lookup_ffn(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark LookupFFN in isolation.

    LookupFFN replaces matrix multiplication with memory lookups using
    Hadamard projections and learnable hash tables. Offers 8x FLOP reduction
    and 2.51x CPU speedup (Zeng et al., ICML 2023).
    """
    from ...model.lookup_ffn import LookupFFN

    model = LookupFFN(config.d_model, hidden_dim=1024)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="lookup_ffn",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_spark_mlp(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark SparkGLUMLP in isolation.

    Spark Transformer uses activation sparsity in FFNs to reduce FLOPs
    and improve CPU throughput (You et al., NeurIPS 2025). 2.5x FLOP
    reduction, 1.79x CPU speedup at density=0.04.
    """
    from ...model.spark_mlp import SparkGLUMLP

    model = SparkGLUMLP(config.d_model, config.d_ff, spark_density=0.04)
    x = torch.randn(1, seq_len, config.d_model, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="spark_mlp",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_hapax_loss(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark Hapax loss masking in isolation.

    Hapax masks loss contributions for positions where the correct token
    can be retrieved by copying an earlier matching bigram (Sahin et al.,
    arXiv:2511.05743). Zero compute overhead — mask is computed from targets.
    """
    from ...model.hapax import hapax_loss

    # Create dummy logits and targets
    vocab = config.vocab_size
    logits = torch.randn(1, seq_len, vocab, device=device)
    targets = torch.randint(0, vocab, (1, seq_len), device=device)

    # Warmup
    with torch.no_grad():
        _ = hapax_loss(logits, targets, hapax_window=128)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = hapax_loss(logits, targets, hapax_window=128)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="hapax_loss",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_composition_model(
    config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 50,
    compile_model: bool = False,
    **model_kwargs,
) -> FullModelBenchmarkResult:
    """Benchmark CompositionModel end-to-end forward + backward.

    CompositionModel is the Sandwich + MoR + DeepLoop composition with
    token-adaptive recursion (Bae et al., arXiv:2507.10524).

    Args:
        config: ModelConfig.
        seq_len: Sequence length.
        device: Device to run on.
        iters: Number of iterations.
        compile_model: Whether to use torch.compile.
        **model_kwargs: Extra kwargs for CompositionModel (e.g. n_rounds,
            n_experts, route_stat, hapax, spark_density, lookup_ffn).
    """
    from ...model.composition_model import CompositionModel

    # Build CompositionModel with optional feature flags
    comp_model = CompositionModel(config, **model_kwargs)
    comp_model.eval()

    idx = torch.randint(0, config.vocab_size, (1, seq_len), device=device)
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)

    # Warmup
    _ = comp_model.body(idx, mask)
    torch.compiler.reset()

    if compile_model:
        comp_model = torch.compile(comp_model, mode="reduce-overhead")

    # Benchmark forward
    times_fw = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = comp_model.body(idx, mask)
        t1 = time.perf_counter()
        times_fw.append((t1 - t0) * 1000)

    # Benchmark backward (fewer iterations)
    times_bw = []
    comp_model.train()
    with torch.no_grad():
        x_embed = comp_model.emb[idx]
    x_leaf = x_embed.clone().detach().requires_grad_(True)
    for _ in range(max(1, iters // 5)):
        t0 = time.perf_counter()
        out = comp_model.body(idx, mask)
        comp_model.zero_grad()
        loss = out.sum()
        loss.backward()
        t1 = time.perf_counter()
        times_bw.append((t1 - t0) * 1000)

    tok_s_fwd = seq_len / (sum(times_fw) / len(times_fw)) * 1000 if times_fw else None
    tok_s_bwd = seq_len / (sum(times_bw) / len(times_bw)) * 1000 if times_bw else None

    return FullModelBenchmarkResult(
        component="composition_model",
        seq_len=seq_len,
        mean_ms=sum(times_fw) / len(times_fw),
        min_ms=min(times_fw),
        max_ms=max(times_fw),
        p95_ms=sorted(times_fw)[int(len(times_fw) * 0.95)],
        backward_mean_ms=sum(times_bw) / len(times_bw) if times_bw else None,
        backward_min_ms=min(times_bw) if times_bw else None,
        tok_s_fwd=tok_s_fwd,
        tok_s_bwd=tok_s_bwd,
    )


def benchmark_full_model(
    config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 50,
    compile_model: bool = False,
) -> FullModelBenchmarkResult:
    """Benchmark full model forward pass."""
    model = Model(config)
    model.eval()

    idx = torch.randint(0, config.vocab_size, (1, seq_len), device=device)
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)

    # Warmup
    _ = model.body(idx, mask)
    torch.compiler.reset()

    if compile_model:
        model = torch.compile(model, mode="reduce-overhead")

    # Benchmark forward
    times_fw = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model.body(idx, mask)
        t1 = time.perf_counter()
        times_fw.append((t1 - t0) * 1000)

    # Benchmark backward (fewer iterations to avoid excessive memory)
    # backward() needs a float leaf tensor. We grab the embedded input
    # (self.emb[idx]) which is float and let grads flow through the body.
    times_bw = []
    model.train()
    # Pre-compute the embedded input (float, requires_grad=True)
    with torch.no_grad():
        x_embed = model.emb[idx]  # [1, seq_len, d]
    x_leaf = x_embed.clone().detach().requires_grad_(True)
    for _ in range(max(1, iters // 5)):
        t0 = time.perf_counter()
        out = model.body(idx, mask)  # forward pass
        # zero any stale grads from previous backward
        model.zero_grad()
        loss = out.sum()
        loss.backward()
        t1 = time.perf_counter()
        times_bw.append((t1 - t0) * 1000)

    # Throughput = seq_len / (step_time_seconds)
    # Forward: one pass of seq_len tokens
    tok_s_fwd = seq_len / (sum(times_fw) / len(times_fw)) * 1000 if times_fw else None
    # Backward: one backward pass of seq_len tokens
    tok_s_bwd = seq_len / (sum(times_bw) / len(times_bw)) * 1000 if times_bw else None

    return FullModelBenchmarkResult(
        component="full_model_forward",
        seq_len=seq_len,
        mean_ms=sum(times_fw) / len(times_fw),
        min_ms=min(times_fw),
        max_ms=max(times_fw),
        p95_ms=sorted(times_fw)[int(len(times_fw) * 0.95)],
        backward_mean_ms=sum(times_bw) / len(times_bw) if times_bw else None,
        backward_min_ms=min(times_bw) if times_bw else None,
        tok_s_fwd=tok_s_fwd,
        tok_s_bwd=tok_s_bwd,
    )


def benchmark_param_count(config: ModelConfig) -> ParamCountResult:
    """Benchmark parameter count and memory usage."""
    model = Model(config)
    total = sum(p.numel() for p in model.parameters())
    bf16_size = total * 2  # bytes
    fp32_size = total * 4  # bytes

    # Memory breakdown
    params = {}
    for name, p in model.named_parameters():
        params[name] = p.numel()

    # Sort by size
    params_sorted = sorted(params.items(), key=lambda x: -x[1])

    return ParamCountResult(
        total_params=total,
        bf16_size_mb=bf16_size / (1024 * 1024),
        fp32_size_mb=fp32_size / (1024 * 1024),
        top_params=params_sorted[:5],
    )


# ──────────────────────────────────────────────────────────────────
# LoGo + MoL hybrid benchmarks
# ──────────────────────────────────────────────────────────────────


def benchmark_logo_attention(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark LoGoAttention in isolation.

    LoGo has two branches (local SWA + global pooled) plus a learned gate.
    """
    from ...model.logo_attention import LoGoAttention

    model = LoGoAttention(
        d_model=config.d_model,
        q_heads=config.q_heads,
        d_head=config.d_head,
        kv_heads=config.kv_heads,
        window=config.window if config.window > 0 else 256,
        pool_ratio=4,
    )
    x = torch.randn(1, seq_len, config.d_model, device=device)
    mask = torch.zeros(1, 1, seq_len, seq_len, dtype=torch.float32, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x, mask)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="logo_attention",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_thin_block(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark ThinBlock (SWA variant) in isolation.

    ThinBlock at full d_model width — same footprint as a regular Block
    but without the outer residual injection pattern.
    """
    from ...model.mixture_of_layers import ThinBlock

    d = config.d_model
    model = ThinBlock(
        d_thin=d,
        n_heads=config.q_heads,
        d_ff=config.d_ff,
        window=config.window if config.window > 0 else 256,
        use_delta=False,
        rms_eps=config.rms_eps,
    )
    x = torch.randn(1, seq_len, d, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="thin_block_swa",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_thin_block_delta(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark ThinBlock (DeltaNet variant) in isolation."""
    from ...model.mixture_of_layers import ThinBlock

    d = config.d_model
    model = ThinBlock(
        d_thin=d,
        n_heads=config.q_heads,
        d_ff=config.d_ff,
        window=0,  # DeltaNet uses full attention
        use_delta=True,
        rms_eps=config.rms_eps,
    )
    x = torch.randn(1, seq_len, d, device=device)

    # Warmup
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="thin_block_delta",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_split_stage_hybrid(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark SplitStageHybrid (shared blocks + routed thin blocks).

    Tests the full hybrid stage: n_shared shared SWA blocks + SparseDispatch
    over n_blocks routed DeltaNet thin blocks.
    """
    from ...model.mixture_of_layers import SplitStageHybrid

    stage = SplitStageHybrid(
        d_model=config.d_model,
        d_thin=256,
        n_blocks=4,
        k_active=1,
        d_ff=config.d_ff,
        window=config.window if config.window > 0 else 256,
        n_shared=1,
        rms_eps=config.rms_eps,
    )
    x = torch.randn(1, seq_len, config.d_model, device=device)
    mask = torch.zeros(1, 1, seq_len, seq_len, dtype=torch.float32, device=device)

    # Warmup
    with torch.no_grad():
        _ = stage(x, mask)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = stage(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="split_stage_hybrid",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_split_stage_hybrid_logo(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> BenchmarkResult:
    """Benchmark SplitStageHybrid with LoGo on shared blocks.

    This is the new design: shared blocks use LoGoAttention (local + global)
    instead of plain SWA, giving routed thin blocks a better global context.
    """
    from ...model.mixture_of_layers import SplitStageHybrid, ThinBlock
    from ...model.logo_attention import LoGoAttention

    d = config.d_model
    d_thin = 256
    window = config.window if config.window > 0 else 256

    # Build a SplitStageHybrid but replace shared blocks with LoGo
    stage = SplitStageHybrid(
        d_model=d,
        d_thin=d_thin,
        n_blocks=4,
        k_active=1,
        d_ff=config.d_ff,
        window=window,
        n_shared=1,
        rms_eps=config.rms_eps,
    )

    # Replace shared blocks with LoGoAttention
    stage.shared_blocks = nn.ModuleList([
        LoGoAttention(
            d_model=d,
            q_heads=config.q_heads,
            d_head=config.d_head,
            kv_heads=config.kv_heads,
            window=window,
            pool_ratio=4,
        )
    ])

    x = torch.randn(1, seq_len, d, device=device)
    mask = torch.zeros(1, 1, seq_len, seq_len, dtype=torch.float32, device=device)

    # Warmup
    with torch.no_grad():
        _ = stage(x, mask)
    torch.compiler.reset()

    # Benchmark
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = stage(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)

    return BenchmarkResult(
        component="split_stage_hybrid_logo",
        seq_len=seq_len,
        mean_ms=sum(times) / len(times),
        min_ms=min(times),
        max_ms=max(times),
        p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_composition_model_logo(
    config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 50,
    **model_kwargs,
) -> FullModelBenchmarkResult:
    """Benchmark CompositionModel with LoGo on shared blocks.

    Replaces shared SWA blocks in SplitStageHybrid with LoGoAttention
    to provide global context for the routed thin blocks.
    """
    from ...model.composition_model import CompositionModel
    from ...model.mixture_of_layers import SplitStageHybrid
    from ...model.logo_attention import LoGoAttention

    # Build with mol_enabled so shared blocks exist
    comp_model = CompositionModel(config, **model_kwargs, mol_enabled=True)
    comp_model.eval()

    # Replace shared blocks in all SplitStageHybrid layers with LoGo
    for block in comp_model.blocks:
        if isinstance(block, SplitStageHybrid):
            d = config.d_model
            window = config.window if config.window > 0 else 256
            block.shared_blocks = nn.ModuleList([
                LoGoAttention(
                    d_model=d,
                    q_heads=config.q_heads,
                    d_head=config.d_head,
                    kv_heads=config.kv_heads,
                    window=window,
                    pool_ratio=4,
                )
            ])

    idx = torch.randint(0, config.vocab_size, (1, seq_len), device=device)
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)

    # Warmup
    _ = comp_model.body(idx, mask)
    torch.compiler.reset()

    # Benchmark forward
    times_fw = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = comp_model.body(idx, mask)
        t1 = time.perf_counter()
        times_fw.append((t1 - t0) * 1000)

    # Benchmark backward (fewer iterations)
    times_bw = []
    comp_model.train()
    with torch.no_grad():
        x_embed = comp_model.emb[idx]
    x_leaf = x_embed.clone().detach().requires_grad_(True)
    for _ in range(max(1, iters // 5)):
        t0 = time.perf_counter()
        out = comp_model.body(idx, mask)
        comp_model.zero_grad()
        loss = out.sum()
        loss.backward()
        t1 = time.perf_counter()
        times_bw.append((t1 - t0) * 1000)

    tok_s_fwd = seq_len / (sum(times_fw) / len(times_fw)) * 1000 if times_fw else None
    tok_s_bwd = seq_len / (sum(times_bw) / len(times_bw)) * 1000 if times_bw else None

    return FullModelBenchmarkResult(
        component="composition_model_logo",
        seq_len=seq_len,
        mean_ms=sum(times_fw) / len(times_fw),
        min_ms=min(times_fw),
        max_ms=max(times_fw),
        p95_ms=sorted(times_fw)[int(len(times_fw) * 0.95)],
        backward_mean_ms=sum(times_bw) / len(times_bw) if times_bw else None,
        backward_min_ms=min(times_bw) if times_bw else None,
        tok_s_fwd=tok_s_fwd,
        tok_s_bwd=tok_s_bwd,
    )


# ──────────────────────────────────────────────────────────────────
# Main benchmark runner
# ──────────────────────────────────────────────────────────────────


def run_benchmarks(config: ModelConfig, seq_lens: list[int] = None, output_dir: str = "tinylab/bench", compile: bool = False):
    """Run all benchmarks and write results."""
    if seq_lens is None:
        seq_lens = [64, 128, 256, 512]

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    results = []

    device = "cpu"
    iters = 100
    compile_label = " (torch.compile)" if compile else ""
    print("=" * 60)
    print(f"M2R Component Benchmarks{compile_label}")
    print("=" * 60)
    print(f"Config: d={config.d_model}, layers={config.n_layers}, types={config.layer_types}")
    print(f"Seq lengths: {seq_lens}")
    print(f"Device: CPU (torch version: {torch.__version__})")
    print(f"Compile: {'ON' if compile else 'OFF'}")
    print("=" * 60)

    # Param count benchmark
    print("\n[1/22] Parameter count...")
    param_info = benchmark_param_count(config)
    print(f"  Total params: {param_info.total_params:,}")
    print(f"  BF16 size: {param_info.bf16_size_mb:.1f} MB")
    print(f"  FP32 size: {param_info.fp32_size_mb:.1f} MB")
    results.append({"benchmark": "param_count", **param_info.to_dict()})

    # Per-seq-len benchmarks
    for seq_len in seq_lens:
        print(f"\n[Seq len: {seq_len}]")

        # ── Core components (existing) ──

        # SWA
        print("  Swa attention...")
        swa_result = benchmark_swa(config, seq_len)
        results.append(swa_result.to_dict())
        print(f"    mean={swa_result.mean_ms:.1f}ms, min={swa_result.min_ms:.1f}ms, p95={swa_result.p95_ms:.1f}ms")

        # LinearAttention
        print("  Linear attention...")
        lin_result = benchmark_lin_attn(config, seq_len)
        results.append(lin_result.to_dict())
        print(f"    mean={lin_result.mean_ms:.1f}ms, min={lin_result.min_ms:.1f}ms, p95={lin_result.p95_ms:.1f}ms")

        # GLU-MLP
        print("  GLU-MLP...")
        mlp_result = benchmark_mlp(config, seq_len)
        results.append(mlp_result.to_dict())
        print(f"    mean={mlp_result.mean_ms:.1f}ms, min={mlp_result.min_ms:.1f}ms, p95={mlp_result.p95_ms:.1f}ms")

        # RMSNorm
        print("  RMSNorm...")
        rms_result = benchmark_rmsnorm(config, seq_len)
        results.append(rms_result.to_dict())
        print(f"    mean={rms_result.mean_ms:.1f}ms, min={rms_result.min_ms:.1f}ms, p95={rms_result.p95_ms:.1f}ms")

        # ── V1 components ──

        # BandedSWA
        print("  BandedSWA (v1)...")
        bswa_result = benchmark_banded_swa(config, seq_len)
        results.append(bswa_result.to_dict())
        print(f"    mean={bswa_result.mean_ms:.1f}ms, min={bswa_result.min_ms:.1f}ms, p95={bswa_result.p95_ms:.1f}ms")

        # VectorizedLinear
        print("  VectorizedLinear (v1)...")
        vlin_result = benchmark_vectorized_lin(config, seq_len)
        results.append(vlin_result.to_dict())
        print(f"    mean={vlin_result.mean_ms:.1f}ms, min={vlin_result.min_ms:.1f}ms, p95={vlin_result.p95_ms:.1f}ms")

        # BottleneckFFN
        print("  BottleneckFFN (v1)...")
        bffn_result = benchmark_bottleneck_ffn(config, seq_len)
        results.append(bffn_result.to_dict())
        print(f"    mean={bffn_result.mean_ms:.1f}ms, min={bffn_result.min_ms:.1f}ms, p95={bffn_result.p95_ms:.1f}ms")

        # QKNorm
        print("  QKNorm (v1)...")
        qkn_result = benchmark_qk_norm(config, seq_len)
        results.append(qkn_result.to_dict())
        print(f"    mean={qkn_result.mean_ms:.1f}ms, min={qkn_result.min_ms:.1f}ms, p95={qkn_result.p95_ms:.1f}ms")

        # CastedLinear
        print("  CastedLinear (v1)...")
        cl_result = benchmark_casted_linear(config, seq_len)
        results.append(cl_result.to_dict())
        print(f"    mean={cl_result.mean_ms:.1f}ms, min={cl_result.min_ms:.1f}ms, p95={cl_result.p95_ms:.1f}ms")

        # SpectralNorm
        print("  SpectralNorm (v1)...")
        sn_result = benchmark_spectral_norm(config, seq_len)
        results.append(sn_result.to_dict())
        print(f"    mean={sn_result.mean_ms:.1f}ms, min={sn_result.min_ms:.1f}ms, p95={sn_result.p95_ms:.1f}ms")

        # ── Architecture-specific components ──

        # PoolAttention
        print("  PoolAttention (lotus)...")
        pa_result = benchmark_pool_attention(config, seq_len)
        results.append(pa_result.to_dict())
        print(f"    mean={pa_result.mean_ms:.1f}ms, min={pa_result.min_ms:.1f}ms, p95={pa_result.p95_ms:.1f}ms")

        # MoRRouter
        print("  MoRRouter (mixture of recursions)...")
        mr_result = benchmark_mor_router(config, seq_len)
        results.append(mr_result.to_dict())
        print(f"    mean={mr_result.mean_ms:.1f}ms, min={mr_result.min_ms:.1f}ms, p95={mr_result.p95_ms:.1f}ms")

        # MoEMLP
        print("  MoEMLP (mixture of experts)...")
        moe_result = benchmark_moe_mlp(config, seq_len)
        results.append(moe_result.to_dict())
        print(f"    mean={moe_result.mean_ms:.1f}ms, min={moe_result.min_ms:.1f}ms, p95={moe_result.p95_ms:.1f}ms")

        # Shared Expert FFN (DeepSeekMoE)
        print("  Shared Expert FFN (n_shared=2)...")
        se_result = benchmark_shared_expert_ffn(config, seq_len)
        results.append(se_result.to_dict())
        print(f"    mean={se_result.mean_ms:.1f}ms, min={se_result.min_ms:.1f}ms, p95={se_result.p95_ms:.1f}ms")

        # LoopBlock
        print("  LoopBlock (looped SWA)...")
        lb_result = benchmark_loop_block(config, seq_len)
        results.append(lb_result.to_dict())
        print(f"    mean={lb_result.mean_ms:.1f}ms, min={lb_result.min_ms:.1f}ms, p95={lb_result.p95_ms:.1f}ms")

        # ScalarRMSNorm
        print("  ScalarRMSNorm (MoE variant)...")
        sr_result = benchmark_scalar_rmsnorm(config, seq_len)
        results.append(sr_result.to_dict())
        print(f"    mean={sr_result.mean_ms:.1f}ms, min={sr_result.min_ms:.1f}ms, p95={sr_result.p95_ms:.1f}ms")

        # AdaptiveSoftmaxHead
        print("  AdaptiveSoftmaxHead...")
        asm_result = benchmark_adaptive_softmax(config, seq_len)
        results.append(asm_result.to_dict())
        print(f"    mean={asm_result.mean_ms:.1f}ms, min={asm_result.min_ms:.1f}ms, p95={asm_result.p95_ms:.1f}ms")

        # ── Context extension components (nemotron plan) ──

        # YaRN RoPE
        print("  YaRN RoPE (context extension)...")
        yarn_result = benchmark_yarn_rope(config, seq_len, yarn_factor=2.0)
        results.append(yarn_result.to_dict())
        print(f"    mean={yarn_result.mean_ms:.1f}ms, min={yarn_result.min_ms:.1f}ms, p95={yarn_result.p95_ms:.1f}ms")
        if yarn_result.std_mean_ms is not None:
            print(f"    std_mean={yarn_result.std_mean_ms:.1f}ms, max_diff={yarn_result.max_diff:.2e}")

        # NoPEAttention
        print("  NoPEAttention (full attention, no RoPE)...")
        nope_result = benchmark_nope_attention(config, seq_len)
        results.append(nope_result.to_dict())
        print(f"    mean={nope_result.mean_ms:.1f}ms, min={nope_result.min_ms:.1f}ms, p95={nope_result.p95_ms:.1f}ms")

        # ── CompositionModel frontier components ──

        # LookupFFN
        print("  LookupFFN (memory-lookup FFN)...")
        lkn_result = benchmark_lookup_ffn(config, seq_len)
        results.append(lkn_result.to_dict())
        print(f"    mean={lkn_result.mean_ms:.1f}ms, min={lkn_result.min_ms:.1f}ms, p95={lkn_result.p95_ms:.1f}ms")

        # SparkMLP
        print("  SparkMLP (activation-sparsity FFN)...")
        spark_result = benchmark_spark_mlp(config, seq_len)
        results.append(spark_result.to_dict())
        print(f"    mean={spark_result.mean_ms:.1f}ms, min={spark_result.min_ms:.1f}ms, p95={spark_result.p95_ms:.1f}ms")

        # Hapax loss
        print("  Hapax loss masking...")
        hap_result = benchmark_hapax_loss(config, seq_len)
        results.append(hap_result.to_dict())
        print(f"    mean={hap_result.mean_ms:.1f}ms, min={hap_result.min_ms:.1f}ms, p95={hap_result.p95_ms:.1f}ms")

        # ── Mixture of Layers (MoL) benchmarks ──

        # SparseDispatch (MoL core)
        print("  SparseDispatch (MoL, 2 blocks, k=1)...")
        try:
            from ...model.mixture_of_layers import SparseDispatch, ThinBlock
            d_thin = 64
            dispatch = SparseDispatch(d_model=d_thin, d_thin=d_thin, n_blocks=2, k_active=1)
            # Create thin blocks for dispatch
            thin_bls = nn.ModuleList([
                ThinBlock(d_thin=d_thin, n_heads=1, d_ff=d_thin * 2, window=32, use_delta=False, rms_eps=config.rms_eps)
                for _ in range(2)
            ])
            x_disp = torch.randn(1, seq_len, d_thin, device=device)
            with torch.no_grad():
                _ = dispatch(x_disp, list(thin_bls.children()))
            torch.compiler.reset()
            times_disp = []
            for _ in range(iters):
                t0 = time.perf_counter()
                with torch.no_grad():
                    _ = dispatch(x_disp, list(thin_bls.children()))
                t1 = time.perf_counter()
                times_disp.append((t1 - t0) * 1000)
            disp_result = BenchmarkResult(
                component="sparse_dispatch",
                seq_len=seq_len,
                mean_ms=sum(times_disp) / len(times_disp),
                min_ms=min(times_disp),
                max_ms=max(times_disp),
                p95_ms=sorted(times_disp)[int(len(times_disp) * 0.95)],
            )
            results.append(disp_result.to_dict())
            print(f"    mean={disp_result.mean_ms:.1f}ms, min={disp_result.min_ms:.1f}ms, p95={disp_result.p95_ms:.1f}ms")
        except ImportError:
            print("    (mixture_of_layers module not available)")

        # Stochastic Activation
        print("  Stochastic Activation...")
        try:
            from ...model.stochastic_act import StochasticActivation
            model_sa = StochasticActivation(config.d_model, sparsity=0.9)
            x_sa = torch.randn(1, seq_len, config.d_model, device=device)
            with torch.no_grad():
                _ = model_sa(x_sa)
            torch.compiler.reset()
            times_sa = []
            for _ in range(iters):
                t0 = time.perf_counter()
                with torch.no_grad():
                    _ = model_sa(x_sa)
                t1 = time.perf_counter()
                times_sa.append((t1 - t0) * 1000)
            sa_result = BenchmarkResult(
                component="stochastic_activation",
                seq_len=seq_len,
                mean_ms=sum(times_sa) / len(times_sa),
                min_ms=min(times_sa),
                max_ms=max(times_sa),
                p95_ms=sorted(times_sa)[int(len(times_sa) * 0.95)],
            )
            results.append(sa_result.to_dict())
            print(f"    mean={sa_result.mean_ms:.1f}ms, min={sa_result.min_ms:.1f}ms, p95={sa_result.p95_ms:.1f}ms")
        except ImportError:
            print("    (stochastic_act module not available)")

        # Venom 2:4 Activation Sparsity
        print("  Venom 2:4 Activation Sparsity...")
        try:
            from ...model.venom_sparsity import apply_24_sparsity
            x_venom = torch.randn(1, seq_len, config.d_model, device=device)
            # apply_24_sparsity expects [B, F] shape — flatten to last dim
            x_flat = x_venom.reshape(-1, config.d_model)
            # Warmup
            with torch.no_grad():
                _ = apply_24_sparsity(x_flat, sparsity=0.5)
            torch.compiler.reset()
            times_venom = []
            for _ in range(iters):
                t0 = time.perf_counter()
                with torch.no_grad():
                    _ = apply_24_sparsity(x_flat, sparsity=0.5)
                t1 = time.perf_counter()
                times_venom.append((t1 - t0) * 1000)
            venom_result = BenchmarkResult(
                component="venom_sparsity",
                seq_len=seq_len,
                mean_ms=sum(times_venom) / len(times_venom),
                min_ms=min(times_venom),
                max_ms=max(times_venom),
                p95_ms=sorted(times_venom)[int(len(times_venom) * 0.95)],
            )
            results.append(venom_result.to_dict())
            print(f"    mean={venom_result.mean_ms:.1f}ms, min={venom_result.min_ms:.1f}ms, p95={venom_result.p95_ms:.1f}ms")
        except ImportError:
            print("    (venom_sparsity module not available)")

        # WASI Attention
        print("  WASI Attention (rank=32)...")
        try:
            from ...model.wasi_attention import WASIAttention
            wasi_model = WASIAttention(config.d_model, config.q_heads, config.d_head, wasi_rank=32)
            wasi_model.train()  # Test actual WASI compressed subspace path
            x_wasi = torch.randn(1, seq_len, config.d_model, device=device)
            mask_wasi = torch.zeros(1, 1, seq_len, seq_len, dtype=torch.float32, device=device)
            with torch.no_grad():
                _ = wasi_model(x_wasi, mask_wasi)
            torch.compiler.reset()
            times_wasi = []
            for _ in range(iters):
                t0 = time.perf_counter()
                with torch.no_grad():
                    _ = wasi_model(x_wasi, mask_wasi)
                t1 = time.perf_counter()
                times_wasi.append((t1 - t0) * 1000)
            wasi_result = BenchmarkResult(
                component="wasi_attention",
                seq_len=seq_len,
                mean_ms=sum(times_wasi) / len(times_wasi),
                min_ms=min(times_wasi),
                max_ms=max(times_wasi),
                p95_ms=sorted(times_wasi)[int(len(times_wasi) * 0.95)],
            )
            results.append(wasi_result.to_dict())
            print(f"    mean={wasi_result.mean_ms:.1f}ms, min={wasi_result.min_ms:.1f}ms, p95={wasi_result.p95_ms:.1f}ms")
        except ImportError:
            print("    (wasi_attention module not available)")

        # ── LoGo + MoL hybrid benchmarks ──

        # LoGoAttention
        print("  LoGoAttention (local + global pooled)...\n")
        logo_result = benchmark_logo_attention(config, seq_len)
        results.append(logo_result.to_dict())
        print(f"    mean={logo_result.mean_ms:.1f}ms, min={logo_result.min_ms:.1f}ms, p95={logo_result.p95_ms:.1f}ms\n")

        # ThinBlock (SWA)
        print("  ThinBlock (SWA, full width)...\n")
        tb_swa_result = benchmark_thin_block(config, seq_len)
        results.append(tb_swa_result.to_dict())
        print(f"    mean={tb_swa_result.mean_ms:.1f}ms, min={tb_swa_result.min_ms:.1f}ms, p95={tb_swa_result.p95_ms:.1f}ms\n")

        # ThinBlock (DeltaNet)
        print("  ThinBlock (DeltaNet, full width)...\n")
        tb_delta_result = benchmark_thin_block_delta(config, seq_len)
        results.append(tb_delta_result.to_dict())
        print(f"    mean={tb_delta_result.mean_ms:.1f}ms, min={tb_delta_result.min_ms:.1f}ms, p95={tb_delta_result.p95_ms:.1f}ms\n")

        # SplitStageHybrid (shared SWA + routed DeltaNet)
        print("  SplitStageHybrid (shared SWA + routed DeltaNet)...\n")
        hys_result = benchmark_split_stage_hybrid(config, seq_len)
        results.append(hys_result.to_dict())
        print(f"    mean={hys_result.mean_ms:.1f}ms, min={hys_result.min_ms:.1f}ms, p95={hys_result.p95_ms:.1f}ms\n")

        # SplitStageHybrid with LoGo on shared blocks
        print("  SplitStageHybrid (LoGo shared + routed DeltaNet)...\n")
        hys_logo_result = benchmark_split_stage_hybrid_logo(config, seq_len)
        results.append(hys_logo_result.to_dict())
        print(f"    mean={hys_logo_result.mean_ms:.1f}ms, min={hys_logo_result.min_ms:.1f}ms, p95={hys_logo_result.p95_ms:.1f}ms\n")

        # CompositionModel end-to-end (baseline) -- skip if n_layers < 3
        if config.n_layers >= 3:
            print("  CompositionModel (baseline, n_rounds=3, n_experts=3)...\n")
            comp_result = benchmark_composition_model(config, seq_len, n_rounds=3, n_experts=3)
            results.append(comp_result.to_dict())
            print(f"    Forward: mean={comp_result.mean_ms:.1f}ms, tok_s_fwd={comp_result.tok_s_fwd:,.0f}\n")
            if comp_result.backward_mean_ms:
                print(f", tok_s_bwd={comp_result.tok_s_bwd:,.0f}\n")
            else:
                print()

            # CompositionModel with MoL -- skip if n_layers < 3
            print("  CompositionModel (MoL enabled, d_thin=32, n_blocks=2, k=1)...\n")
            try:
                from ...model.mixture_of_layers import SparseDispatch
                comp_mol_result = benchmark_composition_model(
                    config, seq_len, n_rounds=3, n_experts=3,
                    mol_enabled=True, mol_d_thin=32, mol_n_blocks=2, mol_k_active=1,
                )
                results.append(comp_mol_result.to_dict())
                print(f"    Forward: mean={comp_mol_result.mean_ms:.1f}ms, tok_s_fwd={comp_mol_result.tok_s_fwd:,.0f}\n")
                if comp_mol_result.backward_mean_ms:
                    print(f", tok_s_bwd={comp_mol_result.tok_s_bwd:,.0f}\n")
                else:
                    print()
            except ImportError:
                print("    (mixture_of_layers module not available)\n")

            # CompositionModel with LoGo on shared blocks
            print("  CompositionModel (LoGo shared + MoL, n_rounds=3, n_experts=3)...\n")
            try:
                comp_logo_result = benchmark_composition_model_logo(
                    config, seq_len, n_rounds=3, n_experts=3,
                    mol_d_thin=256, mol_n_blocks=4, mol_k_active=1,
                )
                results.append(comp_logo_result.to_dict())
                print(f"    Forward: mean={comp_logo_result.mean_ms:.1f}ms, tok_s_fwd={comp_logo_result.tok_s_fwd:,.0f}\n")
                if comp_logo_result.backward_mean_ms:
                    print(f", tok_s_bwd={comp_logo_result.tok_s_bwd:,.0f}\n")
                else:
                    print()
            except ImportError:
                print("    (mixture_of_layers or logo module not available)\n")
        else:
            print(f"  CompositionModel (skipped, config has {config.n_layers} layers, needs >= 3)\n")

    # Full model benchmark
    print("\n[Full model]")
    full_result = benchmark_full_model(config, seq_lens[-1], compile_model=compile)
    results.append(full_result.to_dict())
    print(f"  Forward: mean={full_result.mean_ms:.1f}ms, min={full_result.min_ms:.1f}ms", end="")
    if full_result.tok_s_fwd is not None:
        print(f", tok_s_fwd={full_result.tok_s_fwd:,.0f}")
    else:
        print()
    if full_result.backward_mean_ms:
        print(f"  Backward: mean={full_result.backward_mean_ms:.1f}ms", end="")
        if full_result.tok_s_bwd is not None:
            print(f", tok_s_bwd={full_result.tok_s_bwd:,.0f}")
        else:
            print()

    # Write CSV
    csv_path = output_path / "benchmarks.csv"
    headers = [
        "benchmark",
        "component",
        "seq_len",
        "mean_ms",
        "min_ms",
        "max_ms",
        "p95_ms",
        "bf16_size_mb",
        "fp32_size_mb",
        "total_params",
        "backward_mean_ms",
        "backward_min_ms",
        "tok_s_fwd",
        "tok_s_bwd",
        # Extra columns from YaRN benchmark
        "yarn_factor",
        "std_mean_ms",
        "max_diff",
    ]

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults written to {csv_path}")
    print("=" * 60)

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark M2R model components")
    parser.add_argument(
        "--seq-len",
        nargs="+",
        type=int,
        default=[64, 128, 256, 512],
        help="Sequence lengths to benchmark",
    )
    parser.add_argument("--output-dir", default="tinylab/bench", help="Directory to save benchmark results")
    parser.add_argument("--compile", action="store_true", help="Enable torch.compile")
    args = parser.parse_args()

    config = ModelConfig()
    results = run_benchmarks(config, seq_lens=args.seq_len, output_dir=args.output_dir, compile=args.compile)
