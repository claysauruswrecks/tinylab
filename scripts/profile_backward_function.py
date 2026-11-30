"""Profile backward pass on the UNCOMPILED model with record_function labels.

This gives the Python-level call graph: which of our functions (Block.forward,
LoGoAttention.forward, SSD._chunkwise_forward, etc.) consume the most time.

We then compare with the compiled ATen kernel breakdown to verify consistency.

Usage:
    python scripts/profile_backward_function.py
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import time
import torch
import torch.profiler as profiler
from torch.profiler import record_function
from tinylab.config import Config
from tinylab.train.models import build_model


def make_model():
    """Build the uncompiled model (no torch.compile)."""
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
    # No compile — eager mode for Python-level profiling
    return model


def profile_backward_functions(model, batch_size, seq_len, steps=3):
    """Profile backward with record_function labels at each major Python function."""
    T = seq_len
    device = next(model.parameters()).device

    print(f"\n=== Function-Level Backward Profiling (uncompiled, {steps} steps) ===")
    print(f"Shape: batch={batch_size}, seq={seq_len:,}")

    # Collect per-label timing
    label_times = {}
    label_fwd_times = {}
    label_bwd_times = {}

    for step in range(steps):
        x = torch.randint(0, 256, (batch_size, T), device=device)
        t = torch.randint(0, 256, (batch_size, T), device=device)

        # Forward pass with labels
        with profiler.profile(record_shapes=True, profile_memory=True, activities=[profiler.ProfilerActivity.CPU]) as prof_fwd:
            h = model.body(x, None)
            logits = model.tied_logits(h[:, -1, :])
            loss_fwd = torch.nn.functional.cross_entropy(logits, t[:, -1])

        # Backward pass with labels
        with profiler.profile(record_shapes=True, profile_memory=True, activities=[profiler.ProfilerActivity.CPU]) as prof_bwd:
            loss_fwd.backward()

        # Aggregate forward labels
        for event in prof_fwd.key_averages():
            label = event.key
            label_fwd_times[label] = label_fwd_times.get(label, 0) + event.self_cpu_time_total

        # Aggregate backward labels
        for event in prof_bwd.key_averages():
            label = event.key
            label_bwd_times[label] = label_bwd_times.get(label, 0) + event.self_cpu_time_total

        del x, t, loss_fwd
        torch.cuda.empty_cache() if torch.cuda.is_available() else None

    # Average
    for k in label_fwd_times:
        label_fwd_times[k] /= steps
    for k in label_bwd_times:
        label_bwd_times[k] /= steps

    # Merge and sort
    all_labels = {}
    for k, v in label_fwd_times.items():
        all_labels[k] = ("fwd", v)
    for k, v in label_bwd_times.items():
        if k in all_labels:
            all_labels[k] = ("both", all_labels[k][1] + v)
        else:
            all_labels[k] = ("bwd", v)

    sorted_labels = sorted(all_labels.items(), key=lambda x: x[1][1], reverse=True)

    total_fwd = sum(label_fwd_times.values())
    total_bwd = sum(label_bwd_times.values())

    print(f"\n--- Forward Pass (avg {steps} steps, total={total_fwd:.1f}ms) ---")
    print(f"{'Label':55s} {'Time (ms)':>10s}  {'%':>6s}")
    print("-" * 72)
    for label, (phase, ms) in sorted_labels:
        if phase in ("fwd", "both"):
            fwd_ms = label_fwd_times.get(label, 0)
            pct = fwd_ms / total_fwd * 100 if total_fwd > 0 else 0
            print(f"  {label:55s} {fwd_ms:10.1f}  {pct:5.1f}%")

    print(f"\n--- Backward Pass (avg {steps} steps, total={total_bwd:.1f}ms) ---")
    print(f"{'Label':55s} {'Time (ms)':>10s}  {'%':>6s}")
    print("-" * 72)
    for label, (phase, ms) in sorted_labels:
        if phase in ("bwd", "both"):
            bwd_ms = label_bwd_times.get(label, 0)
            pct = bwd_ms / total_bwd * 100 if total_bwd > 0 else 0
            print(f"  {label:55s} {bwd_ms:10.1f}  {pct:5.1f}%")

    # Top 20 by combined time
    print(f"\n--- Top 20 Labels (Combined Fwd+Bwd) ---")
    print(f"{'Label':55s} {'Fwd (ms)':>9s}  {'Bwd (ms)':>9s}  {'Total':>8s}  {'%':>5s}")
    print("-" * 90)
    for label, (phase, total_ms) in sorted_labels[:20]:
        fwd_ms = label_fwd_times.get(label, 0)
        bwd_ms = label_bwd_times.get(label, 0)
        grand_total = total_fwd + total_bwd
        pct = total_ms / grand_total * 100 if grand_total > 0 else 0
        print(f"  {label:55s} {fwd_ms:9.1f}  {bwd_ms:9.1f}  {total_ms:8.1f}  {pct:4.1f}%")

    return label_fwd_times, label_bwd_times


def main():
    print("=" * 70)
    print("Backward Pass Function-Level Profiler (uncompiled)")
    print("=" * 70)

    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 70}")
        print(f"Shape: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model = make_model()
        profile_backward_functions(model, batch_size, seq_len, steps=1)
        del model

    print("\n" + "=" * 70)
    print("FUNCTION-LEVEL BACKWARD PROFILING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
