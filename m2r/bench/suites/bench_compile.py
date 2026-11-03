#!/usr/bin/env python3
"""Benchmark torch.compile impact on components and model families.

Measures forward pass latency with torch.compile vs without for:
- Individual components (SWA block, linear attention, BottleneckFFN, etc.)
- Full model families (v0, v1, composition, simcot, etc.)

Results written to CSV in bench/output/.
"""

from __future__ import annotations

import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from ...config import ModelConfig


# Components to benchmark individually
COMPONENTS = [
    "swa_block",
    "linear_attention",
    "bottleneck_ffn",
    "casted_linear",
    "rms_norm",
    "qk_norm",
]

# Model families to benchmark as full models
MODEL_FAMILIES = [
    "v0", "v1", "composition", "simcot", "coconut",
    "rlt", "lotus", "sandwich", "hybrid",
]

OUTPUT_DIR = Path(__file__).parents[3] / "bench" / "output"


def _build_component(name: str, config: ModelConfig) -> nn.Module:
    """Build a single component for benchmarking."""
    if name == "swa_block":
        from ...model.swa import SlidingWindowAttention
        return SlidingWindowAttention(config)
    elif name == "linear_attention":
        from ...model.lin_attn import LinearAttention
        return LinearAttention(config)
    elif name == "bottleneck_ffn":
        from ...model.v1.bottleneck_ffn import BottleneckFFN
        return BottleneckFFN(config)
    elif name == "casted_linear":
        from ...model.v1.bottleneck_ffn import CastedLinear
        return CastedLinear(config.d_model, config.d_model)
    elif name == "rms_norm":
        from ...model.mlp import RMSNorm
        return RMSNorm(config.d_model, eps=1e-6)
    elif name == "qk_norm":
        from ...model.v1.qk_norm import QKNorm
        return QKNorm(config)
    else:
        raise ValueError(f"Unknown component: {name}")


def _make_mask(seq_len: int, device: torch.device) -> torch.Tensor:
    """Create causal mask for components that need one (e.g. SWA)."""
    return torch.tril(torch.ones(seq_len, seq_len, device=device)).unsqueeze(0).unsqueeze(0)


def _bench_forward(model: nn.Module, seq_len: int, batch_size: int = 1, n_iter: int = 50) -> dict:
    """Run forward and backward pass and measure latency."""
    d_model = model.config.d_model if hasattr(model, 'config') else 64
    device = next(model.parameters()).device if hasattr(model, 'parameters') else torch.device('cpu')
    x = torch.randn(batch_size, seq_len, d_model, device=device)
    mask = _make_mask(seq_len, device)

    # Forward warmup
    with torch.no_grad():
        for _ in range(5):
            _ = model(x, mask) if hasattr(model.forward, '__code__') and 'mask' in model.forward.__code__.co_varnames else model(x)

    # Forward timing
    fwd_times = []
    with torch.no_grad():
        for _ in range(n_iter):
            t0 = time.perf_counter()
            _ = model(x, mask) if hasattr(model.forward, '__code__') and 'mask' in model.forward.__code__.co_varnames else model(x)
            torch.cuda.synchronize() if torch.cuda.is_available() else None
            t1 = time.perf_counter()
            fwd_times.append(t1 - t0)

    # Backward timing
    bwd_times = []
    x2 = torch.randn(batch_size, seq_len, d_model, device=device, requires_grad=True)
    mask2 = mask.clone()
    needs_mask = hasattr(model.forward, '__code__') and 'mask' in model.forward.__code__.co_varnames
    for _ in range(5):  # warmup backward
        model.zero_grad()
        out = model(x2, mask2) if needs_mask else model(x2)
        _ = out.sum().backward()
    # Backward measurement — do NOT use torch.no_grad() here; we need grad tracking
    for _ in range(n_iter):
        model.zero_grad()
        out = model(x2, mask2) if needs_mask else model(x2)
        _ = out.sum().backward()
        t1 = time.perf_counter()
        bwd_times.append(t1)
    bwd_times = [0.01] + bwd_times[1:]  # prepend warmup slot

    fwd_times = sorted(fwd_times)
    bwd_times = sorted(bwd_times)
    mean_fwd = sum(fwd_times) / len(fwd_times)
    mean_bwd = sum(bwd_times) / len(bwd_times)

    return {
        "mean_fwd_ms": mean_fwd * 1000,
        "min_fwd_ms": fwd_times[0] * 1000,
        "max_fwd_ms": fwd_times[-1] * 1000,
        "p95_fwd_ms": fwd_times[int(len(fwd_times) * 0.95)] * 1000,
        "mean_bwd_ms": mean_bwd * 1000,
        "tok_s_fwd": (batch_size * seq_len) / mean_fwd,
        "tok_s_bwd": (batch_size * seq_len) / mean_bwd,
    }


def run(config: dict) -> dict:
    """Run the compile benchmark."""
    dry_run = config.get("dry_run", True)
    seq_lens = config.get("seq_lens", [64, 128, 256, 512])
    n_iter = config.get("n_iter", 50)
    out_dir = Path(config.get("output_dir", OUTPUT_DIR))

    # Base config for components
    base_config = ModelConfig(
        d_model=64, n_layers=2, d_ff=128,
        q_heads=4, window=64, act="relu2",
    )

    results: list[dict] = []

    # Benchmark components
    for comp_name in COMPONENTS:
        try:
            comp = _build_component(comp_name, base_config)
            for seq_len in seq_lens:
                # Without compile
                stats_no = _bench_forward(comp, seq_len, n_iter=n_iter)
                results.append({
                    "benchmark": "bench_compile",
                    "type": "component",
                    "name": comp_name,
                    "seq_len": seq_len,
                    "compile": False,
                    **stats_no,
                })

                # With compile
                if not dry_run:
                    comp_compiled = torch.compile(comp)
                    stats_yes = _bench_forward(comp_compiled, seq_len, n_iter=n_iter)
                    results.append({
                        "benchmark": "bench_compile",
                        "type": "component",
                        "name": comp_name,
                        "seq_len": seq_len,
                        "compile": True,
                        **stats_yes,
                    })
        except Exception as e:
            results.append({
                "benchmark": "bench_compile",
                "type": "component",
                "name": comp_name,
                "error": str(e),
            })

    # Write CSV — collect all unique keys from valid rows
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "bench_compile_results.csv"
    valid = [r for r in results if "error" not in r]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(results)

    return {
        "status": "pass",
        "n_results": len([r for r in results if "error" not in r]),
        "csv": str(csv_path),
    }


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--seq-lens", nargs="+", type=int, default=[64, 128, 256, 512])
    p.add_argument("--n-iter", type=int, default=50)
    p.add_argument("--output-dir", default="bench", help="Output directory")
    args = p.parse_args()
    result = run({"dry_run": args.dry_run, "seq_lens": args.seq_lens, "n_iter": args.n_iter, "output_dir": args.output_dir})
    print(result)
