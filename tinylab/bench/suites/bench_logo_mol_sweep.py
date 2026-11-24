#!/usr/bin/env python3
"""Sweep benchmark for LoGo+MoL from 8k to 32k seq_len.

Runs only the LoGo+MoL relevant benchmarks to minimize memory usage.
Skips backward pass at seq_len >= 8192.
"""

import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from ...config import ModelConfig
from ..results_struct import BenchmarkResult, FullModelBenchmarkResult


def benchmark_logo_attention(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 20) -> BenchmarkResult:
    from ...model.logo_attention import LoGoAttention
    model = LoGoAttention(
        d_model=config.d_model, q_heads=config.q_heads, d_head=config.d_head,
        kv_heads=config.kv_heads, window=config.window if config.window > 0 else 256, pool_ratio=4,
    )
    x = torch.randn(1, seq_len, config.d_model, device=device)
    # 1D mask — LoGoAttention ignores mask, only uses it for API compat
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)
    with torch.no_grad():
        _ = model(x, mask)
    torch.compiler.reset()
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return BenchmarkResult(
        component="logo_attention", seq_len=seq_len,
        mean_ms=sum(times) / len(times), min_ms=min(times),
        max_ms=max(times), p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_thin_block_swa(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 20) -> BenchmarkResult:
    from ...model.mixture_of_layers import ThinBlock
    d = config.d_model
    model = ThinBlock(d_thin=d, n_heads=config.q_heads, d_ff=config.d_ff,
                      window=config.window if config.window > 0 else 256, use_delta=False,
                      rms_eps=config.rms_eps)
    x = torch.randn(1, seq_len, d, device=device)
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return BenchmarkResult(
        component="thin_block_swa", seq_len=seq_len,
        mean_ms=sum(times) / len(times), min_ms=min(times),
        max_ms=max(times), p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_thin_block_delta(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 20) -> BenchmarkResult:
    from ...model.mixture_of_layers import ThinBlock
    d = config.d_model
    model = ThinBlock(d_thin=d, n_heads=config.q_heads, d_ff=config.d_ff,
                      window=0, use_delta=True, rms_eps=config.rms_eps)
    x = torch.randn(1, seq_len, d, device=device)
    with torch.no_grad():
        _ = model(x)
    torch.compiler.reset()
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model(x)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return BenchmarkResult(
        component="thin_block_delta", seq_len=seq_len,
        mean_ms=sum(times) / len(times), min_ms=min(times),
        max_ms=max(times), p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_split_stage_hybrid(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 20) -> BenchmarkResult:
    from ...model.mixture_of_layers import SplitStageHybrid
    stage = SplitStageHybrid(
        d_model=config.d_model, d_thin=256, n_blocks=4, k_active=1,
        d_ff=config.d_ff, window=config.window if config.window > 0 else 256,
        n_shared=1, rms_eps=config.rms_eps,
    )
    x = torch.randn(1, seq_len, config.d_model, device=device)
    # Use 1D mask (float) — SplitStageHybrid passes it to shared blocks
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)
    with torch.no_grad():
        _ = stage(x, mask)
    torch.compiler.reset()
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = stage(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return BenchmarkResult(
        component="split_stage_hybrid", seq_len=seq_len,
        mean_ms=sum(times) / len(times), min_ms=min(times),
        max_ms=max(times), p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_split_stage_hybrid_logo(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 20) -> BenchmarkResult:
    from ...model.mixture_of_layers import SplitStageHybrid
    from ...model.logo_attention import LoGoAttention
    d = config.d_model
    window = config.window if config.window > 0 else 256
    stage = SplitStageHybrid(
        d_model=d, d_thin=256, n_blocks=4, k_active=1,
        d_ff=config.d_ff, window=window, n_shared=1, rms_eps=config.rms_eps,
    )
    stage.shared_blocks = nn.ModuleList([
        LoGoAttention(d_model=d, q_heads=config.q_heads, d_head=config.d_head,
                      kv_heads=config.kv_heads, window=window, pool_ratio=4)
    ])
    x = torch.randn(1, seq_len, d, device=device)
    # Use 1D mask (float) — SplitStageHybrid passes it to shared blocks
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)
    with torch.no_grad():
        _ = stage(x, mask)
    torch.compiler.reset()
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = stage(x, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return BenchmarkResult(
        component="split_stage_hybrid_logo", seq_len=seq_len,
        mean_ms=sum(times) / len(times), min_ms=min(times),
        max_ms=max(times), p95_ms=sorted(times)[int(len(times) * 0.95)],
    )


def benchmark_composition_model_logo(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 10,
                                      do_backward: bool = True, **model_kwargs) -> FullModelBenchmarkResult:
    from ...model.composition_model import CompositionModel
    from ...model.mixture_of_layers import SplitStageHybrid
    from ...model.logo_attention import LoGoAttention

    comp_model = CompositionModel(
        config, mol_enabled=True,
        **{k: v for k, v in model_kwargs.items() if k not in ("mol_enabled",)},
    )
    comp_model.eval()

    for block in comp_model.blocks:
        if isinstance(block, SplitStageHybrid):
            d = config.d_model
            window = config.window if config.window > 0 else 256
            block.shared_blocks = nn.ModuleList([
                LoGoAttention(d_model=d, q_heads=config.q_heads, d_head=config.d_head,
                              kv_heads=config.kv_heads, window=window, pool_ratio=4)
            ])

    idx = torch.randint(0, config.vocab_size, (1, seq_len), device=device)
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)

    _ = comp_model.body(idx, mask)
    torch.compiler.reset()

    times_fw = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = comp_model.body(idx, mask)
        t1 = time.perf_counter()
        times_fw.append((t1 - t0) * 1000)

    tok_s_fwd = seq_len / (sum(times_fw) / len(times_fw)) * 1000 if times_fw else None

    if do_backward:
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
        tok_s_bwd = seq_len / (sum(times_bw) / len(times_bw)) * 1000 if times_bw else None
    else:
        times_bw = []
        tok_s_bwd = None

    return FullModelBenchmarkResult(
        component="composition_model_logo", seq_len=seq_len,
        mean_ms=sum(times_fw) / len(times_fw), min_ms=min(times_fw),
        max_ms=max(times_fw), p95_ms=sorted(times_fw)[int(len(times_fw) * 0.95)],
        backward_mean_ms=sum(times_bw) / len(times_bw) if times_bw else None,
        backward_min_ms=min(times_bw) if times_bw else None,
        tok_s_fwd=tok_s_fwd, tok_s_bwd=tok_s_bwd,
    )


def benchmark_composition_model_mol(config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 10,
                                     do_backward: bool = True, **model_kwargs) -> FullModelBenchmarkResult:
    from ...model.composition_model import CompositionModel
    # Pass mol-specific params explicitly, rest through model_kwargs
    comp_model = CompositionModel(
        config, mol_enabled=True, mol_d_thin=256, mol_n_blocks=4, mol_k_active=1,
        **{k: v for k, v in model_kwargs.items() if k not in ("mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active")},
    )
    comp_model.eval()

    idx = torch.randint(0, config.vocab_size, (1, seq_len), device=device)
    mask = torch.zeros(1, seq_len, dtype=torch.float32, device=device)

    _ = comp_model.body(idx, mask)
    torch.compiler.reset()

    times_fw = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = comp_model.body(idx, mask)
        t1 = time.perf_counter()
        times_fw.append((t1 - t0) * 1000)

    tok_s_fwd = seq_len / (sum(times_fw) / len(times_fw)) * 1000 if times_fw else None

    if do_backward:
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
        tok_s_bwd = seq_len / (sum(times_bw) / len(times_bw)) * 1000 if times_bw else None
    else:
        times_bw = []
        tok_s_bwd = None

    return FullModelBenchmarkResult(
        component="composition_model_mol", seq_len=seq_len,
        mean_ms=sum(times_fw) / len(times_fw), min_ms=min(times_fw),
        max_ms=max(times_fw), p95_ms=sorted(times_fw)[int(len(times_fw) * 0.95)],
        backward_mean_ms=sum(times_bw) / len(times_bw) if times_bw else None,
        backward_min_ms=min(times_bw) if times_bw else None,
        tok_s_fwd=tok_s_fwd, tok_s_bwd=tok_s_bwd,
    )


def run_sweep(config: ModelConfig, seq_lens: list, output_dir: str = "tinylab/bench"):
    print("Available RAM: ~3.5 GB (sweep will skip if mask exceeds 3.0 GB)")
    results = []

    for seq_len in seq_lens:
        print(f"\n{'=' * 60}")
        print(f"Seq len: {seq_len:,}")
        print(f"{'=' * 60}")

        # Memory estimate for LoGo pooled global attention: [1,1,T,pool_ratio*d] — negligible
        # SplitStageHybrid mask is 1D [1,T] = seq_len * 4 bytes
        mask_gb = (1 * seq_len * 4) / 1e9
        print(f"  Mask memory (1D): {mask_gb:.3f} GB")
        # Skip if 1D mask > 3 GB (should never happen for seq_len <= 32k)
        if mask_gb > 3.0:
            print(f"  SKIPPED: mask {mask_gb:.1f}GB > 3.0GB limit")
            continue

        do_backward = seq_len < 8192
        iters = 10 if seq_len >= 8192 else 20

        # 1. LoGoAttention
        print("  LoGoAttention...")
        r = benchmark_logo_attention(config, seq_len, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 2. ThinBlock SWA
        print("  ThinBlock SWA...")
        r = benchmark_thin_block_swa(config, seq_len, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 3. ThinBlock Delta
        print("  ThinBlock Delta...")
        r = benchmark_thin_block_delta(config, seq_len, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 4. SplitStageHybrid (SWA shared)
        print("  SplitStageHybrid (SWA shared)...")
        r = benchmark_split_stage_hybrid(config, seq_len, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 5. SplitStageHybrid (LoGo shared)
        print("  SplitStageHybrid (LoGo shared)...")
        r = benchmark_split_stage_hybrid_logo(config, seq_len, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 6. CompositionModel + MoL (no LoGo, baseline MoL)
        print("  CompositionModel + MoL (d_thin=256, n_blocks=4, k=1)...")
        r = benchmark_composition_model_mol(config, seq_len, iters=iters, do_backward=do_backward,
                                             mol_d_thin=256, mol_n_blocks=4, mol_k_active=1)
        results.append(r.to_dict())
        print(f"    fwd={r.mean_ms:.1f}ms, tok_s={r.tok_s_fwd:,.0f}")
        if r.backward_mean_ms:
            print(f"    bwd={r.backward_mean_ms:.1f}ms, tok_s_bwd={r.tok_s_bwd:,.0f}")

        # 7. CompositionModel + LoGo + MoL
        print("  CompositionModel + LoGo + MoL...")
        r = benchmark_composition_model_logo(config, seq_len, iters=iters, do_backward=do_backward,
                                              mol_d_thin=256, mol_n_blocks=4, mol_k_active=1)
        results.append(r.to_dict())
        print(f"    fwd={r.mean_ms:.1f}ms, tok_s={r.tok_s_fwd:,.0f}")
        if r.backward_mean_ms:
            print(f"    bwd={r.backward_mean_ms:.1f}ms, tok_s_bwd={r.tok_s_bwd:,.0f}")

    # Write CSV
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    csv_path = output_path / "bench_logo_mol_sweep.csv"

    headers = ["benchmark", "component", "seq_len", "mean_ms", "min_ms", "max_ms", "p95_ms",
               "backward_mean_ms", "backward_min_ms", "tok_s_fwd", "tok_s_bwd"]
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)

    print(f"\n{'=' * 60}")
    print(f"Results written to {csv_path}")
    print(f"{'=' * 60}")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seq-len", nargs="+", type=int, default=[8192, 16384, 32768])
    parser.add_argument("--output-dir", default="tinylab/bench")
    args = parser.parse_args()

    config = ModelConfig()
    run_sweep(config, seq_lens=args.seq_len, output_dir=args.output_dir)
