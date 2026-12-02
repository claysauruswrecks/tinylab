#!/usr/bin/env python3
"""Isolated SSD parallel vs recurrent benchmark.

Measures SSD `forward()` (parallel) vs `step()` (recurrent) directly,
without the autoregressive context-growth confounder.

Usage:
    python scripts/bench_ssd_modes.py
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")

import time
import torch
from pathlib import Path

from tinylab.config import Config
from tinylab.train.models import build_model
from tinylab.train.model_kwargs import make_model_kwargs

def build_model_from_checkpoint(ckpt_path):
    raw = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    metadata = raw.get("config", {})
    if not metadata:
        metadata = raw.get("model_state", {}).get("config", {})
    config = Config.from_dict(metadata)

    model_kwargs = {}
    composition_keys = [
        "n_rounds", "re_inject", "nope_layers",
        "sample_softmax", "n_negatives",
        "unlikelihood_alpha", "unlikelihood_level", "unlikelihood_window",
        "gating_type", "spark_density",
        "hapax", "hapax_window",
        "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
        "stochastic_act", "stochastic_sparsity", "venom_sparsity",
        "n_shared", "wasi_rank",
        "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
        "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef", "mol_layers",
        "logo", "logo_pool_ratio", "logo_local_mode",
        "logo_window", "logo_local_window", "logo_local_chunk_size",
        "logo_global_window", "logo_global_chunk_size",
        "logo_local_recurrent", "logo_global_recurrent",
        "n_layers",
    ]
    for key in composition_keys:
        val = getattr(config.model, key, None)
        if val is not None:
            model_kwargs[key] = val

    model = build_model(config, "composition", **model_kwargs)
    sd = raw.get("model_state", raw)
    missing, unexpected = model.load_state_dict(sd, strict=False)
    return config, model, len(missing), len(unexpected)

def bench_ssd_parallel(config, model, seq_len, n_runs=50):
    """Benchmark SSD forward() (parallel mode) on a single layer."""
    model.eval()
    looped = model.looped_blocks
    logo_layer = None
    for blk in looped:
        if hasattr(blk, "_logo") and blk._logo:
            logo_layer = blk
            break
    if logo_layer is None:
        return None

    ssd = logo_layer.mixer.ssd_global

    B, T, D = 1, seq_len, config.model.d_model
    x = torch.randn(B, T, D, device="cpu")

    # Warmup
    with torch.no_grad():
        _ = ssd(x)

    timings = []
    with torch.no_grad():
        for _ in range(n_runs):
            start = time.perf_counter()
            out = ssd(x)
            elapsed = time.perf_counter() - start
            timings.append(elapsed)

    avg_ms = (sum(timings) / len(timings)) * 1000
    tok_s = seq_len / (avg_ms / 1000)
    return {
        "mode": "parallel (SSD.forward)",
        "seq_len": seq_len,
        "avg_ms": round(avg_ms, 1),
        "tok_s": round(tok_s),
        "min_ms": round(min(timings) * 1000, 1),
        "max_ms": round(max(timings) * 1000, 1),
    }

def bench_ssd_recurrent(config, model, seq_len, n_runs=20):
    """Benchmark SSD step() (recurrent mode) — one token at a time."""
    model.eval()
    looped = model.looped_blocks
    logo_layer = None
    for blk in looped:
        if hasattr(blk, "_logo") and blk._logo:
            logo_layer = blk
            break
    if logo_layer is None:
        return None

    ssd = logo_layer.mixer.ssd_global
    B, D = 1, config.model.d_model

    # Warmup: run step once to init state
    x0 = torch.randn(B, 1, D, device="cpu")
    state = ssd.reset_state(B, x0.device)
    with torch.no_grad():
        _ = ssd.step(x0, state)

    timings = []
    with torch.no_grad():
        for _ in range(n_runs):
            state = ssd.reset_state(B, x0.device)
            start = time.perf_counter()
            for _ in range(seq_len):
                x = torch.randn(B, 1, D, device="cpu")
                _, state = ssd.step(x, state)  # reassign state
            elapsed = time.perf_counter() - start
            timings.append(elapsed)

    avg_ms = (sum(timings) / len(timings)) * 1000
    tok_s = seq_len / (avg_ms / 1000)
    return {
        "mode": "recurrent (SSD.step)",
        "seq_len": seq_len,
        "avg_ms": round(avg_ms, 1),
        "tok_s": round(tok_s),
        "min_ms": round(min(timings) * 1000, 1),
        "max_ms": round(max(timings) * 1000, 1),
    }

def bench_logo_step(config, model, seq_len, n_runs=20):
    """Benchmark Block.step() (recurrent) — full layer with LoGoAttention."""
    model.eval()
    looped = model.looped_blocks
    logo_layer = None
    for blk in looped:
        if hasattr(blk, "_logo") and blk._logo:
            logo_layer = blk
            break
    if logo_layer is None:
        return None

    B, D = 1, config.model.d_model
    x0 = torch.randn(B, 1, D, device="cpu")

    # Warmup
    cache = {}
    with torch.no_grad():
        logo_layer.mixer.reset_ssd_state(B, x0.device)
        _ = logo_layer.step(x0, None, None, None, cache={})

    timings = []
    with torch.no_grad():
        for _ in range(n_runs):
            cache = {}
            logo_layer.mixer.reset_ssd_state(B, x0.device)
            start = time.perf_counter()
            for _ in range(seq_len):
                x = torch.randn(B, 1, D, device="cpu")
                _ = logo_layer.step(x, None, None, None, cache=cache)
            elapsed = time.perf_counter() - start
            timings.append(elapsed)

    avg_ms = (sum(timings) / len(timings)) * 1000
    tok_s = seq_len / (avg_ms / 1000)
    return {
        "mode": "recurrent (Block.step)",
        "seq_len": seq_len,
        "avg_ms": round(avg_ms, 1),
        "tok_s": round(tok_s),
        "min_ms": round(min(timings) * 1000, 1),
        "max_ms": round(max(timings) * 1000, 1),
    }

def main():
    ckpt_path = "checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261201_1329.pt"
    if not Path(ckpt_path).exists():
        print(f"ERROR: Checkpoint not found: {ckpt_path}")
        return

    print("=" * 72)
    print("  SSD Parallel vs Recurrent — Isolated Benchmark")
    print("=" * 72)

    config, model, missing, unexpected = build_model_from_checkpoint(ckpt_path)
    model = model.to("cpu")
    model.eval()
    print(f"Model loaded: missing={missing}, unexpected={unexpected}")
    print(f"Params: {sum(p.numel() for p in model.parameters()):,}")
    print(f"n_rounds={config.model.n_rounds}, logo={config.model.logo}")
    print(f"chunk_size={getattr(config.model, 'chunk_size', 'N/A')}")
    print()

    seq_lengths = [64, 256, 1024]
    n_runs = 10

    print(f"{'SeqLen':>10} {'Mode':<30} {'tok/s':>10} {'ms/seq':>10} {'Min ms':>10} {'Max ms':>10}")
    print("-" * 82)

    for seq_len in seq_lengths:
        # Parallel
        p = bench_ssd_parallel(config, model, seq_len, n_runs)
        if p:
            print(f"  {seq_len:>10} {p['mode']:<30} {p['tok_s']:>10,} {p['avg_ms']:>10.1f} {p['min_ms']:>10.1f} {p['max_ms']:>10.1f}")

        # Recurrent
        r = bench_ssd_recurrent(config, model, seq_len, n_runs)
        if r:
            speedup = p["tok_s"] / r["tok_s"] if p and r["tok_s"] > 0 else 0
            print(f"  {seq_len:>10} {r['mode']:<30} {r['tok_s']:>10,} {r['avg_ms']:>10.1f} {r['min_ms']:>10.1f} {r['max_ms']:>10.1f}  (parallel is {speedup:.1f}x faster)")

        # Block.step
        s = bench_logo_step(config, model, seq_len, n_runs)
        if s:
            print(f"  {seq_len:>10} {s['mode']:<30} {s['tok_s']:>10,} {s['avg_ms']:>10.1f} {s['min_ms']:>10.1f} {s['max_ms']:>10.1f}")

        print()

    print("=" * 72)
    print("  Key Insight")
    print("=" * 72)
    print("  Parallel SSD.forward processes ALL tokens in ONE matrix op.")
    print("  Recurrent SSD.step processes ONE token per call, but each call")
    print("  is O(1) regardless of total sequence length.")
    print()
    print("  For prefill (full prompt): parallel is much faster (throughput).")
    print("  For decode (one token at a time): recurrent is the only option")
    print("  — parallel would reprocess the full context each step.")
    print()
    print("  The 'speedup' shown is parallel throughput vs recurrent throughput")
    print("  for the SAME number of tokens — this measures SSD kernel efficiency,")
    print("  not the autoregressive advantage of caching.")

if __name__ == "__main__":
    main()
