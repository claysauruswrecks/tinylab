#!/usr/bin/env python3
"""Unified CPU benchmark runner.

Runs all component benchmarks + all model family benchmarks.
Outputs a single CSV with all results.

Usage:
    uv run -m tinylab.bench.suites.benchmark_runner --smoke
    uv run -m tinylab.bench.suites.benchmark_runner --seq-len 64 128 256
    uv run -m tinylab.bench.suites.benchmark_runner --components-only
    uv run -m tinylab.bench.suites.benchmark_runner --families-only
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path
from typing import Any

import torch


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Unified CPU benchmark runner")
    parser.add_argument("--seq-len", nargs="+", type=int, default=[64, 128, 256])
    parser.add_argument("--d-model", type=int, default=64)
    parser.add_argument("--n-layers", type=int, default=1)
    parser.add_argument("--smoke", action="store_true", help="Use tiny dims")
    parser.add_argument("--components-only", action="store_true", help="Only component benchmarks")
    parser.add_argument("--families-only", action="store_true", help="Only family benchmarks")
    parser.add_argument("--output-dir", default="tinylab/bench/output")
    return parser.parse_args()


def _benchmark_component(component_name: str, d_model: int, seq_len: int) -> dict:
    """Benchmark a single component. Returns row dict for CSV."""
    from tinylab.config import ModelConfig
    from tinylab.model.swa import SlidingWindowAttention, swa_mask
    from tinylab.model.lin_attn import LinearAttention
    from tinylab.model.mlp import RMSNorm

    cfg = ModelConfig(d_model=d_model, vocab_size=512, n_layers=1, layer_types=("swa",))
    mask = swa_mask(cfg, dtype=torch.float32)
    row: dict[str, Any] = {"component": component_name, "seq_len": seq_len}

    if component_name == "swa_block":
        comp = SlidingWindowAttention(cfg).to("cpu")
        x = torch.randn(1, seq_len, d_model, device="cpu")
        times: list[float] = []
        for _ in range(50):
            t0 = time.perf_counter()
            _ = comp(x, mask)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)
        row["mean_ms"] = round(sum(times) / len(times), 3)
        row["tok_s"] = round((1 * seq_len) / (row["mean_ms"] / 1000), 1)

    elif component_name == "lin_attn":
        comp = LinearAttention(cfg).to("cpu")
        x = torch.randn(1, seq_len, d_model, device="cpu")
        times = []
        for _ in range(50):
            t0 = time.perf_counter()
            _ = comp(x)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)
        row["mean_ms"] = round(sum(times) / len(times), 3)
        row["tok_s"] = round((1 * seq_len) / (row["mean_ms"] / 1000), 1)

    elif component_name == "rmsnorm":
        comp = RMSNorm(d_model, cfg.rms_eps).to("cpu")
        x = torch.randn(1, seq_len, d_model, device="cpu")
        times = []
        for _ in range(50):
            t0 = time.perf_counter()
            _ = comp(x)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)
        row["mean_ms"] = round(sum(times) / len(times), 3)
        row["tok_s"] = round((1 * seq_len) / (row["mean_ms"] / 1000), 1)

    else:
        row["error"] = f"Unknown component: {component_name}"

    return row


def _benchmark_family(family_name: str, d_model: int, n_layers: int, seq_len: int, n_steps: int) -> dict:
    """Benchmark a single model family. Returns row dict for CSV."""
    from tinylab.bench.suites.bench_all_families import build_model, _body_with_mask, _estimate_l3_mb

    try:
        model, mask = build_model(family_name, d_model=d_model, n_layers=n_layers)
    except Exception as e:
        return {"family": family_name, "seq_len": seq_len, "error": str(e)}

    batch_size = 1
    idx = torch.randint(0, 512, (batch_size, seq_len))

    # Forward
    t0 = time.perf_counter()
    for _ in range(n_steps):
        _ = _body_with_mask(model, idx, mask)
    fwd_ms = (time.perf_counter() - t0) / n_steps * 1000
    tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1) if fwd_ms > 0 else 0

    # Backward
    model.train()
    t0 = time.perf_counter()
    for _ in range(max(1, n_steps // 4)):
        model.zero_grad()
        out = _body_with_mask(model, idx, mask)
        out.sum().backward()
    bwd_ms = (time.perf_counter() - t0) / max(1, n_steps // 4) * 1000

    return {
        "family": family_name,
        "seq_len": seq_len,
        "forward_ms": round(fwd_ms, 3),
        "backward_ms": round(bwd_ms, 3),
        "tok_s": tok_s,
        "l3_cache_mb": round(_estimate_l3_mb(model), 2),
        "model_type": type(model).__name__,
    }


def run(
    components_only: bool = False,
    families_only: bool = False,
    seq_lens: list[int] | None = None,
    d_model: int = 64,
    n_layers: int = 1,
    n_steps: int = 5,
    output_dir: str = "tinylab/bench/output",
) -> None:
    """Run all benchmarks and write CSV."""
    if seq_lens is None:
        seq_lens = [64, 128, 256]

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    csv_path = Path(output_dir) / "unified_benchmark_results.csv"

    rows: list[dict[str, Any]] = []
    header = [
        "type", "name", "seq_len", "forward_ms", "backward_ms",
        "tok_s", "l3_cache_mb", "model_type", "error",
    ]

    print("=" * 60)
    print("CPU Benchmark Runner")
    print("=" * 60)
    print(f"Seq lengths: {seq_lens}")
    print(f"d_model={d_model}, n_layers={n_layers}, n_steps={n_steps}")
    print("=" * 60)

    # Component benchmarks
    if not families_only:
        components = ["swa_block", "lin_attn", "rmsnorm"]
        print(f"\n[Components] {len(components)} components x {len(seq_lens)} seq_lens = {len(components) * len(seq_lens)} runs")
        for comp_name in components:
            for seq_len in seq_lens:
                row = _benchmark_component(comp_name, d_model, seq_len)
                row["type"] = "component"
                row["name"] = comp_name
                rows.append({k: row.get(k, "") for k in header})
                print(f"  {comp_name} seq={seq_len}: {row.get('tok_s', '?')} tok/s")

    # Family benchmarks
    if not components_only:
        families = [
            "v0", "v1", "v2", "hybrid", "sandwich", "composition",
            "rlt", "coconut", "lotus", "codi", "simcot", "fprm",
            "best_block", "chain_pool", "spec_router", "ultra",
        ]
        print(f"\n[Families] {len(families)} families x {len(seq_lens)} seq_lens = {len(families) * len(seq_lens)} runs")
        for family in families:
            for seq_len in seq_lens:
                row = _benchmark_family(family, d_model, n_layers, seq_len, n_steps)
                row["type"] = "family"
                row["name"] = family
                rows.append({k: row.get(k, "") for k in header})
                print(f"  {family} seq={seq_len}: {row.get('tok_s', '?')} tok/s, bwd={row.get('backward_ms', '?')}ms")

    # Write CSV
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nResults written to {csv_path}")
    print(f"Total rows: {len(rows)}")
    print("=" * 60)


if __name__ == "__main__":
    args = parse_args()

    if args.smoke:
        seq_lens = [64]
        d_model = 64
        n_layers = 1
        n_steps = 3
    else:
        seq_lens = args.seq_len
        d_model = args.d_model
        n_layers = args.n_layers
        n_steps = 5

    run(
        components_only=args.components_only,
        families_only=args.families_only,
        seq_lens=seq_lens,
        d_model=d_model,
        n_layers=n_layers,
        n_steps=n_steps,
        output_dir=args.output_dir,
    )
