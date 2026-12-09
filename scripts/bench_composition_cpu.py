#!/usr/bin/env python3
"""Benchmark CompositionModel throughput on CPU.

Measures:
  1. Component breakdown (SWA, SSD, MLP, norm, gate) forward+bwd times
  2. Full training step throughput (tok/s) — compiled + uncompiled
  3. Muon optimizer step detail (Newton-Schulz)
  4. ATen kernel breakdown for compiled step
  5. Inference prompt processing (tok/s) — eager vs compiled
  6. Inference generation (tok/s) — eager vs recurrent vs compiled+recurrent

Usage:
    uv run python scripts/bench_composition_cpu.py [--device cpu] [--seq-len 16384,131072]

Works with the production config: d256, l5, r3, w128, logo=True, logo_local_mode=ssd,
mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True, no MoL.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import time
import json
import argparse
import torch
import torch.profiler as profiler
from pathlib import Path

from tinylab.config import Config
from tinylab.train.models import build_model
from tinylab.train.optimizers import MuonWithAuxAdam
from tinylab.data import UnicodeTokenizer
from tinylab.infer import generate


def make_model():
    """Build the production CompositionModel (d256, l5, r3, w128, logo, ssd)."""
    config = Config()
    object.__setattr__(config.model, "type", "composition")
    object.__setattr__(config.model, "d_model", 256)
    object.__setattr__(config.model, "n_layers", 5)  # 1 anchor + 4 looped
    object.__setattr__(config.model, "window", 128)
    object.__setattr__(config.model, "d_head", 64)
    object.__setattr__(config.model, "q_heads", 2)
    object.__setattr__(config.model, "kv_heads", 1)
    object.__setattr__(config.model, "d_ff", 128)
    object.__setattr__(config.model, "act", "relu2")
    object.__setattr__(config.model, "vocab_size", 256)
    object.__setattr__(config.model, "rms_eps", 1e-6)
    object.__setattr__(config.model, "logo", True)
    object.__setattr__(config.model, "logo_local_mode", "ssd")
    object.__setattr__(config.model, "logo_local_chunk_size", 128)
    object.__setattr__(config.model, "logo_global_chunk_size", 128)
    object.__setattr__(config.model, "n_rounds", 2)
    object.__setattr__(config.model, "rope_base", 262144.0)
    object.__setattr__(config.model, "logit_bias", "none")
    object.__setattr__(config.model, "mamba3_mimo_rank", 2)
    object.__setattr__(config.model, "mamba3_trapezoidal", True)
    object.__setattr__(config.model, "mamba3_bc_norm", True)

    model = build_model(config, "composition",
                        n_rounds=2, logo=True, logo_local_mode="ssd")
    model = model.eval()
    return model, config


def time_fn(fn):
    """Measure a function's execution time in ms."""
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) * 1000


def profile_components(model, bs, sl, label=""):
    """Break down each component's forward+bwd time."""
    device = next(model.parameters()).device
    T = sl
    x = torch.randint(0, 256, (bs, T), device=device)

    print(f"\n{'=' * 70}")
    print(f"  {label or f'batch={bs}, seq_len={sl:,}'}")
    print(f"{'=' * 70}")

    # Embedding
    emb = model._emb[x]
    t = time_fn(lambda: emb.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  Embedding fwd+bwd:         {t:8.1f} ms")

    # Use block 1 (first looped block) for component analysis
    block = model.looped_blocks[1]
    mixer = block.mixer

    # RMSNorm pre
    h_norm = block.n1(emb)
    t = time_fn(lambda: h_norm.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  RMSNorm pre fwd+bwd:       {t:8.1f} ms")

    # LoGoAttention: local branch (SWA or SSD)
    if mixer.logo_local_mode == "ssd":
        # Local SSD: _ssd_local_forward
        local_out = mixer._ssd_local_forward(h_norm, global_final_state=None)
    else:
        local_out = mixer._swa_forward(emb, None, h_norm)
    t = time_fn(lambda: local_out.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  Local branch fwd+bwd:      {t:8.1f} ms")

    # LoGoAttention: global branch (SSD)
    global_out, _ = mixer._ssd_forward(h_norm)
    t = time_fn(lambda: global_out.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  Global SSD fwd+bwd:        {t:8.1f} ms")

    # Gate + blend + residual
    gate_val = torch.sigmoid(mixer.gate(h_norm))
    if mixer.d_model == mixer.q_heads * mixer.d_head:
        ls = local_out.view(bs, T, mixer.q_heads, mixer.d_head) * mixer.blend_beta1[None, None, :, :]
        gs = global_out.view(bs, T, mixer.q_heads, mixer.d_head) * mixer.blend_beta2[None, None, :, :]
        ls = ls.view(bs, T, mixer.q_heads * mixer.d_head)
        gs = gs.view(bs, T, mixer.q_heads * mixer.d_head)
    else:
        # d_model != n_heads*d_head: expand beta to d_model via repeat
        local_beta = mixer.blend_beta1.mean(dim=0).repeat(mixer.d_model // mixer.d_head)
        global_beta = mixer.blend_beta2.mean(dim=0).repeat(mixer.d_model // mixer.d_head)
        ls = local_out * local_beta[None, None, :]
        gs = global_out * global_beta[None, None, :]
    blended = (1.0 - gate_val) * ls + gate_val * gs
    mixer_out = emb + blended
    t = time_fn(lambda: mixer_out.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  Gate+blend+residual:       {t:8.1f} ms")

    # MLP (GLU)
    h2 = block.n2(mixer_out)
    if block.mlp is not None:
        # SparkGLUMLP path
        mlp_out = block.mlp(h2)
    elif block.g is not None and hasattr(block.g, 'w_gu'):
        # FusedGLUMLP path (d_ff < d_model thin FFN)
        gu = block.g.w_gu(h2)
        gate, up = gu.chunk(2, dim=-1)
        mlp_out = block.g.w3(torch.nn.functional.gelu(gate) * up)
    elif block.g is not None and block.u is not None:
        # Standard GLU-MLP path (separate gate, up, down)
        mlp_out = block.d(
            torch.nn.functional.silu(block.g(h2)) * block.u(h2)
        )
    else:
        mlp_out = torch.zeros_like(mixer_out)
    t = time_fn(lambda: mlp_out.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  MLP fwd+bwd:               {t:8.1f} ms")

    # Full body forward
    t = time_fn(lambda: model.body(x, None))
    print(f"\n  Body forward (all blocks):  {t:8.1f} ms")

    # Tied logits + CE loss
    h = model.body(x, None)
    t = time_fn(lambda: torch.nn.functional.cross_entropy(
        model.tied_logits(h[:, -1, :]), x[:, -1]
    ))
    print(f"  Tied logits + CE:          {t:8.1f} ms")

    # Full backward
    t = time_fn(lambda: model.body(x, None).sum().backward())
    model.zero_grad()
    print(f"  Full backward:             {t:8.1f} ms")

    return t


def profile_training_step(model, optimizer, bs, sl, n_steps=5, skip_optimizer=False):
    """Profile a full training step: forward + backward + clip + optimizer."""
    device = next(model.parameters()).device
    timings_list = []

    for step in range(n_steps):
        timings = {}

        # Forward
        t0 = time.time()
        loss = model.compiled_loss(
            torch.randint(0, 256, (bs, sl), device=device),
            torch.randint(0, 256, (bs, sl), device=device),
            None
        )
        timings["forward"] = time.time() - t0

        # Backward
        t0 = time.time()
        loss.backward()
        timings["backward"] = time.time() - t0

        # Grad clip
        t0 = time.time()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        timings["grad_clip"] = time.time() - t0

        # Optimizer step
        if not skip_optimizer:
            t0 = time.time()
            optimizer.step()
            timings["optimizer_step"] = time.time() - t0
            optimizer.zero_grad()
        else:
            timings["optimizer_step"] = 0.0
            optimizer.zero_grad()

        timings_list.append(timings)

    # Average (skip step 0 for compile warmup)
    post = timings_list[1:]
    avg = {}
    for k in post[0].keys():
        avg[k] = sum(t[k] for t in post) / len(post)
    total = sum(avg.values())
    tok_s = (bs * sl) / total
    return avg, total, tok_s


def profile_muon_ns(model, n_steps=5):
    """Profile Muon's Newton-Schulz iteration in detail."""
    grad = None
    for p in model.parameters():
        if p.ndim >= 2 and p.grad is not None:
            grad = p.grad.data
            break
    if grad is None:
        print("  No 2D grad found")
        return

    ns_steps = 5
    a, b, c = 3.4445, -4.775, 2.0315

    print(f"\n  --- Muon Newton-Schulz Detail (param {grad.shape}, ns_steps={ns_steps}) ---")

    # Convert to bfloat16
    t0 = time.time()
    ortho_grad = grad.to(dtype=torch.bfloat16, copy=True)
    t_dtype = time.time() - t0

    # Transpose check
    t0 = time.time()
    if ortho_grad.size(0) > ortho_grad.size(1):
        ortho_grad = ortho_grad.T
    t_transpose = time.time() - t0

    # Normalize
    t0 = time.time()
    ortho_grad.div_(ortho_grad.norm().clamp(min=1e-7))
    t_norm = time.time() - t0

    # Newton-Schulz iterations
    t_iters = 0
    t_gram = 0
    for i in range(ns_steps):
        t0 = time.time()
        gram_matrix = ortho_grad @ ortho_grad.T
        t_gram_iter = time.time() - t0
        t_gram += t_gram_iter

        t0 = time.time()
        gram_update = torch.addmm(gram_matrix, gram_matrix, gram_matrix, beta=b, alpha=c)
        t_addmm1 = time.time() - t0

        t0 = time.time()
        ortho_grad = torch.addmm(ortho_grad, gram_update, ortho_grad, beta=a)
        t_addmm2 = time.time() - t0

        t_iters += t_gram_iter + t_addmm1 + t_addmm2

    total_ns = t_dtype + t_transpose + t_norm + t_iters
    print(f"  Total NS time: {total_ns*1000:.1f} ms")
    print(f"    dtype convert: {t_dtype*1000:.1f} ms")
    print(f"    transpose:     {t_transpose*1000:.1f} ms")
    print(f"    normalize:     {t_norm*1000:.1f} ms")
    print(f"    {ns_steps} iters:     {t_iters*1000:.1f} ms")
    print(f"      Gram matmul: {t_gram*1000:.1f} ms ({t_gram/ns_steps*1000:.1f} ms/iter)")
    print(f"      Addmm x2:    {(t_iters - t_gram)*1000:.1f} ms ({(t_iters - t_gram)/ns_steps*1000:.1f} ms/iter)")


def aten_breakdown(model, x, t):
    """Run torch.profiler on compiled step, show top ATen kernels."""
    print(f"\n  --- ATen Kernel Breakdown (compiled forward+bwd) ---")
    with profiler.profile(activities=[profiler.ProfilerActivity.CPU]) as prof:
        loss = model.compiled_loss(x, t, None)
        loss.backward()

    by_func = {}
    for event in prof.key_averages():
        name = event.key
        ms = event.self_cpu_time_total / 1e6
        if "ProfilerStep" not in name and "CompiledFunction" not in name:
            by_func[name] = by_func.get(name, 0) + ms

    total_aten = sum(by_func.values())
    sorted_aten = sorted(by_func.items(), key=lambda x: x[1], reverse=True)

    print(f"  {'Op':50s} {'Time (ms)':>10s}  {'%':>6s}")
    print(f"  {'─' * 68}")
    for name, ms in sorted_aten[:15]:
        pct = ms / total_aten * 100 if total_aten > 0 else 0
        print(f"    {name:50s} {ms:10.1f}  {pct:5.1f}%")
    if len(sorted_aten) > 15:
        remaining = total_aten - sum(ms for _, ms in sorted_aten[:15])
        pct_rem = 100 - sum(ms / total_aten * 100 for _, ms in sorted_aten[:15])
        print(f"    {'... (remaining)':50s} {remaining:10.1f}  {pct_rem:5.1f}%")


def profile_inference(model, bs, sl, tokenizer, device, n_runs=5):
    """Profile inference: prompt processing and generation throughput."""
    print(f"\n{'=' * 70}")
    print(f"  Inference: batch={bs}, seq_len={sl:,}")
    print(f"{'=' * 70}")

    tokens = torch.randint(0, 256, (bs, sl), device=device)

    # Prompt processing — eager
    t0 = time.perf_counter()
    for _ in range(n_runs):
        with torch.no_grad():
            _ = model.body(tokens, None)
    t_eager = (time.perf_counter() - t0) / n_runs * 1000
    tok_s_eager = sl / (t_eager / 1000)
    print(f"  Prompt (eager):        {tok_s_eager:>8,.0f} tok/s  ({t_eager:8.1f} ms)")

    # Prompt processing — compiled
    compiled_body = torch.compile(model.body, mode="reduce-overhead")
    with torch.no_grad():
        _ = compiled_body(tokens, None)
        _ = compiled_body(tokens, None)
    t0 = time.perf_counter()
    for _ in range(n_runs):
        with torch.no_grad():
            _ = compiled_body(tokens, None)
    t_compiled = (time.perf_counter() - t0) / n_runs * 1000
    tok_s_compiled = sl / (t_compiled / 1000)
    print(f"  Prompt (compiled):     {tok_s_compiled:>8,.0f} tok/s  ({t_compiled:8.1f} ms)")
    print(f"  Compile speedup:       {tok_s_compiled / tok_s_eager:.2f}x")

    # Generation — eager, greedy
    gen_n = min(20, max(5, sl // 1024))
    t0 = time.perf_counter()
    for _ in range(n_runs):
        with torch.no_grad():
            gen_ids, _ = generate(model, tokens, tokenizer, "unicode",
                                  max_new_tokens=gen_n, temperature=0.0)
    t_gen_eager = (time.perf_counter() - t0) / n_runs * 1000
    gen_tok_s_eager = gen_n / (t_gen_eager / 1000)
    print(f"  Gen (eager, greedy):   {gen_tok_s_eager:>8,.0f} tok/s  ({t_gen_eager:8.1f} ms)")

    # Generation — recurrent, greedy
    t0 = time.perf_counter()
    for _ in range(n_runs):
        with torch.no_grad():
            gen_ids, _ = generate(model, tokens, tokenizer, "unicode",
                                  max_new_tokens=gen_n, temperature=0.0,
                                  use_recurrent=True)
    t_gen_rec = (time.perf_counter() - t0) / n_runs * 1000
    gen_tok_s_rec = gen_n / (t_gen_rec / 1000)
    print(f"  Gen (recurrent):       {gen_tok_s_rec:>8,.0f} tok/s  ({t_gen_rec:8.1f} ms)")
    print(f"  Recurrent speedup:     {gen_tok_s_rec / gen_tok_s_eager:.2f}x")

    # Generation — compiled + recurrent (skip for long sequences to avoid hangs)
    if sl <= 8192:
        compiled_gen = torch.compile(generate, mode="reduce-overhead")
        t0 = time.perf_counter()
        for _ in range(n_runs):
            with torch.no_grad():
                gen_ids, _ = compiled_gen(model, tokens, tokenizer, "unicode",
                                      max_new_tokens=gen_n, temperature=0.0,
                                      use_recurrent=True)
        t_gen_comp_rec = (time.perf_counter() - t0) / n_runs * 1000
        gen_tok_s_comp_rec = gen_n / (t_gen_comp_rec / 1000)
        print(f"  Gen (comp+rec):        {gen_tok_s_comp_rec:>8,.0f} tok/s  ({t_gen_comp_rec:8.1f} ms)")
    else:
        print(f"  Gen (comp+rec):        SKIPPED (seq_len > 8192)")

    return {
        "prompt_eager_tok_s": round(tok_s_eager),
        "prompt_compiled_tok_s": round(tok_s_compiled),
        "prompt_compile_speedup": round(tok_s_compiled / tok_s_eager, 2),
        "gen_eager_tok_s": round(gen_tok_s_eager),
        "gen_recurrent_tok_s": round(gen_tok_s_rec),
        "gen_recurrent_speedup": round(gen_tok_s_rec / gen_tok_s_eager, 2),
        "gen_compiled_recurrent_tok_s": round(gen_tok_s_comp_rec),
    }


def main():
    parser = argparse.ArgumentParser(description="CompositionModel CPU benchmark")
    parser.add_argument("--device", type=str, default="cpu")
    parser.add_argument("--seq-len", type=str, default="16384,131072",
                        help="Comma-separated sequence lengths")
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--output", type=str, default=None)
    args = parser.parse_args()

    seq_lens = [int(s.strip()) for s in args.seq_len.split(",")]

    print("=" * 72)
    print("  CompositionModel CPU Throughput Benchmark")
    print(f"  Torch: {torch.__version__}")
    print(f"  OMP threads: {os.environ.get('OMP_NUM_THREADS', 'unset')}")
    print(f"  torch threads: {torch.get_num_threads()}")
    print(f"  CPU cores: {os.cpu_count()}")
    print("=" * 72)

    results = {
        "torch_version": torch.__version__,
        "omp_threads": os.environ.get("OMP_NUM_THREADS"),
        "torch_threads": torch.get_num_threads(),
        "cpu_cores": os.cpu_count(),
    }

    # ── Build model once, reuse ──
    print("\nLoading model...")
    model, config = make_model()
    model = model.to(args.device)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"  Params: {total_params:,}")
    print(f"  n_layers={config.model.n_layers}, n_rounds={config.model.n_rounds}")
    print(f"  logo={config.model.logo}, logo_local_mode={config.model.logo_local_mode}")
    print(f"  mamba3_mimo_rank={config.model.mamba3_mimo_rank}")

    # Compile the model
    model.enable_compile(mode="reduce-overhead")

    # Optimizer — Muon handles 2D params only; AdamW handles 1D/3D+ (norm weights, SSD 3D state)
    muon_params = [p for p in model.parameters() if p.ndim == 2]
    other_params = [p for p in model.parameters() if p.ndim != 2]
    optimizer = MuonWithAuxAdam([
        dict(params=muon_params, lr=0.01, weight_decay=0.1, momentum=0.95,
             ns_steps=5, ns_coefficients=(3.4445, -4.775, 2.0315),
             adjust_lr_fn="match_rms_adamw"),
        dict(params=other_params, lr=0.001, weight_decay=0.1,
             betas=(0.9, 0.95)),
    ])

    tokenizer = UnicodeTokenizer(vocab_size=config.model.vocab_size)

    # ── Per-sequence-length benchmarks ──
    for seq_len in seq_lens:
        bs = args.batch_size if seq_len <= 32768 else 1
        label = f"batch={bs}, seq_len={seq_len:,}"

        # 1. Component breakdown
        print(f"\n{'#' * 72}")
        print(f"# TRAINING: {label}")
        print(f"{'#' * 72}")
        profile_components(model, bs, seq_len, label)

        # 2. Full training step throughput
        print(f"\n{'=' * 72}")
        print(f"  Full Training Step Throughput")
        print(f"{'=' * 72}")
        if seq_len > 8192:
            # Skip optimizer for large seq — Muon SVD on huge 2D grads is extremely slow.
            # We only need fwd+bwd timing for bottleneck analysis.
            print("  Skipping optimizer step (seq_len > 8K — Muon SVD too slow)")
            avg, total, tok_s = profile_training_step(model, optimizer, bs, seq_len, n_steps=3, skip_optimizer=True)
        else:
            avg, total, tok_s = profile_training_step(model, optimizer, bs, seq_len, n_steps=5)
        print(f"\n  AVERAGED (steps 1-4, no compile warmup):")
        print(f"  Total: {total*1000:.0f} ms | {tok_s:.0f} tok/s")
        for k, v in sorted(avg.items(), key=lambda x: -x[1]):
            pct = v / total * 100
            print(f"    {k:20s}: {v*1000:6.1f} ms ({pct:5.1f}%)")
        results.setdefault("training", {})[str(seq_len)] = {
            "batch_size": bs,
            "seq_len": seq_len,
            "total_ms": round(total * 1000),
            "tok_s": round(tok_s),
            "phases": {k: round(v * 1000, 1) for k, v in avg.items()},
        }

        # 3. Muon NS detail (skip for large seq — huge matmuls on 2D grads)
        if seq_len <= 8192:
            profile_muon_ns(model)
        else:
            print(f"\n  Skipping Muon NS detail (seq_len > 8K — too slow)")

        # 4. ATen kernel breakdown (skip for large seq — profiler overhead)
        if seq_len <= 8192:
            aten_breakdown(model,
                           torch.randint(0, 256, (bs, seq_len), device=args.device),
                           torch.randint(0, 256, (bs, seq_len), device=args.device))
        else:
            print(f"  Skipping ATen breakdown (seq_len > 8K — too slow)")

        # 5. Inference benchmark (skip for very long seq — compile too slow)
        if seq_len <= 8192:
            print(f"\n{'#' * 72}")
            print(f"# INFERENCE: {label}")
            print(f"{'#' * 72}")
            inf = profile_inference(model, bs, seq_len, tokenizer, args.device)
            results.setdefault("inference", {})[str(seq_len)] = inf
        else:
            print(f"\n  Skipping inference benchmark (seq_len > 8K — compile too slow)")

    # ── Summary table ──
    print(f"\n{'=' * 72}")
    print("  SUMMARY")
    print(f"{'=' * 72}")
    print(f"{'Config':<40} {'Train tok/s':>12} {'Prompt(E)':>12} {'Prompt(C)':>12} {'Gen(R)':>10}")
    print(f"{'─' * 86}")
    for seq_len, tr in results.get("training", {}).items():
        inf = results.get("inference", {}).get(seq_len, {})
        print(f"  bs={tr['batch_size']}, sl={int(seq_len):>8,}  "
              f"{tr['tok_s']:>12,.0f}  "
              f"{inf.get('prompt_eager_tok_s', 0):>12,}  "
              f"{inf.get('prompt_compiled_tok_s', 0):>12,}  "
              f"{inf.get('gen_recurrent_tok_s', 0):>10,}")

    # Save results
    if args.output:
        with open(args.output, "w") as f:
            json.dump(results, f, indent=2)
        print(f"\nResults saved to: {args.output}")

    print("\nDone.")


if __name__ == "__main__":
    main()
