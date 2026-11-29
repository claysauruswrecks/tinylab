"""Profile a single training step end-to-end.

Measures time spent in each phase:
  1. Batch prep (dataloader + .to(device) + padding)
  2. Forward pass (compiled_loss)
  3. Backward pass (loss.backward())
  4. Gradient clipping
  5. Optimizer step (Muon NS iteration is the expensive part)
  6. LR scheduler / logging

Usage:
    python scripts/profile_training_step.py
"""

import os
import time

import torch

# Set OMP before torch imports
os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")

from tinylab.config import Config, ModelConfig
from tinylab.train.models import build_model
from tinylab.train.optimizers import MuonWithAuxAdam


def make_model_and_optimizer():
    """Build model, compile, and create optimizer."""
    config = Config()

    # Override model config fields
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

    device = torch.device("cpu")
    model = build_model(config, "composition", n_rounds=3, n_experts=3, logo=True, logo_local_mode="ssd")
    model = model.to(device)
    for p in model.parameters():
        p.requires_grad = True

    # Compile
    model.enable_compile(mode="reduce-overhead")
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Model: {type(model).__name__}, params: {total_params:,}")

    # Warmup compile
    warmup_seq = 16384
    warmup_input = torch.randint(0, 256, (4, warmup_seq), device=device)
    warmup_target = torch.randint(0, 256, (4, warmup_seq), device=device)
    loss = model.compiled_loss(warmup_input, warmup_target, None)
    loss.backward()
    del loss, warmup_input, warmup_target
    print(f"Compile warmup done (seq={warmup_seq})")

    # Optimizer: Muon for 2D, AdamW for 1D
    muon_params = [p for p in model.parameters() if p.ndim >= 2]
    other_params = [p for p in model.parameters() if p.ndim < 2]
    optimizer = MuonWithAuxAdam([
        dict(
            params=muon_params,
            lr=0.01,
            weight_decay=0.1,
            momentum=0.95,
            ns_steps=5,
            ns_coefficients=(3.4445, -4.775, 2.0315),
            adjust_lr_fn="match_rms_adamw",
        ),
        dict(
            params=other_params,
            lr=0.001,
            weight_decay=0.1,
            betas=(0.9, 0.95),
        ),
    ])

    return model, optimizer, device


def create_batch(model, device, batch_size, seq_len):
    """Create a random batch."""
    input_ids = torch.randint(0, 256, (batch_size, seq_len), device=device)
    labels = torch.randint(0, 256, (batch_size, seq_len), device=device)
    # Pad to fit SWA constraints
    T = input_ids.shape[1]
    swa_window = getattr(model.c, "window", 128)
    while True:
        C = min(64, max(1, T // 2))
        if T % C != 0:
            pad = C - (T % C)
            input_ids = torch.cat([input_ids, torch.zeros((1, pad), dtype=input_ids.dtype, device=device)], dim=1)
            labels = torch.cat([labels, torch.zeros((1, pad), dtype=labels.dtype, device=device)], dim=1)
            T = input_ids.shape[1]
            continue
        if T % swa_window != 0:
            pad = swa_window - (T % swa_window)
            input_ids = torch.cat([input_ids, torch.zeros((1, pad), dtype=input_ids.dtype, device=device)], dim=1)
            labels = torch.cat([labels, torch.zeros((1, pad), dtype=labels.dtype, device=device)], dim=1)
            T = input_ids.shape[1]
            continue
        break
    return input_ids, labels


def profile_step(model, optimizer, device, batch_size, seq_len):
    """Profile a single training step, returning timing dict."""
    timings = {}

    # --- Batch prep ---
    t0 = time.time()
    input_ids, labels = create_batch(model, device, batch_size, seq_len)
    timings["batch_create"] = time.time() - t0

    # --- Forward ---
    t0 = time.time()
    optimizer.zero_grad()
    loss = model.compiled_loss(input_ids, labels, None)
    timings["forward"] = time.time() - t0

    # --- Backward ---
    t0 = time.time()
    loss.backward()
    timings["backward"] = time.time() - t0

    # --- Gradient clipping ---
    t0 = time.time()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    timings["grad_clip"] = time.time() - t0

    # --- Optimizer step ---
    t0 = time.time()
    optimizer.step()
    timings["optimizer_step"] = time.time() - t0

    # --- LR scheduler (negligible) ---
    timings["lr_sched"] = 0.0

    total = sum(timings.values())
    return timings, total


def profile_muon_ns_detail(model, optimizer, device, batch_size, seq_len, ns_steps=5):
    """Profile Muon's Newton-Schulz iteration in detail."""
    # Get a 2D param with grad
    grad = None
    for p in model.parameters():
        if p.ndim >= 2 and p.grad is not None:
            grad = p.grad.data
            break

    if grad is None:
        print("  No 2D grad found (run a step first)")
        return

    print(f"\n=== Muon Newton-Schulz Detail (param {grad.shape}, ns_steps={ns_steps}) ===")

    # Convert to bfloat16 (as Muon does)
    t0 = time.time()
    ortho_grad = grad.to(dtype=torch.bfloat16, copy=True)
    t_ns_dtype = time.time() - t0

    # Transpose check
    t0 = time.time()
    if ortho_grad.size(0) > ortho_grad.size(1):
        ortho_grad = ortho_grad.T
    t_ns_transpose = time.time() - t0

    # Normalize
    t0 = time.time()
    ortho_grad.div_(ortho_grad.norm().clamp(min=1e-7))
    t_ns_norm = time.time() - t0

    # Newton-Schulz iterations
    a, b, c = 3.4445, -4.775, 2.0315
    t_ns_iters = 0
    t_ns_gram = 0
    for i in range(ns_steps):
        t0 = time.time()
        gram_matrix = ortho_grad @ ortho_grad.T
        t_gram = time.time() - t0
        t_ns_gram += t_gram

        t0 = time.time()
        gram_update = torch.addmm(gram_matrix, gram_matrix, gram_matrix, beta=b, alpha=c)
        t_addmm1 = time.time() - t0

        t0 = time.time()
        ortho_grad = torch.addmm(ortho_grad, gram_update, ortho_grad, beta=a)
        t_addmm2 = time.time() - t0

        t_ns_iters += t_gram + t_addmm1 + t_addmm2

    total_ns = t_ns_dtype + t_ns_transpose + t_ns_norm + t_ns_iters
    print(f"  Total NS time: {total_ns*1000:.1f} ms")
    print(f"    dtype convert: {t_ns_dtype*1000:.1f} ms")
    print(f"    transpose:     {t_ns_transpose*1000:.1f} ms")
    print(f"    normalize:     {t_ns_norm*1000:.1f} ms")
    print(f"    {ns_steps} iters:     {t_ns_iters*1000:.1f} ms")
    print(f"      Gram matmul: {t_ns_gram*1000:.1f} ms ({t_ns_gram/ns_steps*1000:.1f} ms/iter)")
    print(f"      Addmm x2:    {(t_ns_iters - t_ns_gram)*1000:.1f} ms ({(t_ns_iters - t_ns_gram)/ns_steps*1000:.1f} ms/iter)")


def main():
    print("=" * 70)
    print("Training Step Profiler")
    print(f"  OMP_NUM_THREADS={os.environ.get('OMP_NUM_THREADS', 'unset')}")
    print(f"  torch.get_num_threads()={torch.get_num_threads()}")
    print("=" * 70)

    # Test with both pretrain and SFT shapes
    for batch_size, seq_len in [(4, 16384), (1, 131072)]:
        print(f"\n{'=' * 70}")
        print(f"Shape: batch={batch_size}, seq_len={seq_len:,}")
        print(f"{'=' * 70}")

        model, optimizer, device = make_model_and_optimizer()

        # Profile 5 steps (skip step 1 which has compile overhead)
        timings_list = []
        for step in range(5):
            tms, total = profile_step(model, optimizer, device, batch_size, seq_len)
            timings_list.append(tms)
            tok_s = batch_size * seq_len / total
            print(f"  Step {step}: {total*1000:.0f} ms | {tok_s:.0f} tok/s")
            for k, v in tms.items():
                pct = v / total * 100
                print(f"    {k:20s}: {v*1000:6.1f} ms ({pct:5.1f}%)")

        # Average (skip step 0 for compile warmup)
        post_warmup = timings_list[1:]
        avg = {}
        for k in post_warmup[0].keys():
            avg[k] = sum(t[k] for t in post_warmup) / len(post_warmup)
        total_avg = sum(avg.values())
        tok_s_avg = batch_size * seq_len / total_avg

        print(f"\n  AVERAGED (steps 1-4, no compile warmup):")
        print(f"  Total: {total_avg*1000:.0f} ms | {tok_s_avg:.0f} tok/s")
        for k, v in sorted(avg.items(), key=lambda x: -x[1]):
            pct = v / total_avg * 100
            print(f"    {k:20s}: {v*1000:6.1f} ms ({pct:5.1f}%)")

        # Detail on Muon NS for pretrain shape
        if batch_size == 4 and seq_len == 16384:
            profile_muon_ns_detail(model, optimizer, device, batch_size, seq_len)

        del model, optimizer

    print("\n" + "=" * 70)
    print("PROFILING COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
