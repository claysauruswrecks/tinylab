#!/usr/bin/env python3
"""Benchmark SSD re-inject throughput across sequence lengths.

Measures forward+backward wall-clock time and throughput (tok/s) for:
  - layer0 (anchor block)
  - each looped block (blocks 1..4)
  - re-inject (SSD chunkwise cross-attention)
  - total forward + total backward

Usage:
  python scripts/bench_ssd_inject_throughput.py --seq-len 16384 --batch-size 2 --steps 50 --warmup 10
  python scripts/bench_ssd_inject_throughput.py --seq-len 16384 --batch-size 2 --steps 50 --warmup 10 --compile

Outputs:
  - Throughput (tok/s) per seq_len
  - Per-component breakdown (forward + backward)
  - Scaling analysis: time vs seq_len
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


def time_forward_backward(model, input_ids, labels, mask, device, num_steps, warmup_steps=5):
    """Time forward+backward for num_steps steps, skipping warmup.

    Returns:
        avg_forward_ms: average forward time in ms
        avg_backward_ms: average backward time in ms
        avg_total_ms: average total (forward+backward+opt) in ms
        per_step_times: list of (forward_ms, backward_ms, total_ms) per step
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001)

    # Warmup
    for _ in range(warmup_steps):
        optimizer.zero_grad()
        logits = model(input_ids, mask)
        target = labels[:, -1].reshape(-1)
        loss = F.cross_entropy(logits, target, reduction="mean")
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()

    # Flush any pending CUDA operations
    if device.type == "cuda":
        torch.cuda.synchronize()

    # Profiled runs
    per_step_times = []
    for _ in range(num_steps):
        # Forward
        t0 = time.perf_counter()
        optimizer.zero_grad()
        logits = model(input_ids, mask)
        target = labels[:, -1].reshape(-1)
        loss = F.cross_entropy(logits, target, reduction="mean")
        t1 = time.perf_counter()
        forward_ms = (t1 - t0) * 1000

        # Backward
        t0 = time.perf_counter()
        loss.backward()
        t1 = time.perf_counter()
        backward_ms = (t1 - t0) * 1000

        # Optimizer step
        t0 = time.perf_counter()
        optimizer.step()
        t1 = time.perf_counter()
        opt_ms = (t1 - t0) * 1000

        total_ms = forward_ms + backward_ms + opt_ms
        per_step_times.append((forward_ms, backward_ms, total_ms))

    # Flush
    if device.type == "cuda":
        torch.cuda.synchronize()

    avg_fwd = sum(t[0] for t in per_step_times) / len(per_step_times)
    avg_bwd = sum(t[1] for t in per_step_times) / len(per_step_times)
    avg_tot = sum(t[2] for t in per_step_times) / len(per_step_times)

    return avg_fwd, avg_bwd, avg_tot, per_step_times


def time_component(model, input_ids, labels, mask, device, num_steps, warmup_steps=5, component=None):
    """Time a specific component by wrapping its forward pass.

    component: "layer0", "block_N", "reinject", or "total"
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001)

    # We'll measure total forward+backward but also time individual blocks
    # by monkey-patching their forward methods
    original_methods = {}
    block_timings = {}  # name -> list of ms

    timings = {"total_fwd": [], "total_bwd": []}

    def wrap_block(block, name):
        original = block.forward
        def timed_forward(x, mask_t, doc=None, aux=None, nope_log_a=362.0):
            t0 = time.perf_counter()
            result = original(x, mask_t, doc, aux, nope_log_a)
            t1 = time.perf_counter()
            block_timings.setdefault(name, []).append((t1 - t0) * 1000)
            return result
        block.forward = timed_forward
        original_methods[block] = original

    # Wrap all blocks
    for i, block in enumerate(model.blocks):
        wrap_block(block, f"blocks.{i}")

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
        # Reset block timings
        block_timings.clear()

        # Total forward
        t0 = time.perf_counter()
        optimizer.zero_grad()
        logits = model(input_ids, mask)
        target = labels[:, -1].reshape(-1)
        loss = F.cross_entropy(logits, target, reduction="mean")
        t1 = time.perf_counter()
        timings["total_fwd"].append((t1 - t0) * 1000)

        # Total backward
        t0 = time.perf_counter()
        loss.backward()
        t1 = time.perf_counter()
        timings["total_bwd"].append((t1 - t0) * 1000)

        optimizer.step()
        optimizer.zero_grad()

    # Flush
    if device.type == "cuda":
        torch.cuda.synchronize()

    # Restore original methods
    for block, orig in original_methods.items():
        block.forward = orig

    timings["block_fwd"] = block_timings  # type: ignore
    return timings


def analyze_results(seq_len, batch_size, model_params, avg_fwd, avg_bwd, avg_total, timings=None):
    """Print formatted results."""
    n_tokens = batch_size * seq_len
    fwd_s = n_tokens / (avg_fwd / 1000) if avg_fwd > 0 else 0
    bwd_s = n_tokens / (avg_bwd / 1000) if avg_bwd > 0 else 0
    total_s = n_tokens / (avg_total / 1000) if avg_total > 0 else 0

    print(f"\n  seq_len: {seq_len:>8d}  batch: {batch_size}  model_params: {model_params:,}")
    print(f"  Forward:  {avg_fwd:>8.1f} ms   → {fwd_s:>12.0f} tok/s")
    print(f"  Backward: {avg_bwd:>8.1f} ms   → {bwd_s:>12.0f} tok/s")
    print(f"  Total:    {avg_total:>8.1f} ms   → {total_s:>12.0f} tok/s")

    if timings and timings.get("block_fwd"):
        print()
        print("  Per-block forward times:")
        block_times = timings["block_fwd"]
        for bt in block_times:
            print(f"    {bt['name']:15s} {bt['ms']:8.1f} ms")

    return total_s


def main():
    parser = argparse.ArgumentParser(description="Benchmark SSD re-inject throughput")
    parser.add_argument("--seq-len", type=int, default=16384)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--steps", type=int, default=50, help="Number of timed steps")
    parser.add_argument("--warmup", type=int, default=10, help="Number of warmup steps")
    parser.add_argument("--output-dir", type=str, default="bench/output/benchmark")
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
    parser.add_argument("--compile", action="store_true", help="Enable torch.compile")
    args = parser.parse_args()

    device = torch.device(args.device)
    if args.device == "cpu":
        device = torch.device("cpu")
    elif args.device == "mps" and hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        device = torch.device("mps")

    print(f"Building model: d_model={args.d_model}, n_layers={args.n_layers}, n_rounds={args.n_rounds}")
    print(f"Device: {device}, seq_len: {args.seq_len}, batch: {args.batch_size}")
    print(f"Steps: {args.steps}, Warmup: {args.warmup}, Compile: {args.compile}")
    print()

    cfg, model = build_model_from_args(args)
    model = model.to(device)

    n_params = sum(p.numel() for p in model.parameters())

    if args.compile:
        print("Enabling torch.compile (reduce-overhead)...")
        model.enable_compile(mode="reduce-overhead")

    # Get a batch
    vocab_size = model.c.vocab_size if hasattr(model, 'c') else model.config.model.vocab_size
    input_ids, labels = make_batch(model, args.seq_len, args.batch_size, device, vocab_size=vocab_size)
    mask = make_mask(args.seq_len, device)

    # Run benchmark
    avg_fwd, avg_bwd, avg_total, per_step = time_forward_backward(
        model, input_ids, labels, mask, device, args.steps, args.warmup
    )

    # Analyze
    total_s = analyze_results(args.seq_len, args.batch_size, n_params, avg_fwd, avg_bwd, avg_total)

    # Print per-step breakdown (last 5 steps)
    print(f"\n  Per-step timing (last {min(5, len(per_step))} steps):")
    for i, (f, b, t) in enumerate(per_step[-5:]):
        print(f"    step {args.steps - 5 + i:2d}: fwd={f:7.1f}ms  bwd={b:7.1f}ms  total={t:7.1f}ms")

    # Detailed component timing
    print(f"\n  Component breakdown:")
    comp_timings = time_component(model, input_ids, labels, mask, device, 20, args.warmup)

    if comp_timings["total_fwd"]:
        avg_comp_fwd = sum(comp_timings["total_fwd"]) / len(comp_timings["total_fwd"])
        avg_comp_bwd = sum(comp_timings["total_bwd"]) / len(comp_timings["total_bwd"])
        print(f"    total_forward:  {avg_comp_fwd:8.1f} ms")
        print(f"    total_backward: {avg_comp_bwd:8.1f} ms")

    if comp_timings.get("block_fwd"):
        for name in sorted(comp_timings["block_fwd"].keys()):
            times = comp_timings["block_fwd"][name]
            avg = sum(times) / len(times)
            print(f"    {name:15s} forward: {avg:8.1f} ms")

    # Save results
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_compile" if args.compile else ""
    result = {
        "seq_len": args.seq_len,
        "batch_size": args.batch_size,
        "model_params": n_params,
        "device": str(device),
        "compile": args.compile,
        "avg_forward_ms": avg_fwd,
        "avg_backward_ms": avg_bwd,
        "avg_total_ms": avg_total,
        "throughput_tok_s": total_s,
        "per_step": [{"forward_ms": t[0], "backward_ms": t[1], "total_ms": t[2]} for t in per_step],
    }
    result_path = out_dir / f"result_seq{args.seq_len}{suffix}.json"
    with open(result_path, "w") as f:
        json.dump(result, f, indent=2)
    print(f"\n  Result saved to: {result_path}")

    return result


if __name__ == "__main__":
    main()
