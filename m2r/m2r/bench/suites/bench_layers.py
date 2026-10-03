#!/usr/bin/env python3
"""Benchmark individual M2R v0 model components.

Measures forward pass latency for:
- SlidingWindowAttention (3 layers)
- LinearAttention (3 layers)
- GLU-MLP (6 layers)
- RMSNorm (12 blocks + 1 final)
- Full model forward pass
- Full model backward pass (if memory permits)

All times are in milliseconds. Results written to CSV.

Usage:
    python m2r/bench/suites/bench_layers.py [--seq-len 64 128 256 512]
"""
import argparse
import csv
import os
import sys
import time
from pathlib import Path

import torch
import torch.nn as nn

# Support running as __main__ (e.g. python m2r/bench/bench_layers.py)
# and as a package (e.g. python -m m2r.bench.suites.bench_layers).
if __package__ is None or "m2r.bench" in __package__:
    # Running directly as __main__ — add repo root to sys.path so
    # absolute imports into m2r.* resolve.
    _root = Path(__file__).resolve().parents[3]  # m2r/bench/suites → m2r → repo root
    if str(_root) not in sys.path:
        sys.path.insert(0, str(_root))
    from m2r.config import ModelConfig
    from m2r.model.core import Model, Block
    from m2r.model.swa import SlidingWindowAttention
    from m2r.model.lin_attn import LinearAttention
    from m2r.model.mlp import RMSNorm
else:
    from ...config import ModelConfig
    from ...model.core import Model, Block
    from ...model.swa import SlidingWindowAttention
    from ...model.lin_attn import LinearAttention
    from ...model.mlp import RMSNorm


def benchmark_swa(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> dict:
    """Benchmark SlidingWindowAttention in isolation.

    SWA requires seq_len % window == 0. We round up to the nearest multiple.
    """
    model = SlidingWindowAttention(config)
    # Align seq_len to window boundary
    aligned = ((seq_len + config.window - 1) // config.window) * config.window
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

    return {
        "component": "sliding_window_attention",
        "seq_len": aligned,
        "mean_ms": sum(times) / len(times),
        "min_ms": min(times),
        "max_ms": max(times),
        "p95_ms": sorted(times)[int(len(times) * 0.95)],
    }


def benchmark_lin_attn(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> dict:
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

    return {
        "component": "linear_attention",
        "seq_len": aligned,
        "mean_ms": sum(times) / len(times),
        "min_ms": min(times),
        "max_ms": max(times),
        "p95_ms": sorted(times)[int(len(times) * 0.95)],
    }


def benchmark_mlp(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> dict:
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

    return {
        "component": "glu_mlp",
        "seq_len": seq_len,
        "mean_ms": sum(times) / len(times),
        "min_ms": min(times),
        "max_ms": max(times),
        "p95_ms": sorted(times)[int(len(times) * 0.95)],
    }


def benchmark_rmsnorm(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100) -> dict:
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

    return {
        "component": "rmsnorm",
        "seq_len": seq_len,
        "mean_ms": sum(times) / len(times),
        "min_ms": min(times),
        "max_ms": max(times),
        "p95_ms": sorted(times)[int(len(times) * 0.95)],
    }


def benchmark_full_model(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 50) -> dict:
    """Benchmark full model forward pass."""
    model = Model(config)
    model.eval()

    idx = torch.randint(0, config.vocab_size, (1, seq_len), device=device)
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)

    # Warmup
    _ = model.body(idx, mask)
    torch.compiler.reset()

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

    return {
        "component": "full_model_forward",
        "seq_len": seq_len,
        "mean_ms": sum(times_fw) / len(times_fw),
        "min_ms": min(times_fw),
        "max_ms": max(times_fw),
        "p95_ms": sorted(times_fw)[int(len(times_fw) * 0.95)],
        "backward_mean_ms": sum(times_bw) / len(times_bw) if times_bw else None,
        "backward_min_ms": min(times_bw) if times_bw else None,
    }


def benchmark_param_count(config: ModelConfig) -> dict:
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

    return {
        "total_params": total,
        "bf16_size_mb": bf16_size / (1024 * 1024),
        "fp32_size_mb": fp32_size / (1024 * 1024),
        "top_params": params_sorted[:5],
    }


def run_benchmarks(config: ModelConfig, seq_lens: list[int] = None, output_dir: str = "m2r/bench"):
    """Run all benchmarks and write results."""
    if seq_lens is None:
        seq_lens = [64, 128, 256, 512]

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    results = []

    print("=" * 60)
    print("M2R v0 Component Benchmarks")
    print("=" * 60)
    print(f"Config: d={config.d_model}, layers={config.n_layers}, "
          f"types={config.layer_types}")
    print(f"Seq lengths: {seq_lens}")
    print(f"Device: CPU (torch version: {torch.__version__})")
    print("=" * 60)

    # Param count benchmark
    print("\n[1/7] Parameter count...")
    param_info = benchmark_param_count(config)
    print(f"  Total params: {param_info['total_params']:,}")
    print(f"  BF16 size: {param_info['bf16_size_mb']:.1f} MB")
    print(f"  FP32 size: {param_info['fp32_size_mb']:.1f} MB")
    results.append({"benchmark": "param_count", **param_info})

    # Per-seq-len benchmarks
    for seq_len in seq_lens:
        print(f"\n[Seq len: {seq_len}]")

        # SWA
        print("  Swa attention...")
        swa_result = benchmark_swa(config, seq_len)
        results.append(swa_result)
        print(f"    mean={swa_result['mean_ms']:.1f}ms, "
              f"min={swa_result['min_ms']:.1f}ms, "
              f"p95={swa_result['p95_ms']:.1f}ms")

        # LinearAttention
        print("  Linear attention...")
        lin_result = benchmark_lin_attn(config, seq_len)
        results.append(lin_result)
        print(f"    mean={lin_result['mean_ms']:.1f}ms, "
              f"min={lin_result['min_ms']:.1f}ms, "
              f"p95={lin_result['p95_ms']:.1f}ms")

        # GLU-MLP
        print("  GLU-MLP...")
        mlp_result = benchmark_mlp(config, seq_len)
        results.append(mlp_result)
        print(f"    mean={mlp_result['mean_ms']:.1f}ms, "
              f"min={mlp_result['min_ms']:.1f}ms, "
              f"p95={mlp_result['p95_ms']:.1f}ms")

        # RMSNorm
        print("  RMSNorm...")
        rms_result = benchmark_rmsnorm(config, seq_len)
        results.append(rms_result)
        print(f"    mean={rms_result['mean_ms']:.1f}ms, "
              f"min={rms_result['min_ms']:.1f}ms, "
              f"p95={rms_result['p95_ms']:.1f}ms")

    # Full model benchmark
    print("\n[Full model]")
    full_result = benchmark_full_model(config, seq_lens[-1])
    results.append(full_result)
    print(f"  Forward: mean={full_result['mean_ms']:.1f}ms, "
          f"min={full_result['min_ms']:.1f}ms")
    if full_result.get("backward_mean_ms"):
        print(f"  Backward: mean={full_result['backward_mean_ms']:.1f}ms")

    # Write CSV
    csv_path = output_path / "benchmarks.csv"
    headers = ["benchmark", "component", "seq_len", "mean_ms", "min_ms", "max_ms", "p95_ms",
               "bf16_size_mb", "fp32_size_mb", "total_params",
               "backward_mean_ms", "backward_min_ms"]

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults written to {csv_path}")
    print("=" * 60)

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark M2R v0 model components")
    parser.add_argument("--seq-len", nargs="+", type=int, default=[64, 128, 256, 512],
                        help="Sequence lengths to benchmark")
    parser.add_argument("--output-dir", default="m2r/bench",
                        help="Directory to save benchmark results")
    args = parser.parse_args()

    config = ModelConfig()
    run_benchmarks(config, seq_lens=args.seq_len, output_dir=args.output_dir)
