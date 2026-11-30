"""Profile the backward pass of the compiled model in detail.

Breaks down the backward into:
  - Per-component timing via torch.autograd.profiler
  - Per-block gradient norms (indicates where most gradient signal goes)
  - Per-parameter gradient norms (identifies which params dominate backward)

Usage:
    python scripts/profile_backward_detailed.py

Requires: torch.autograd.profiler (built-in)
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
    torch.cuda.synchronize() if torch.cuda.is_available() else None
    return model


def profile_backward_grads(model, batch_size, seq_len):
    """Profile backward pass: per-parameter gradient norms."""
    T = seq_len
    device = next(model.parameters()).device

    print(f"\n=== Gradient Norms by Parameter (batch={batch_size}, seq={seq_len:,}) ===")

    x = torch.randint(0, 256, (batch_size, T), device=device)
    t = torch.randint(0, 256, (batch_size, T), device=device)

    loss = model.compiled_loss(x, t, None)
    loss.backward()

    grads = {}
    for name, param in model.named_parameters():
        if param.grad is not None:
            gnorm = param.grad.data.norm(2).item()
            grads[name] = gnorm

    # Sort by gradient norm descending
    sorted_grads = sorted(grads.items(), key=lambda x: x[1], reverse=True)
    total_gnorm = sum(v**2 for _, v in sorted_grads) ** 0.5

    print(f"\n{'Parameter':40s} {'Grad Norm':>12s}  {'% of Total':>10s}")
    print("-" * 62)
    for name, gnorm in sorted_grads:
        pct = gnorm / total_gnorm * 100 if total_gnorm > 0 else 0
        print(f"  {name:40s} {gnorm:12.4f}  {pct:9.1f}%")

    # Group by component
    print(f"\n=== Gradient Norms by Component ===")
    groups = {}
    for name, gnorm in sorted_grads:
        if "." in name:
            top = name.split(".")[0]
        else:
            top = name
        if top not in groups:
            groups[top] = 0
        groups[top] += gnorm ** 2

    total_group = sum(groups.values()) ** 0.5
    sorted_groups = sorted(groups.items(), key=lambda x: x[1], reverse=True)
    for name, gnorm_sq in sorted_groups:
        gnorm = gnorm_sq ** 0.5
        pct = gnorm / total_group * 100 if total_group > 0 else 0
        print(f"  {name:25s} {gnorm:12.4f}  {pct:9.1f}%")

    del x, t, loss
    return sorted_grads, sorted_groups


def profile_backward_profilier(model, batch_size, seq_len, steps=3):
    """Profile backward using torch.autograd.profiler.profile."""
    T = seq_len
    device = next(model.parameters()).device

    print(f"\n=== Profiler: Backward Pass (batch={batch_size}, seq={seq_len:,}, {steps} steps) ===")

    results = []
    for step in range(steps):
        x = torch.randint(0, 256, (batch_size, T), device=device)
        t = torch.randint(0, 256, (batch_size, T), device=device)

        loss = model.compiled_loss(x, t, None)

        with profiler.profile(record_shapes=True, profile_memory=True, use_cpu=True) as prof:
            loss.backward()

        # Aggregate by function name
        total_time = 0
        by_func = {}
        for event in prof.key_averages():
            name = event.key
            by_func[name] = by_func.get(name, 0) + event.self_cpu_time_total
            total_time += event.self_cpu_time_total

        # Sort by time
        sorted_events = sorted(by_func.items(), key=lambda x: x[1], reverse=True)

        print(f"\n  Step {step}:")
        print(f"  {'Function':45s} {'Time (ms)':>10s}  {'%':>6s}")
        print(f"  {'-' * 62}")
        for name, ms in sorted_events[:20]:  # Top 20
            pct = ms / total_time * 100 if total_time > 0 else 0
            print(f"  {name:45s} {ms:10.1f}  {pct:5.1f}%")
        if len(sorted_events) > 20:
            remaining = total_time - sum(ms for _, ms in sorted_events)
            pct_remaining = 100 - sum(ms / total_time * 100 for _, ms in sorted_events)
            print(f"  {'... (remaining)':45s} {remaining:10.1f}  {pct_remaining:5.1f}%")

        results.append((total_time, sorted_events))
        del x, t, loss

    # Average across steps
    print(f"\n  === Average ({steps} steps) ===")
    avg_by_func = {}
    for _, events in results:
        for name, ms in events:
            avg_by_func[name] = avg_by_func.get(name, 0) + ms
    avg_total = sum(avg_by_func.values()) / steps

    sorted_avg = sorted(avg_by_func.items(), key=lambda x: x[1], reverse=True)
    print(f"  {'Function':45s} {'Time (ms)':>10s}  {'%':>6s}")
    print(f"  {'-' * 62}")
    for name, ms in sorted_avg[:20]:
        pct = ms / avg_total * 100 if avg_total > 0 else 0
        print(f"  {name:45s} {ms:10.1f}  {pct:5.1f}%")

    return avg_by_func, avg_total


def main():
    print("=" * 70)
    print("Detailed Backward Pass Profiler")
    print("=" * 70)

    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 70}")
        print(f"Shape: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model = make_model()

        profile_backward_grads(model, batch_size, seq_len)
        profile_backward_profilier(model, batch_size, seq_len, steps=1)

        del model
        torch.cuda.empty_cache() if torch.cuda.is_available() else None

    print("\n" + "=" * 70)
    print("DETAILED BACKWARD PROFILING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
