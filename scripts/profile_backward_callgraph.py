"""Profile the backward pass with Python-level call graph.

Uses torch.autograd.profiler with record_shapes=True to get both
ATen kernels AND the autograd engine evaluation stack (Python functions
that represent autograd operations).

This shows the call graph: which autograd operations (MmBackward,
BmmBackward, etc.) dominate, which map back to which Python functions.

Usage:
    python scripts/profile_backward_callgraph.py

Output shows the top 40 autograd operations by time, grouped by
which Python source file/line they came from.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import time
import torch
import torch.autograd.profiler as profiler
from tinylab.config import Config
from tinylab.train.models import build_model


def make_model():
    """Build and compile the model."""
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

    model = build_model(config, "composition", n_rounds=3, n_experts=3, logo=True, logo_local_mode="ssd")
    model = model.eval()
    model.enable_compile(mode="reduce-overhead")

    # Warmup
    x = torch.randint(0, 256, (4, 16384))
    t = torch.randint(0, 256, (4, 16384))
    loss = model.compiled_loss(x, t, None)
    loss.backward()
    del loss, x, t
    return model


def parse_callgraph(prof, top_n=50):
    """Parse profiler output into a call graph with Python source info."""
    # Get all events with stack traces
    events = prof.key_averages(group_by_input_shape=True, group_by_stack_n=1)

    # Aggregate by full stack trace
    by_stack = {}
    for event in events:
        stack = event.stack
        if not stack:
            continue
        key = str(stack[-1]) if stack else event.key
        by_stack[key] = by_stack.get(key, 0) + event.self_cpu_time_total

    # Sort by time
    sorted_stacks = sorted(by_stack.items(), key=lambda x: x[1], reverse=True)

    # Also aggregate by function name (leaf)
    by_func = {}
    for event in events:
        by_func[event.key] = by_func.get(event.key, 0) + event.self_cpu_time_total

    sorted_funcs = sorted(by_func.items(), key=lambda x: x[1], reverse=True)

    return sorted_stacks[:top_n], sorted_funcs[:top_n]


def analyze_callgraph(sorted_stacks, sorted_funcs):
    """Analyze the call graph and map to source locations."""
    # Map known autograd operations to source files
    # aten::bmm -> matrix multiply (used everywhere)
    # aten::mm -> matrix multiply
    # aten::mul -> element-wise multiply
    # aten::native_layer_norm_backward -> LayerNorm backward
    # aten::silu_backward -> GLU activation backward
    # SoftmaxBackward0 -> attention softmax backward

    print("\n=== Python Call Graph (Top 40 by self time) ===")
    print(f"\n{'Stack (last frame)':60s} {'Time (ms)':>10s}")
    print("-" * 72)
    for stack_str, ms in sorted_stacks:
        # Extract just the last frame (deepest)
        frames = stack_str.split('\n') if '\n' in stack_str else [stack_str]
        last_frame = frames[-1].strip() if frames else stack_str
        # Truncate long frame names
        if len(last_frame) > 58:
            last_frame = '...' + last_frame[-55:]
        print(f"  {last_frame:60s} {ms:10.1f}")

    print(f"\n=== ATen Kernel Breakdown (Top 20) ===")
    print(f"\n{'Function':45s} {'Time (ms)':>10s}  {'%':>6s}")
    print("-" * 62)
    total = sum(ms for _, ms in sorted_funcs)
    for name, ms in sorted_funcs[:20]:
        pct = ms / total * 100 if total > 0 else 0
        print(f"  {name:45s} {ms:10.1f}  {pct:5.1f}%")
    if len(sorted_funcs) > 20:
        remaining = total - sum(ms for _, ms in sorted_funcs[:20])
        pct_remaining = 100 - sum(ms / total * 100 for _, ms in sorted_funcs[:20])
        print(f"  {'... (remaining)':45s} {remaining:10.1f}  {pct_remaining:5.1f}%")


def main():
    print("=" * 70)
    print("Backward Pass Call Graph Profiler")
    print("=" * 70)

    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 70}")
        print(f"Shape: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model = make_model()

        x = torch.randint(0, 256, (batch_size, seq_len))
        t = torch.randint(0, 256, (batch_size, seq_len))

        loss = model.compiled_loss(x, t, None)

        with profiler.profile(record_shapes=True, profile_memory=True, use_cpu=True) as prof:
            loss.backward()

        sorted_stacks, sorted_funcs = parse_callgraph(prof)
        analyze_callgraph(sorted_stacks, sorted_funcs)

        del x, t, loss, model

    print("\n" + "=" * 70)
    print("CALL GRAPH PROFILING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
