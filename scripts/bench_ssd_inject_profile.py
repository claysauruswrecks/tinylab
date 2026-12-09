#!/usr/bin/env python3
"""Profile the SSD chunkwise re-inject architecture at a given seq_len.

Breaks down forward/backward timing per component:
  - layer0 (anchor block)
  - looped_blocks (SSD mixer + FFN)
  - re-inject (SSD chunkwise cross-attention)
  - output head

Usage:
  python scripts/bench_ssd_inject_profile.py --seq-len 16384 --batch-size 2 --steps 20 --profile-steps 5

Outputs:
  - Chrome tracing JSON (profile_trace_*.json)
  - Per-component timing summary (stdout + profile_summary_*.txt)
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch
import torch.nn.functional as F

from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model


def build_model_from_args(args) -> tuple:
    """Build config and model matching the experiment config."""
    # Build minimal config matching the experiment
    model_cfg = ModelConfig(
        d_model=args.d_model,
        n_layers=args.n_layers,
        n_rounds=args.n_rounds,
        d_head=args.d_head,
        kv_heads=args.kv_heads,
        q_heads=args.q_heads,
        d_ff=args.dff,
        window=args.window,
        rms_eps=args.rms_eps,
        rope_base=args.rope_base,
        vocab_size=args.vocab_size,
        logo=args.logo,
        logo_local_mode=args.logo_local_mode,
        logo_local_window=args.logo_local_window,
        logo_local_chunk_size=args.logo_local_chunk_size,
        logo_global_window=args.logo_global_window,
        logo_global_chunk_size=args.logo_global_chunk_size,
        mamba3_mimo_rank=args.mamba3_mimo_rank,
        mamba3_trapezoidal=args.mamba3_trapezoidal,
        mamba3_bc_norm=args.mamba3_bc_norm,
    )
    cfg = Config(
        model=model_cfg,
        data=DataConfig(
            batch_size=args.batch_size,
            sequence_length=args.seq_len,
            tokenizer=args.tokenizer,
        ),
        train=TrainConfig(seed=42),
    )

    model = build_model(
        cfg,
        "composition",
        n_rounds=args.n_rounds,
        re_inject=True,
        logo=args.logo,
        logo_pool_ratio=4,
        logo_local_mode=args.logo_local_mode,
        logo_local_window=args.logo_local_window,
        logo_local_chunk_size=args.logo_local_chunk_size,
        logo_global_window=args.logo_global_window,
        logo_global_chunk_size=args.logo_global_chunk_size,
    )
    return cfg, model


def get_random_batch(model, seq_len, batch_size, device, vocab_size=None):
    """Create a random input batch for profiling."""
    if vocab_size is None:
        vocab_size = model.c.vocab_size if hasattr(model, 'c') else model.config.model.vocab_size
    input_ids = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)
    labels = input_ids.clone()
    return input_ids, labels


def profile_forward_backward(model, input_ids, labels, device, profile_steps, mask=None):
    """Run forward+backward for `profile_steps` iterations with torch.profiler."""
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001)

    # Warmup
    for _ in range(3):
        optimizer.zero_grad()
        logits = model(input_ids, mask)  # [B, vocab] — last position only
        target = labels[:, -1].reshape(-1)  # [B]
        loss = F.cross_entropy(logits, target, reduction="mean")
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()

    # Profiled runs
    print(f"\nProfiling {profile_steps} steps...")
    activities = [torch.profiler.ProfilerActivity.CPU]
    if torch.cuda.is_available():
        activities.append(torch.profiler.ProfilerActivity.CUDA)
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        print("Note: MPS does not support torch.profiler activities. Using CPU-only profiling.")

    with torch.profiler.profile(
        activities=activities,
        schedule=torch.profiler.schedule(wait=1, warmup=2, active=profile_steps, repeat=1),
        on_trace_ready=None,  # disable auto-save; we save manually
        record_shapes=False,
        profile_memory=False,
        with_stack=True,
    ) as prof:
        for step in range(1 + 2 + profile_steps):
            optimizer.zero_grad()
            logits = model(input_ids, mask)  # [B, vocab]
            target = labels[:, -1].reshape(-1)  # [B]
            loss = F.cross_entropy(logits, target, reduction="mean")
            loss.backward()
            optimizer.step()
            optimizer.zero_grad()
            prof.step()

    return prof


def analyze_profile(prof, seq_len, batch_size):
    """Parse profiler output into per-component timing summary."""
    print("\n" + "=" * 70)
    print("PROFILING RESULTS")
    print("=" * 70)
    print(f"Seq len: {seq_len}, Batch size: {batch_size}")

    key_avg = prof.key_averages()
    total = key_avg.total_average()  # type: ignore
    total_ms = total.cpu_time / 1e6
    tokens_per_sec = batch_size * seq_len / (total_ms / 1e6) if total_ms > 0 else 0
    print(f"Total tokens/sec: {tokens_per_sec:.1f}")
    print()

    # Print top-level breakdown
    print("--- TOP-LEVEL TIMING (all operations) ---")
    print(f"Total CPU time: {total_ms:.1f} ms")
    print()

    # Group by operation category
    categories = {}
    for item in key_avg:
        # Extract category from the stack trace
        name = item.key
        # Categorize
        if "attention" in name.lower() or "attn" in name.lower():
            cat = "attention"
        elif "ssd" in name.lower() or "mamba" in name.lower() or "ssm" in name.lower():
            cat = "ssd/ssm"
        elif "linear" in name.lower() or "matmul" in name.lower() or "bmm" in name.lower():
            cat = "linear/matmul"
        elif "norm" in name.lower():
            cat = "normalization"
        elif "softmax" in name.lower():
            cat = "softmax"
        elif "cross_entropy" in name.lower() or "nll_loss" in name.lower():
            cat = "loss"
        elif "relu" in name.lower():
            cat = "activation"
        elif "embedding" in name.lower():
            cat = "embedding"
        elif "rope" in name.lower() or "rotary" in name.lower():
            cat = "positional_encoding"
        else:
            cat = "other"
        categories.setdefault(cat, []).append(item)

    print("--- TIMING BY CATEGORY ---")
    for cat in sorted(categories.keys(), key=lambda c: sum(i.cpu_time for i in categories[c]), reverse=True):
        items = categories[cat]
        total_ms = sum(i.cpu_time for i in items) / 1e6
        pct = total_ms / total.cpu_time * 100
        print(f"  {cat:30s} {total_ms:10.2f} ms  ({pct:5.1f}%)")

    print()
    print("--- TOP 20 OPERATIONS BY CPU TIME ---")
    for i, item in enumerate(key_avg[:20], 1):
        print(f"  {i:3d}. {item.key:50s} {item.cpu_time / 1e6:8.2f} ms  ({item.cpu_time / total.cpu_time * 100:5.1f}%)")

    return prof


def main():
    parser = argparse.ArgumentParser(description="Profile SSD re-inject architecture")
    parser.add_argument("--config", type=str, default="experiments/composition-d256-l3-r3-w128-optimized-smoketest-light.yaml")
    parser.add_argument("--seq-len", type=int, default=16384)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--steps", type=int, default=20, help="Total training steps (includes warmup)")
    parser.add_argument("--profile-steps", type=int, default=5, help="Number of profiled steps (after warmup)")
    parser.add_argument("--output-dir", type=str, default="bench/output/profile")
    parser.add_argument("--device", type=str, default="cpu")
    # Model architecture params
    parser.add_argument("--d-model", type=int, default=256)
    parser.add_argument("--n-layers", type=int, default=5)
    parser.add_argument("--n-rounds", type=int, default=2)
    parser.add_argument("--d-head", type=int, default=64)
    parser.add_argument("--kv-heads", type=int, default=1)
    parser.add_argument("--q-heads", type=int, default=2)
    parser.add_argument("--dff", type=int, default=128)
    parser.add_argument("--window", type=int, default=128)
    parser.add_argument("--rms-eps", type=float, default=1e-6)
    parser.add_argument("--rope-base", type=float, default=262144)
    parser.add_argument("--vocab-size", type=int, default=256)
    parser.add_argument("--logo", action="store_true", default=True)
    parser.add_argument("--logo-local-mode", type=str, default="ssd")
    parser.add_argument("--logo-local-window", type=int, default=None)
    parser.add_argument("--logo-local-chunk-size", type=int, default=128)
    parser.add_argument("--logo-global-window", type=int, default=None)
    parser.add_argument("--logo-global-chunk-size", type=int, default=128)
    parser.add_argument("--mamba3-mimo-rank", type=int, default=2)
    parser.add_argument("--mamba3-trapezoidal", action="store_true", default=True)
    parser.add_argument("--mamba3-bc-norm", action="store_true", default=True)
    parser.add_argument("--tokenizer", type=str, default="unicode")
    args = parser.parse_args()

    device = torch.device(args.device if torch.cuda.is_available() or args.device == "cpu" else "cpu")
    if args.device == "mps" and hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        device = torch.device("mps")

    print(f"Building model: d_model={args.d_model}, n_layers={args.n_layers}, n_rounds={args.n_rounds}")
    print(f"Seq len: {args.seq_len}, Batch size: {args.batch_size}, Device: {device}")
    print()

    cfg, model = build_model_from_args(args)
    model = model.to(device)

    n_params = sum(p.numel() for p in model.parameters())
    print(f"Model params: {n_params:,}")
    print()

    # Create output dir
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Get a batch
    vocab_size = model.c.vocab_size if hasattr(model, 'c') else model.config.model.vocab_size
    input_ids, labels = get_random_batch(model, args.seq_len, args.batch_size, device, vocab_size=vocab_size)

    # Build causal attention mask [1, T, T]
    mask = torch.ones(1, args.seq_len, args.seq_len, dtype=torch.float32, device=device)
    mask = torch.tril(mask)

    # Profile
    prof = profile_forward_backward(model, input_ids, labels, device, args.profile_steps, mask)

    # Analyze
    analyze_profile(prof, args.seq_len, args.batch_size)

    # Save trace
    trace_path = out_dir / f"profile_trace_seq{args.seq_len}_bs{args.batch_size}.json"
    summary_table = str(prof.key_averages().table(sort_by="cpu_time_total", row_limit=1000)) if prof.key_averages() else "No events"
    with open(trace_path, "w") as f:
        json.dump({"summary": summary_table}, f)
    print(f"\nTrace saved to: {trace_path}")

    # Save summary
    summary_path = out_dir / f"profile_summary_seq{args.seq_len}_bs{args.batch_size}.txt"
    with open(summary_path, "w") as f:
        f.write(f"SSD Re-Inject Profile: seq={args.seq_len}, batch={args.batch_size}, device={device}\n")
        f.write(f"Params: {n_params:,}\n\n")
        f.write(summary_table)
    print(f"Summary saved to: {summary_path}")


if __name__ == "__main__":
    main()
