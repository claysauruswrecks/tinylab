#!/usr/bin/env python3
"""Compare compiled vs uncompiled step times to measure Inductor fusion benefit.

If compiled is much faster, Inductor is fusing well. If not, we may need
custom kernels or algorithmic changes.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"
os.environ["TORCHINDUCTOR_FREEZING"] = "1"
os.environ["TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS"] = "CPP"

import time
import torch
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


def timed_step_uncompiled(model, x, t, steps=5):
    """Run steps with eager (uncompiled) model. Returns avg ms per step."""
    times = []
    for _ in range(steps):
        t0 = time.perf_counter()
        h = model.body(x, None)
        logits = model.tied_logits(h[:, -1, :])
        loss = torch.nn.functional.cross_entropy(logits, t[:, -1])
        loss.backward()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
        model.zero_grad()
    return sum(times) / len(times)


def timed_step_compiled(model, x, t, steps=5):
    """Run steps with compiled model. Returns avg ms per step."""
    times = []
    for _ in range(steps):
        t0 = time.perf_counter()
        loss = model.compiled_loss(x, t, None)
        loss.backward()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return sum(times) / len(times)


def run_benchmark(bs, sl, label=""):
    print(f"\n{'=' * 70}")
    print(f"  {label or f'batch={bs}, seq_len={sl:,}'}")
    print(f"{'=' * 70}")

    model = make_model()
    device = next(model.parameters()).device
    x = torch.randint(0, 256, (bs, sl), device=device)
    t = torch.randint(0, 256, (bs, sl), device=device)

    # Uncompiled warmup
    print("  Uncompiled warmup...")
    _ = timed_step_uncompiled(model, x, t, steps=2)

    # Uncompiled measurement
    print("  Uncompiled measurement...")
    uncompiled_ms = timed_step_uncompiled(model, x, t, steps=3)
    print(f"    Avg step: {uncompiled_ms:.1f} ms")
    print(f"    Throughput: {(bs * sl) / (uncompiled_ms / 1000):.0f} tok/s")

    # Compile
    print("  Compiling with max-autotune...")
    model.enable_compile(mode="max-autotune")

    # Compiled warmup
    print("  Compiled warmup...")
    _ = timed_step_compiled(model, x, t, steps=2)

    # Compiled measurement
    print("  Compiled measurement...")
    compiled_ms = timed_step_compiled(model, x, t, steps=3)
    print(f"    Avg step: {compiled_ms:.1f} ms")
    print(f"    Throughput: {(bs * sl) / (compiled_ms / 1000):.0f} tok/s")

    speedup = uncompiled_ms / compiled_ms if compiled_ms > 0 else 0
    print(f"\n  SPEEDUP: {speedup:.2f}x (uncompiled {uncompiled_ms:.0f}ms → compiled {compiled_ms:.0f}ms)")

    # Element-wise breakdown (uncompiled)
    print("\n  Uncompiled component breakdown:")
    el = model
    device = next(el.parameters()).device
    x_test = torch.randint(0, 256, (bs, sl), device=device)
    t_test = torch.randint(0, 256, (bs, sl), device=device)

    # Embedding
    t0 = time.perf_counter()
    emb = el._emb[x_test]
    t_emb = (time.perf_counter() - t0) * 1000

    # Body forward
    t0 = time.perf_counter()
    h = el.body(x_test, None)
    t_body = (time.perf_counter() - t0) * 1000

    # Tied logits
    t0 = time.perf_counter()
    logits = el.tied_logits(h[:, -1, :])
    t_logits = (time.perf_counter() - t0) * 1000

    # Loss
    t0 = time.perf_counter()
    loss = torch.nn.functional.cross_entropy(logits, t_test[:, -1])
    t_loss = (time.perf_counter() - t0) * 1000

    print(f"    Embedding:    {t_emb:6.1f} ms")
    print(f"    Body (fwd):   {t_body:6.1f} ms")
    print(f"    Tied logits:  {t_logits:6.1f} ms")
    print(f"    Loss (CE):    {t_loss:6.1f} ms")

    del model
    return {
        "bs": bs, "sl": sl,
        "uncompiled_ms": uncompiled_ms,
        "compiled_ms": compiled_ms,
        "speedup": speedup,
        "tok_s_uncompiled": (bs * sl) / (uncompiled_ms / 1000),
        "tok_s_compiled": (bs * sl) / (compiled_ms / 1000),
    }


print("=" * 80)
print("Compiled vs Uncompiled Step Time Benchmark")
print(f"Torch: {torch.__version__}")
print(f"VECTORIZE={os.environ.get('TORCHINDUCTOR_VECTORIZE')}")
print(f"FREEZING={os.environ.get('TORCHINDUCTOR_FREEZING')}")
print(f"GEMM_BACKEND={os.environ.get('TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS')}")
print("=" * 80)

results = []
for bs, sl in [(4, 16384), (1, 131072)]:
    r = run_benchmark(bs, sl)
    results.append(r)

# Summary
print(f"\n{'=' * 80}")
print("SUMMARY")
print(f"{'BS':>3s} {'SeqLen':>10s} | {'Uncomp(ms)':>11s} {'Comp(ms)':>9s} {'Speedup':>8s} | {'Tok/s uncomp':>13s} {'Tok/s comp':>11s}")
print(f"{'─' * 80}")
for r in results:
    print(f"{r['bs']:>3d} {r['sl']:>10,} | {r['uncompiled_ms']:>11.1f} {r['compiled_ms']:>9.1f} {r['speedup']:>8.2f}x | "
          f"{r['tok_s_uncompiled']:>13.0f} {r['tok_s_compiled']:>11.0f}")

print(f"\nKey question: If speedup < 2x, Inductor fusion is limited and")
print(f"custom kernels or algorithmic changes may be needed.")
print(f"If speedup > 3x, Inductor is doing well — focus on reducing op count.")
