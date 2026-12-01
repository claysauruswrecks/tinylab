#!/usr/bin/env python3
"""Break down LoGoAttention SWA vs SSD vs MLP backward times.

Each component is timed in isolation from a fresh forward pass, then
we show the full step for comparison.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import time
import torch
import torch.profiler as profiler
from tinylab.config import Config
from tinylab.train.models import build_model


def make_model():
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
    return model


def time_fn(fn):
    """Measure a function's execution time."""
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) * 1000


def profile_components(model, bs, sl, label=""):
    device = next(model.parameters()).device
    T = sl
    x = torch.randint(0, 256, (bs, T), device=device)
    t = torch.randint(0, 256, (bs, T), device=device)

    print(f"\n{'=' * 70}")
    print(f"  {label or f'batch={bs}, seq_len={sl:,}'}")
    print(f"{'=' * 70}")

    # ---- Embedding ----
    emb = model._emb[x]
    t_fwd = time_fn(lambda: emb.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  Embedding fwd+bwd:       {t_fwd:8.1f} ms")

    # ---- Per-block components (block 0) ----
    block0 = model.looped_blocks[0]
    mixer = block0.mixer

    # Pre-norm
    h_norm = block0.n1(emb)
    t_fwd = time_fn(lambda: h_norm.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  Pre-norm (RMSNorm) bwd:  {t_fwd:8.1f} ms")

    # SWA local
    swa_out = mixer._swa_forward(emb, None, h_norm)
    t_fwd = time_fn(lambda: swa_out.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  SWA local fwd+bwd:       {t_fwd:8.1f} ms")

    # SSD global
    ssd_out = mixer._ssd_forward(h_norm)
    t_fwd = time_fn(lambda: ssd_out.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  SSD global fwd+bwd:      {t_fwd:8.1f} ms")

    # ContextNorm + Gate + Blend
    B, T_len, _ = swa_out.shape
    n_heads = mixer.q_heads
    d_head = mixer.d_head
    head_dim = n_heads * d_head

    if mixer.d_model == head_dim:
        ln = swa_out.view(B, T_len, n_heads, d_head)
        lr = ln.pow(2).mean(-1, keepdim=True).add(mixer.ctx_norm_eps).rsqrt()
        ln = ln * lr * mixer.ctx_norm_local[None, None, :, None]
        gn = ssd_out.view(B, T_len, n_heads, d_head)
        gr = gn.pow(2).mean(-1, keepdim=True).add(mixer.ctx_norm_eps).rsqrt()
        gn = gn * gr * mixer.ctx_norm_global[None, None, :, None]
        swa_out = ln.view(B, T_len, head_dim)
        ssd_out = gn.view(B, T_len, head_dim)

    gate_val = torch.sigmoid(mixer.gate(h_norm))
    blended = gate_val * swa_out + (1.0 - gate_val) * ssd_out
    mixer_out = emb + blended
    t_fwd = time_fn(lambda: mixer_out.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  ContextNorm+Gate+Blend:  {t_fwd:8.1f} ms")

    # MLP (GLU)
    h2 = block0.n2(mixer_out)
    mlp_out = block0.d(
        torch.nn.functional.silu(block0.g(h2)) * block0.u(h2)
    )
    t_fwd = time_fn(lambda: mlp_out.sum().backward(retain_graph=True))
    model.zero_grad()
    print(f"  GLU MLP fwd+bwd:         {t_fwd:8.1f} ms")

    # ---- Full body forward ----
    t_fwd = time_fn(lambda: model.body(x, None))
    print(f"\n  Body forward (all blocks): {t_fwd:8.1f} ms")

    # ---- Tied logits + Loss ----
    h = model.body(x, None)
    t_fwd = time_fn(lambda: torch.nn.functional.cross_entropy(
        model.tied_logits(h[:, -1, :]), t[:, -1]))
    print(f"  Tied logits + CE:        {t_fwd:8.1f} ms")

    # ---- Full backward ----
    t_fwd = time_fn(lambda: model.body(x, None).sum().backward())
    model.zero_grad()
    print(f"  Full backward:           {t_fwd:8.1f} ms")

    # ---- Compiled step ----
    model.enable_compile(mode="max-autotune")
    x2 = torch.randint(0, 256, (bs, T), device=device)
    t2 = torch.randint(0, 256, (bs, T), device=device)

    # Warmup
    _ = model.compiled_loss(x2, t2, None)

    t_fwd = time_fn(lambda: (
        model.compiled_loss(x2, t2, None).backward()
    ))
    print(f"\n  Compiled step:           {t_fwd:8.1f} ms")
    print(f"  Throughput:              {(bs * T) / (t_fwd / 1000):.0f} tok/s")

    # ---- ATen kernel breakdown ----
    print(f"\n  --- ATen Kernel Breakdown (compiled) ---")
    with profiler.profile(activities=[profiler.ProfilerActivity.CPU]) as prof:
        loss3 = model.compiled_loss(x2, t2, None)
        loss3.backward()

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
    for name, ms in sorted_aten[:20]:
        pct = ms / total_aten * 100 if total_aten > 0 else 0
        print(f"    {name:50s} {ms:10.1f}  {pct:5.1f}%")
    if len(sorted_aten) > 20:
        remaining = total_aten - sum(ms for _, ms in sorted_aten[:20])
        pct_rem = 100 - sum(ms / total_aten * 100 for _, ms in sorted_aten[:20])
        print(f"    {'... (remaining)':50s} {remaining:10.1f}  {pct_rem:5.1f}%")


print("=" * 80)
print("Component Breakdown: SWA vs SSD vs MLP")
print(f"Torch: {torch.__version__}")
print("=" * 80)

model = make_model()
profile_components(model, 4, 16384, "BS=4, 16K (pretrain)")
del model

model = make_model()
profile_components(model, 1, 131072, "BS=1, 131K (SFT)")
del model
