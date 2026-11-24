#!/usr/bin/env python3
"""Sweep benchmark for LoGo+MoL from 8k to 32k seq_len.

Runs LoGo and MoL component and full-model benchmarks across sequence lengths.
Results written to CSV.

Usage:
    python tinylab/bench/suites/bench_logo_mol_sweep.py --seq-len 8192 16384 32768
"""

import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from ...config import ModelConfig
from ..results_struct import BenchmarkResult, FullModelBenchmarkResult


# ──────────────────────────────────────────────────────────────────
# Component benchmarks (returns BenchmarkResult)
# ──────────────────────────────────────────────────────────────────


def benchmark_logo_attention(
    config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100,
) -> BenchmarkResult:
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


def benchmark_thin_block_swa(
    config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100,
) -> BenchmarkResult:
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


def benchmark_thin_block_delta(
    config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100,
) -> BenchmarkResult:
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


def benchmark_split_stage_hybrid(
    config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100,
) -> BenchmarkResult:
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


def benchmark_split_stage_hybrid_logo(
    config: ModelConfig, seq_len: int, device: str = "cpu", iters: int = 100,
) -> BenchmarkResult:
    """Benchmark SplitStageHybrid with LoGo on shared blocks.

    This is the new design: shared blocks use LoGoAttention (local + global)
    instead of plain SWA, giving routed thin blocks a better global context.
    """
    from ...model.mixture_of_layers import SplitStageHybrid
    from ...model.logo_attention import LoGoAttention

    d = config.d_model
    window = config.window if config.window > 0 else 256

    # Build a SplitStageHybrid but replace shared blocks with LoGo
    stage = SplitStageHybrid(
        d_model=d,
        d_thin=256,
        n_blocks=4,
        k_active=1,
        d_ff=config.d_ff,
        window=window,
        n_shared=1,
        rms_eps=config.rms_eps,
    )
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


# ──────────────────────────────────────────────────────────────────
# Full-model benchmarks (returns FullModelBenchmarkResult)
# ──────────────────────────────────────────────────────────────────


def benchmark_composition_model_mol(
    config: ModelConfig,
    seq_len: int,
    device: str = "cpu",
    iters: int = 50,
    compile_model: bool = False,
    **model_kwargs,
) -> FullModelBenchmarkResult:
    """Benchmark CompositionModel with MoL (no LoGo).

    All layers are replaced with SplitStageHybrid (SWA shared + routed DeltaNet).

    Args:
        config: ModelConfig.
        seq_len: Sequence length.
        device: Device to run on.
        iters: Number of forward iterations.
        compile_model: Whether to use torch.compile.
        **model_kwargs: Extra kwargs for CompositionModel (e.g. n_rounds,
            mol_d_thin, mol_n_blocks, mol_k_active).
    """
    from ...model.composition_model import CompositionModel

    comp_model = CompositionModel(
        config,
        mol_enabled=True,
        mol_d_thin=256,
        mol_n_blocks=4,
        mol_k_active=1,
        **{
            k: v
            for k, v in model_kwargs.items()
            if k not in ("mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active")
        },
    )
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

    # Benchmark backward (fewer iterations to avoid excessive memory)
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
        component="composition_model_mol",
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


def benchmark_composition_model_logo(
    config: ModelConfig,
    seq_len: int,
    device: str = "cpu",
    iters: int = 50,
    compile_model: bool = False,
    **model_kwargs,
) -> FullModelBenchmarkResult:
    """Benchmark CompositionModel with LoGo on shared blocks.

    Replaces shared SWA blocks in SplitStageHybrid with LoGoAttention
    to provide global context for the routed thin blocks.

    Args:
        config: ModelConfig.
        seq_len: Sequence length.
        device: Device to run on.
        iters: Number of forward iterations.
        compile_model: Whether to use torch.compile.
        **model_kwargs: Extra kwargs for CompositionModel (e.g. n_rounds).
    """
    from ...model.composition_model import CompositionModel
    from ...model.mixture_of_layers import SplitStageHybrid
    from ...model.logo_attention import LoGoAttention

    # Build with mol_enabled so shared blocks exist
    comp_model = CompositionModel(
        config,
        mol_enabled=True,
        **{
            k: v
            for k, v in model_kwargs.items()
            if k not in ("mol_enabled",)
        },
    )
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

    # Benchmark backward (fewer iterations to avoid excessive memory)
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
# Sweep runner
# ──────────────────────────────────────────────────────────────────


def run_sweep(
    config: ModelConfig,
    seq_lens: list[int],
    output_dir: str = "tinylab/bench",
    device: str = "cpu",
    iters: int = 100,
    compile_model: bool = False,
) -> list[dict]:
    """Run LoGo+MoL sweep across sequence lengths and write CSV.

    Args:
        config: ModelConfig.
        seq_lens: Sequence lengths to sweep.
        output_dir: Directory to write CSV results.
        device: Device to run benchmarks on.
        iters: Iterations for component benchmarks.
        compile_model: Whether to use torch.compile on full-model benchmarks.

    Returns:
        List of result dicts (one per benchmark per seq_len).
    """
    results: list[dict] = []

    print("=" * 60)
    print("LoGo + MoL Sweep Benchmark")
    print("=" * 60)
    print(f"Config: d={config.d_model}, layers={config.n_layers}")
    print(f"Seq lengths: {[f'{s:,}' for s in seq_lens]}")
    print(f"Device: {device}")
    print(f"Compile: {'ON' if compile_model else 'OFF'}")
    print(f"Component iters: {iters}, Full-model iters: {max(1, iters // 5) * 5}")
    print("=" * 60)

    for seq_len in seq_lens:
        print(f"\n[Seq len: {seq_len:,}]")

        # 1. LoGoAttention
        print("  LoGoAttention (local + global pooled)...")
        r = benchmark_logo_attention(config, seq_len, device=device, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, min={r.min_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 2. ThinBlock SWA
        print("  ThinBlock (SWA, full width)...")
        r = benchmark_thin_block_swa(config, seq_len, device=device, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, min={r.min_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 3. ThinBlock Delta
        print("  ThinBlock (DeltaNet, full width)...")
        r = benchmark_thin_block_delta(config, seq_len, device=device, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, min={r.min_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 4. SplitStageHybrid (SWA shared)
        print("  SplitStageHybrid (shared SWA + routed DeltaNet)...")
        r = benchmark_split_stage_hybrid(config, seq_len, device=device, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, min={r.min_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 5. SplitStageHybrid (LoGo shared)
        print("  SplitStageHybrid (LoGo shared + routed DeltaNet)...")
        r = benchmark_split_stage_hybrid_logo(config, seq_len, device=device, iters=iters)
        results.append(r.to_dict())
        print(f"    mean={r.mean_ms:.1f}ms, min={r.min_ms:.1f}ms, p95={r.p95_ms:.1f}ms")

        # 6. CompositionModel + MoL (baseline MoL)
        print("  CompositionModel (MoL, d_thin=256, n_blocks=4, k=1)...")
        r = benchmark_composition_model_mol(
            config, seq_len, device=device,
            iters=max(1, iters // 5) * 5,
            compile_model=compile_model,
            mol_d_thin=256, mol_n_blocks=4, mol_k_active=1,
        )
        results.append(r.to_dict())
        print(f"    Forward: mean={r.mean_ms:.1f}ms, tok_s_fwd={r.tok_s_fwd:,.0f}")
        if r.backward_mean_ms is not None:
            print(f"    Backward: mean={r.backward_mean_ms:.1f}ms, tok_s_bwd={r.tok_s_bwd:,.0f}")

        # 7. CompositionModel + LoGo + MoL
        print("  CompositionModel (LoGo shared + MoL)...")
        r = benchmark_composition_model_logo(
            config, seq_len, device=device,
            iters=max(1, iters // 5) * 5,
            compile_model=compile_model,
            mol_d_thin=256, mol_n_blocks=4, mol_k_active=1,
        )
        results.append(r.to_dict())
        print(f"    Forward: mean={r.mean_ms:.1f}ms, tok_s_fwd={r.tok_s_fwd:,.0f}")
        if r.backward_mean_ms is not None:
            print(f"    Backward: mean={r.backward_mean_ms:.1f}ms, tok_s_bwd={r.tok_s_bwd:,.0f}")

    # Write CSV
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    csv_path = output_path / "bench_logo_mol_sweep.csv"

    headers = [
        "component",
        "seq_len",
        "mean_ms",
        "min_ms",
        "max_ms",
        "p95_ms",
        "backward_mean_ms",
        "backward_min_ms",
        "tok_s_fwd",
        "tok_s_bwd",
    ]

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(results)

    print(f"\n{'=' * 60}")
    print(f"Results written to {csv_path}")
    print(f"{'=' * 60}")

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LoGo+MoL sweep benchmark")
    parser.add_argument(
        "--seq-len",
        nargs="+",
        type=int,
        default=[8192, 16384, 32768],
        help="Sequence lengths to benchmark",
    )
    parser.add_argument("--output-dir", default="tinylab/bench", help="Directory to save results")
    parser.add_argument("--device", default="cpu", help="Device to run on (cpu/cuda)")
    parser.add_argument("--iters", type=int, default=100, help="Iterations for component benchmarks")
    parser.add_argument("--compile", action="store_true", help="Enable torch.compile")
    args = parser.parse_args()

    config = ModelConfig()
    run_sweep(
        config,
        seq_lens=args.seq_len,
        output_dir=args.output_dir,
        device=args.device,
        iters=args.iters,
        compile_model=args.compile,
    )
