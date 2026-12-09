#!/usr/bin/env python3
"""Detailed per-operation bottleneck analysis for SSD re-inject architecture.

Breaks down forward + backward timing into:
  - layer0: full LoGoAttention (blocks.0, logo_mode="full")
  - layer0_sub: sub-operations inside blocks.0 forward
  - looped_blocks: blocks.1-4 (logo_mode="local", just _local_ssd)
  - re_inject: the re-inject mechanism (layer0_out as Q, x as K/V)
  - head: final classification head
  - loss: cross-entropy loss
  - backward: total backward pass time

Usage:
  python scripts/bench_bottleneck.py --seq-len 16384 --batch-size 2 --steps 10 --warmup 3
  python scripts/bench_bottleneck.py --seq-len 16384 --batch-size 2 --steps 10 --warmup 3 --compile

Outputs:
  - Per-operation timing (ms) for forward + backward
  - Percentage breakdown (each op as % of total)
  - Scales across sequence lengths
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


def make_batch(model, seq_len, batch_size, device, vocab_size=None):
    """Create a random input batch for profiling."""
    if vocab_size is None:
        vocab_size = model.c.vocab_size if hasattr(model, 'c') else model.config.model.vocab_size
    input_ids = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)
    labels = input_ids.clone()
    return input_ids, labels


def make_mask(seq_len, device):
    """Build causal attention mask [1, T, T]."""
    mask = torch.ones(1, seq_len, seq_len, dtype=torch.float32, device=device)
    mask = torch.tril(mask)
    return mask


def time_forward_with_breakdown(model, input_ids, labels, mask, device, num_steps, warmup_steps=5):
    """Time forward pass with per-operation breakdown.

    Returns dict of {operation_name: avg_ms}.
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001)

    # Monkey-patch sub-operations in blocks.0 (the "full" mode block)
    original_methods = {}
    timings = {}

    def wrap_module(module, name):
        original = module.forward if hasattr(module, 'forward') else None
        if original is None:
            return
        def timed_wrapper(*args, **kwargs):
            t0 = time.perf_counter()
            result = original(*args, **kwargs)
            t1 = time.perf_counter()
            ms = (t1 - t0) * 1000
            timings.setdefault(name, []).append(ms)
            return result
        if hasattr(module, 'forward'):
            module.forward = timed_wrapper
            original_methods[module] = original

    # Wrap key sub-operations in blocks.0
    block0 = model.blocks[0]
    if hasattr(block0, 'ssd_global'):
        wrap_module(block0.ssd_global, "ssd_global_fwd")
    if hasattr(block0, '_local_ssd'):
        wrap_module(block0._local_ssd, "ssd_local_fwd")
    if hasattr(block0, 'local_wq'):
        wrap_module(block0.local_wq, "local_q_proj")
    if hasattr(block0, 'local_wk'):
        wrap_module(block0.local_wk, "local_k_proj")
    if hasattr(block0, 'local_wv'):
        wrap_module(block0.local_wv, "local_v_proj")
    if hasattr(block0, 'local_wo'):
        wrap_module(block0.local_wo, "local_o_proj")
    if hasattr(block0, 'gate'):
        wrap_module(block0.gate, "gate_mlp")
    if hasattr(block0, 'global_to_local_k_proj'):
        wrap_module(block0.global_to_local_k_proj, "global_to_local_k")
    if hasattr(block0, 'global_to_local_v_proj'):
        wrap_module(block0.global_to_local_v_proj, "global_to_local_v")

    # Wrap all blocks
    for i, block in enumerate(model.blocks):
        wrap_module(block, f"block_{i}_total")

    # Wrap model-level operations
    wrap_module(model, "model_total")

    # Warmup
    for _ in range(warmup_steps):
        optimizer.zero_grad()
        logits = model(input_ids, mask)
        target = labels[:, -1].reshape(-1)
        loss = F.cross_entropy(logits, target, reduction="mean")
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()

    # Flush
    if device.type == "cuda":
        torch.cuda.synchronize()

    # Profiled runs
    for _ in range(num_steps):
        timings.clear()

        # Total forward
        t0 = time.perf_counter()
        optimizer.zero_grad()
        logits = model(input_ids, mask)
        target = labels[:, -1].reshape(-1)
        loss = F.cross_entropy(logits, target, reduction="mean")
        t1 = time.perf_counter()
        timings["total_forward"] = timings.get("total_forward", []) + [(t1 - t0) * 1000]

        # Total backward
        t0 = time.perf_counter()
        loss.backward()
        t1 = time.perf_counter()
        timings["total_backward"] = timings.get("total_backward", []) + [(t1 - t0) * 1000]

        # Optimizer step
        t0 = time.perf_counter()
        optimizer.step()
        t1 = time.perf_counter()
        timings["optimizer_step"] = timings.get("optimizer_step", []) + [(t1 - t0) * 1000]

        optimizer.zero_grad()

    # Flush
    if device.type == "cuda":
        torch.cuda.synchronize()

    # Restore
    for module, orig in original_methods.items():
        module.forward = orig

    # Average
    result = {}
    for name, times in timings.items():
        result[name] = sum(times) / len(times) if times else 0
    return result


def main():
    parser = argparse.ArgumentParser(description="Bottleneck analysis for SSD re-inject")
    parser.add_argument("--seq-len", type=int, default=16384)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--steps", type=int, default=10, help="Number of timed steps")
    parser.add_argument("--warmup", type=int, default=3, help="Number of warmup steps")
    parser.add_argument("--output-dir", type=str, default="bench/output/benchmark")
    parser.add_argument("--device", type=str, default="cpu")
    # Model params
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
    parser.add_argument("--compile", action="store_true")
    args = parser.parse_args()

    device = torch.device(args.device)

    print(f"Building model: d_model={args.d_model}, n_layers={args.n_layers}")
    print(f"Device: {device}, seq_len: {args.seq_len}, batch: {args.batch_size}")
    print(f"Steps: {args.steps}, Warmup: {args.warmup}, Compile: {args.compile}")
    print()

    cfg, model = build_model_from_args(args)
    model = model.to(device)
    n_params = sum(p.numel() for p in model.parameters())

    if args.compile:
        print("Enabling torch.compile (reduce-overhead)...")
        model.enable_compile(mode="reduce-overhead")

    vocab_size = model.c.vocab_size if hasattr(model, 'c') else model.config.model.vocab_size
    input_ids, labels = make_batch(model, args.seq_len, args.batch_size, device, vocab_size=vocab_size)
    mask = make_mask(args.seq_len, device)

    # Run profiling
    print(f"Profiling {args.steps} steps...")
    result = time_forward_with_breakdown(
        model, input_ids, labels, mask, device, args.steps, args.warmup
    )

    # Print results
    total_fwd = result.get("total_forward", 0)
    total_bwd = result.get("total_backward", 0)
    opt = result.get("optimizer_step", 0)
    total_step = total_fwd + total_bwd + opt

    n_tokens = args.batch_size * args.seq_len
    fwd_tok_s = n_tokens / (total_fwd / 1000) if total_fwd > 0 else 0
    bwd_tok_s = n_tokens / (total_bwd / 1000) if total_bwd > 0 else 0
    step_tok_s = n_tokens / (total_step / 1000) if total_step > 0 else 0

    print("\n" + "=" * 70)
    print(f"BOTTLENECK ANALYSIS — seq_len={args.seq_len}, batch={args.batch_size}")
    print("=" * 70)
    print(f"\nTotal tokens/sec: {step_tok_s:,.0f}")
    print(f"  Forward:  {total_fwd:8.1f} ms  ({fwd_tok_s:>10,.0f} tok/s)")
    print(f"  Backward: {total_bwd:8.1f} ms  ({bwd_tok_s:>10,.0f} tok/s)")
    print(f"  Optimizer: {opt:7.1f} ms")
    print(f"  Total step: {total_step:7.1f} ms")

    # Sort by time, show breakdown
    print(f"\n  --- Forward breakdown (ms / % of total) ---")
    for name in sorted(result.keys()):
        if "backward" in name or "optimizer" in name:
            continue
        if "total" in name:
            continue
        ms = result[name]
        pct = (ms / total_fwd * 100) if total_fwd > 0 else 0
        if pct > 0.5:  # Only show ops > 0.5% of forward
            print(f"    {name:30s} {ms:8.1f} ms  ({pct:5.1f}%)")

    print(f"\n  --- Block forward times ---")
    for i in range(args.n_layers):
        name = f"block_{i}_total"
        ms = result.get(name, 0)
        pct = (ms / total_fwd * 100) if total_fwd > 0 else 0
        bar = "#" * int(pct / 2)
        print(f"    {name:15s} {ms:8.1f} ms  ({pct:5.1f}%)  {bar}")

    print(f"\n  --- Sub-operations in blocks.0 (full mode) ---")
    block0_ops = [k for k in result.keys() if "ssd" in k or "local" in k or "gate" in k or "global_to_local" in k]
    for name in sorted(block0_ops):
        ms = result[name]
        pct = (ms / total_fwd * 100) if total_fwd > 0 else 0
        if pct > 0.5:
            bar = "#" * int(pct / 2)
            print(f"    {name:30s} {ms:8.1f} ms  ({pct:5.1f}%)  {bar}")

    # Save
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_compile" if args.compile else ""
    with open(out_dir / f"bottleneck_seq{args.seq_len}{suffix}.json", "w") as f:
        json.dump({
            "seq_len": args.seq_len,
            "batch_size": args.batch_size,
            "model_params": n_params,
            "device": str(device),
            "compile": args.compile,
            "total_forward_ms": total_fwd,
            "total_backward_ms": total_bwd,
            "optimizer_step_ms": opt,
            "total_step_ms": total_step,
            "throughput_tok_s": step_tok_s,
            "operations": result,
        }, f, indent=2)

    print(f"\n  Result saved to: {out_dir / f'bottleneck_seq{args.seq_len}{suffix}.json'}")
    return result


if __name__ == "__main__":
    main()
