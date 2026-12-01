#!/usr/bin/env python3
"""Profile Inductor fused kernels with enable_kernel_profile=True.

Enables torch._inductor.config.cpp.enable_kernel_profile = True so that
torch.profiler reports fused kernel names like
graph_0_cpp_fused__mkl_linear_add_mul_relu_151 instead of raw aten ops.

This tells us whether Inductor is already fusing our bottlenecks or
leaving them as separate unfused ops.

Usage:
    python scripts/profile_inductor_kernels.py
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"
os.environ["TORCHINDUCTOR_FREEZING"] = "1"
os.environ["TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS"] = "CPP"

import json
import time
import torch
import torch.profiler as profiler

# Enable kernel profiling for the C++ Inductor backend
torch._inductor.config.cpp.enable_kernel_profile = True

from tinylab.config import Config
from tinylab.train.models import build_model


def make_compiled_model():
    """Build and compile the model with max-autotune."""
    config = Config()
    object.__setattr__(config.model, "type", "composition")
    object.__setattr__(config.model, "d_model", 256)
    object.__setattr__(config.model, "n_layers", 3)
    object.__setattr__(config.model, "window", 128)
    object.__setattr__(config.model, "d_head", 64)
    object.__setattr__(config.model, "q_heads", 2)
    object.__setattr__(config.model, "kv_heads", 1)
    object.__setattr__(config.model, "d_ff", 256)
    object.__setattr__(config.model, "act", "relu2")
    object.__setattr__(config.model, "vocab_size", 256)
    object.__setattr__(config.model, "rms_eps", 1e-6)
    object.__setattr__(config.model, "logo", True)
    object.__setattr__(config.model, "logo_local_mode", "ssd")
    object.__setattr__(config.model, "logo_window", 32)
    object.__setattr__(config.model, "chunk_size", 512)
    object.__setattr__(config.model, "n_rounds", 3)
    object.__setattr__(config.model, "n_experts", 3)
    object.__setattr__(config.model, "rope_base", 262144.0)
    object.__setattr__(config.model, "logit_bias", "none")

    model = build_model(config, "composition", n_rounds=3, n_experts=3,
                        logo=True, logo_local_mode="ssd")
    model = model.eval()
    model.enable_compile(mode="max-autotune")
    return model


def warmup(model, batch_size, seq_len):
    """Warm up the compiled model."""
    device = next(model.parameters()).device
    x = torch.randint(0, 256, (batch_size, seq_len), device=device)
    t = torch.randint(0, 256, (batch_size, seq_len), device=device)
    loss = model.compiled_loss(x, t, None)
    loss.backward()
    del loss, x, t


def profile_compiled_step(model, batch_size, seq_len, steps=3):
    """Profile compiled training steps with kernel profiling enabled.

    Returns:
        aten_stats: dict of aten op -> total ms
        fused_stats: dict of fused kernel -> total ms
        chrome_trace: path to the exported trace JSON
    """
    T = seq_len
    device = next(model.parameters()).device
    aten_stats = {}
    fused_stats = {}
    trace_path = None

    for step in range(steps):
        x = torch.randint(0, 256, (batch_size, T), device=device)
        t = torch.randint(0, 256, (batch_size, T), device=device)

        with profiler.profile(
            activities=[profiler.ProfilerActivity.CPU],
            record_shapes=False,
            with_stack=False,
            profile_memory=False,
        ) as prof:
            loss = model.compiled_loss(x, t, None)
            loss.backward()

        # Collect stats
        for event in prof.key_averages():
            name = event.key
            ms = event.self_cpu_time_total / 1e6  # ns -> ms

            # Distinguish aten ops from fused kernels
            if name.startswith("aten::"):
                aten_stats[name] = aten_stats.get(name, 0) + ms
            elif "graph_" in name and "fused" in name:
                fused_stats[name] = fused_stats.get(name, 0) + ms
            elif "ProfilerStep" not in name and "CompiledFunction" not in name:
                # Other user/inductor events
                aten_stats[name] = aten_stats.get(name, 0) + ms

        del x, t
        torch.cuda.empty_cache() if torch.cuda.is_available() else None

    # Average over steps
    for k in aten_stats:
        aten_stats[k] /= steps
    for k in fused_stats:
        fused_stats[k] /= steps

    # Export chrome trace for visual inspection
    trace_path = "/Users/couchetard/openagent-workspace/private/tinylab/.hermes/cache/scratch/inductor_trace.json"
    prof.export_chrome_trace(trace_path)

    return aten_stats, fused_stats, trace_path


def print_kernel_analysis(aten_stats, fused_stats, trace_path, batch_size, seq_len):
    """Print formatted analysis of aten ops vs fused kernels."""
    aten_total = sum(aten_stats.values())
    fused_total = sum(fused_stats.values())
    grand_total = aten_total + fused_total

    print(f"\n{'=' * 80}")
    print(f"Inductor Kernel Profile — batch={batch_size}, seq_len={seq_len:,}")
    print(f"{'=' * 80}")
    print(f"Chrome trace: {trace_path}")
    print(f"  (open chrome://tracing in Chrome to inspect)")
    print(f"\n  Total aten op time:    {aten_total:>10.1f} ms")
    print(f"  Total fused kernel:    {fused_total:>10.1f} ms")
    print(f"  Grand total:           {grand_total:>10.1f} ms")

    # --- Top ATen ops ---
    sorted_aten = sorted(aten_stats.items(), key=lambda x: x[1], reverse=True)
    print(f"\n--- Top ATen Operations (unfused) ---")
    print(f"{'Op':50s} {'Time (ms)':>10s}  {'%':>6s}")
    print("-" * 68)
    for name, ms in sorted_aten[:15]:
        pct = ms / aten_total * 100 if aten_total > 0 else 0
        print(f"  {name:50s} {ms:10.1f}  {pct:5.1f}%")
    if len(sorted_aten) > 15:
        remaining = aten_total - sum(ms for _, ms in sorted_aten[:15])
        print(f"  {'... (remaining)':50s} {remaining:10.1f}  {100 - sum(ms/aten_total*100 for _,ms in sorted_aten[:15]):5.1f}%")

    # --- Top Fused Kernels ---
    sorted_fused = sorted(fused_stats.items(), key=lambda x: x[1], reverse=True)
    print(f"\n--- Top Fused Kernels (graph_0_cpp_fused_*) ---")
    print(f"{'Kernel':60s} {'Time (ms)':>10s}  {'%':>6s}")
    print("-" * 78)
    for name, ms in sorted_fused[:20]:
        pct = ms / fused_total * 100 if fused_total > 0 else 0
        # Try to extract the op pattern from the kernel name
        parts = name.split("_")
        if "fused" in parts:
            idx = parts.index("fused")
            if idx + 1 < len(parts):
                ops = "+".join(parts[idx+1:idx+4])  # first 3 ops
                display = f"fused({ops}...)"
            else:
                display = "fused(unknown)"
        else:
            display = name
        print(f"  {display:60s} {ms:10.1f}  {pct:5.1f}%")
    if len(sorted_fused) > 20:
        remaining = fused_total - sum(ms for _, ms in sorted_fused[:20])
        print(f"  {'... (remaining)':60s} {remaining:10.1f}  {100 - sum(ms/fused_total*100 for _,ms in sorted_fused[:20]):5.1f}%")

    # --- Key Insight: Are our bottlenecks fused? ---
    print(f"\n--- Fusion Analysis ---")
    # Check if aten::bmm, aten::mm, aten::matmul appear as separate ops
    matmul_ops = [k for k in sorted_aten if "bmm" in k or "mm" in k or "matmul" in k]
    if matmul_ops:
        print("  WARNING: Matmul ops still appear as separate aten:: entries.")
        print("  Inductor is NOT fusing them. These are candidates for custom kernels.")
        for name, ms in matmul_ops[:5]:
            pct = ms / aten_total * 100 if aten_total > 0 else 0
            print(f"    {name}: {ms:.1f} ms ({pct:.1f}%)")
    else:
        print("  GOOD: No major matmul ops as separate aten:: entries.")
        print("  Matmuls are likely fused into graph_0_cpp_fused_* kernels.")

    # Check element-wise ops
    elem_ops = [k for k in sorted_aten if "mul" in k or "add" in k or "fill" in k or "exp" in k]
    if elem_ops:
        print(f"\n  Element-wise ops still separate (may benefit from TORCHINDUCTOR_VECTORIZE=1):")
        for name, ms in elem_ops[:5]:
            pct = ms / aten_total * 100 if aten_total > 0 else 0
            print(f"    {name}: {ms:.1f} ms ({pct:.1f}%)")


def main():
    print("=" * 80)
    print("Inductor Fused Kernel Profiler")
    print(f"enable_kernel_profile = {torch._inductor.config.cpp.enable_kernel_profile}")
    print(f"VECTORIZE = {os.environ.get('TORCHINDUCTOR_VECTORIZE', 'unset')}")
    print(f"FREEZING = {os.environ.get('TORCHINDUCTOR_FREEZING', 'unset')}")
    print(f"Max-Autotune GEMM = {os.environ.get('TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS', 'unset')}")
    print(f"Torch: {torch.__version__}")
    print("=" * 80)

    all_results = {}

    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 80}")
        print(f"Building and compiling model: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 80}")

        model = make_compiled_model()

        print(f"Warming up compiled model...")
        warmup(model, batch_size, seq_len)
        print("Warmup done.")

        print(f"Profiling {3} steady-state steps...")
        aten_stats, fused_stats, trace_path = profile_compiled_step(
            model, batch_size, seq_len, steps=3
        )

        print_kernel_analysis(aten_stats, fused_stats, trace_path, batch_size, seq_len)

        # Save results to JSON
        all_results[f"bs{batch_size}_sl{seq_len}"] = {
            "aten_ops": aten_stats,
            "fused_kernels": fused_stats,
            "trace_path": trace_path,
        }

        del model
        torch.cuda.empty_cache() if torch.cuda.is_available() else None

    # Save summary JSON
    summary_path = "/Users/couchetard/openagent-workspace/private/tinylab/.hermes/cache/scratch/inductor_kernel_results.json"
    with open(summary_path, "w") as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"\nResults saved to {summary_path}")


if __name__ == "__main__":
    main()
