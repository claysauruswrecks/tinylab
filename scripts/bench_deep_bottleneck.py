#!/usr/bin/env python3
"""Deep bottleneck analysis — forwards AND backwards.

Times every internal op in SSD forward+backward, plus LoGoAttention
sub-ops (SWA, gate, context norm, blending, KV augmentation).
"""

from __future__ import annotations

import argparse
import json
import time
from contextlib import contextmanager
from pathlib import Path
from functools import wraps

import torch
import torch.nn.functional as F

from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model


# ── Timing registry ──────────────────────────────────────────────────

timings: dict[str, list[float]] = {}


@contextmanager
def timer(name: str):
    t0 = time.perf_counter()
    yield
    ms = (time.perf_counter() - t0) * 1000
    timings.setdefault(name, []).append(ms)


# ── Monkey-patch SSD ─────────────────────────────────────────────────

def patch_ssd(ssd, name_prefix: str):
    """Wrap SSD._chunkwise_forward to time internal ops (forward + backward)."""
    orig_chunkwise = ssd._chunkwise_forward

    def timed_chunkwise_forward(x):
        B, T, _ = x.shape
        C = ssd.chunk_size
        nc = (T + C - 1) // C
        pad = nc * C - T
        dev = x.device
        n_heads = ssd.n_heads
        d_head = ssd.d_head
        n_state = ssd.n_state
        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head

        with timer(f"{name_prefix}_in_proj"):
            proj = ssd.in_proj(x)

        with timer(f"{name_prefix}_reshape"):
            if pad > 0:
                x = F.pad(x, (0, 0, 0, pad))
                T = nc * C
            sh = (B, nc, C, n_heads, d_head)
            q = proj[..., :q_dim].view(sh).permute(0, 1, 3, 2, 4)
            k = proj[..., q_dim:q_dim + kv_dim].view(sh).permute(0, 1, 3, 2, 4)
            v = proj[..., q_dim + kv_dim:q_dim + kv_dim + kv_dim].view(sh).permute(0, 1, 3, 2, 4)

        with timer(f"{name_prefix}_rope"):
            from tinylab.model.rope import rope
            q = rope(q, torch.arange(C, device=dev), 10000.0)
            k = rope(k, torch.arange(C, device=dev), 10000.0)

        with timer(f"{name_prefix}_attn_logits"):
            attn_logits = torch.matmul(q, k.transpose(-1, -2)) / (d_head ** 0.5)
            causal_mask = torch.tril(torch.ones(C, C, device=dev, dtype=torch.bool))
            attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))
            attn_logits = attn_logits.clone()

        with timer(f"{name_prefix}_softmax"):
            attn_w = torch.softmax(attn_logits, dim=-1)

        with timer(f"{name_prefix}_intra_matmul"):
            intra_out = torch.matmul(attn_w, v)

        with timer(f"{name_prefix}_out_proj"):
            out = intra_out.permute(0, 1, 3, 2, 4).reshape(B, nc * C, n_heads * d_head)
            out = ssd.out_proj(out[:, :T])

        return out

    ssd._chunkwise_forward = timed_chunkwise_forward


def patch_all_ssd(model):
    """Patch every SSD instance in the model."""
    for block in model.blocks:
        mixer = getattr(block, 'mixer', None)
        if mixer is None:
            continue
        ssd_g = getattr(mixer, 'ssd_global', None)
        if ssd_g is not None:
            patch_ssd(ssd_g, "ssd_g")
        ssd_l = getattr(mixer, '_local_ssd', None)
        if ssd_l is not None:
            patch_ssd(ssd_l, "ssd_l")


# ── Patch LoGoAttention forward sub-ops ──────────────────────────────

def patch_logo_attention(model):
    """Time LoGoAttention sub-ops for blocks.0 (full mode)."""
    for i, block in enumerate(model.blocks):
        mixer = getattr(block, 'mixer', None)
        if mixer is None:
            continue

        orig_fwd = mixer.forward

        def make_timed_fwd(idx, orig):
            def timed_forward(x, mask, doc=None):
                with timer(f"block_{idx}_fwd"):
                    result = orig(x, mask, doc)
                return result
            return timed_forward
        mixer.forward = make_timed_fwd(i, orig_fwd)


# ── Patch Block forward sub-ops ──────────────────────────────────────

def patch_blocks(model):
    """Time Block._forward_impl sub-ops (norm, mixer, mlp, residual)."""
    for i, block in enumerate(model.blocks):
        orig_impl = block._forward_impl

        def make_timed_impl(idx, orig):
            def timed_impl(x, mask, doc=None, aux=None, nope_log_a=362.0):
                # Pre-norm
                with timer(f"block_{idx}_n1"):
                    h = block.n1(x)

                # Mixer
                with timer(f"block_{idx}_mixer"):
                    if block._logo:
                        mixer_out = block.mixer(h, mask, doc)
                    elif block.kind == "swa":
                        mixer_out = block.mixer(h, mask, doc)
                    elif block.kind == "nope":
                        mixer_out = block.mixer(h, None, doc)
                    else:
                        mixer_out = block.mixer(h, None, doc)[0]

                # Residual
                with timer(f"block_{idx}_residual"):
                    x2 = x + mixer_out

                # Pre-MLP norm
                with timer(f"block_{idx}_n2"):
                    h2 = block.n2(x2)

                # MLP
                with timer(f"block_{idx}_mlp"):
                    if block.moe is None:
                        if block.mlp is not None:
                            mlp_out = block.mlp(h2)
                        else:
                            mlp_out = block.g(h2)
                        if block.venom_sparsity is not None:
                            mlp_out = block.venom_sparsity(mlp_out)
                        if block.stochastic_act is not None:
                            mlp_out = block.stochastic_act(mlp_out)
                        out = x2 + mlp_out
                    else:
                        y, a = block.moe(h, x2)
                        if aux is not None:
                            aux.append(a)
                        out = y if False else x2 + y  # MOE_NOSKIP=False
                return out
            return timed_impl
        block._forward_impl = make_timed_impl(i, orig_impl)


# ── Build helpers ────────────────────────────────────────────────────

def build_model_from_args(args) -> tuple:
    model_cfg = ModelConfig(
        d_model=args.d_model, n_layers=args.n_layers, n_rounds=args.n_rounds,
        d_head=args.d_head, kv_heads=args.kv_heads, q_heads=args.q_heads,
        d_ff=args.dff, window=args.window, rms_eps=args.rms_eps,
        rope_base=args.rope_base, vocab_size=args.vocab_size,
        logo=args.logo, logo_local_mode=args.logo_local_mode,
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
        data=DataConfig(batch_size=args.batch_size, sequence_length=args.seq_len,
                        tokenizer=args.tokenizer),
        train=TrainConfig(seed=42),
    )
    model = build_model(
        cfg, "composition", n_rounds=args.n_rounds, re_inject=True,
        logo=args.logo, logo_pool_ratio=4,
        logo_local_mode=args.logo_local_mode,
        logo_local_window=args.logo_local_window,
        logo_local_chunk_size=args.logo_local_chunk_size,
        logo_global_window=args.logo_global_window,
        logo_global_chunk_size=args.logo_global_chunk_size,
    )
    return cfg, model


def make_batch(model, seq_len, batch_size, device, vocab_size=None):
    if vocab_size is None:
        vocab_size = model.c.vocab_size if hasattr(model, 'c') else model.config.model.vocab_size
    input_ids = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)
    return input_ids, input_ids.clone()


def make_mask(seq_len, device):
    mask = torch.ones(1, seq_len, seq_len, dtype=torch.float32, device=device)
    return torch.tril(mask)


# ── Profile ──────────────────────────────────────────────────────────

def profile_deep(model, input_ids, labels, mask, device, num_steps, warmup_steps=5):
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.001)

    # Patch everything
    patch_all_ssd(model)
    patch_logo_attention(model)
    patch_blocks(model)

    # Warmup
    for _ in range(warmup_steps):
        optimizer.zero_grad()
        logits = model(input_ids, mask)
        target = labels[:, -1].reshape(-1)
        loss = F.cross_entropy(logits, target, reduction="mean")
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()

    if device.type == "cuda":
        torch.cuda.synchronize()

    # Profiled runs
    for step in range(num_steps):
        timings.clear()

        t0 = time.perf_counter()
        optimizer.zero_grad()
        logits = model(input_ids, mask)
        target = labels[:, -1].reshape(-1)
        loss = F.cross_entropy(logits, target, reduction="mean")
        t1 = time.perf_counter()
        timings.setdefault("total_fwd", []).append((t1 - t0) * 1000)

        t0 = time.perf_counter()
        loss.backward()
        t1 = time.perf_counter()
        timings.setdefault("total_bwd", []).append((t1 - t0) * 1000)

        t0 = time.perf_counter()
        optimizer.step()
        t1 = time.perf_counter()
        timings.setdefault("optimizer", []).append((t1 - t0) * 1000)
        optimizer.zero_grad()

    if device.type == "cuda":
        torch.cuda.synchronize()

    result = {}
    for name, times in timings.items():
        result[name] = sum(times) / len(times) if times else 0
    return result


# ── Main ─────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Deep bottleneck analysis")
    parser.add_argument("--seq-len", type=int, default=16384)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--steps", type=int, default=10)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--output-dir", type=str, default="bench/output/benchmark")
    parser.add_argument("--device", type=str, default="cpu")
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

    print(f"Profiling {args.steps} steps...")
    result = profile_deep(model, input_ids, labels, mask, device, args.steps, args.warmup)

    total_fwd = result.get("total_fwd", 0)
    total_bwd = result.get("total_bwd", 0)
    opt = result.get("optimizer", 0)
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

    # Block forward times
    print(f"\n  --- Block forward times (fwd only) ---")
    for i in range(args.n_layers):
        name = f"block_{i}_fwd"
        ms = result.get(name, 0)
        pct = (ms / total_fwd * 100) if total_fwd > 0 else 0
        bar = "#" * int(pct / 2)
        print(f"    {name:20s} {ms:8.1f} ms  ({pct:5.1f}%)  {bar}")

    # Block sub-ops (from patch_blocks)
    print(f"\n  --- Block sub-ops (forward) ---")
    for i in range(args.n_layers):
        print(f"\n    Block {i}:")
        for sub in ["n1", "mixer", "residual", "n2", "mlp"]:
            name = f"block_{i}_{sub}"
            ms = result.get(name, 0)
            pct = (ms / total_fwd * 100) if total_fwd > 0 else 0
            if pct > 0.1:
                bar = "#" * int(pct / 2)
                print(f"      {name:20s} {ms:8.1f} ms  ({pct:5.1f}%)  {bar}")

    # SSD internal ops
    print(f"\n  --- SSD internal ops (all, sorted by time) ---")
    ssd_ops = sorted([k for k in result.keys() if k.startswith("ssd_")],
                     key=lambda k: result[k], reverse=True)
    for name in ssd_ops:
        ms = result[name]
        pct = (ms / total_fwd * 100) if total_fwd > 0 else 0
        if pct > 0.3:
            bar = "#" * int(pct / 2)
            print(f"    {name:30s} {ms:8.1f} ms  ({pct:5.1f}%)  {bar}")

    # All ops sorted
    print(f"\n  --- All ops sorted by time ---")
    for name in sorted(result.keys(), key=lambda k: result[k], reverse=True):
        if "optimizer" in name:
            continue
        ms = result[name]
        pct = (ms / total_fwd * 100) if total_fwd > 0 else 0
        if pct > 0.1:
            bar = "#" * int(pct / 2)
            print(f"    {name:30s} {ms:8.1f} ms  ({pct:5.1f}%)  {bar}")

    # Save JSON
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_compile" if args.compile else ""
    with open(out_dir / f"deep_bottleneck_seq{args.seq_len}{suffix}.json", "w") as f:
        json.dump({
            "seq_len": args.seq_len, "batch_size": args.batch_size,
            "model_params": n_params, "device": str(device),
            "compile": args.compile,
            "total_forward_ms": total_fwd, "total_backward_ms": total_bwd,
            "optimizer_ms": opt, "total_step_ms": total_step,
            "throughput_tok_s": step_tok_s, "operations": result,
        }, f, indent=2)
    print(f"\n  Result saved to: {out_dir / f'deep_bottleneck_seq{args.seq_len}{suffix}.json'}")
    return result


if __name__ == "__main__":
    main()
