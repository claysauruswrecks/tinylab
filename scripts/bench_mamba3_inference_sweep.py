#!/usr/bin/env python3
"""Full Mamba-3 inference throughput sweep.

Sweeps all Mamba-3 feature combinations for both parallel forward
and recurrent decode throughput, across multiple sequence lengths.
Mirrors the mamba2 sweep pattern for parity.

Usage:
    python scripts/bench_mamba3_inference_sweep.py [--seq-lens 64 256 1024 4096 16384]

Feature matrix:
    baseline   — SISO, exp-Euler, no BC norm
    trapezoidal — trapezoidal discretization only
    mimo_r2    — MIMO rank-2 only
    bc_norm    — BC RMS norm only
    all        — all Mamba-3 features (mimo_r2 + trapezoidal + bc_norm)
"""

from __future__ import annotations

import json
import os
import sys
import time

import torch

os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")

from tinylab.config import Config, ModelConfig
from tinylab.train import build_model


# ── Feature matrix ──────────────────────────────────────────────
FEATURES = [
    ("baseline", {}),
    ("trapezoidal", {"mamba3_trapezoidal": True}),
    ("mimo_r2", {"mamba3_mimo_rank": 2}),
    ("bc_norm", {"mamba3_bc_norm": True}),
    ("all", {"mamba3_mimo_rank": 2, "mamba3_trapezoidal": True, "mamba3_bc_norm": True}),
]


def build_model_cfg(name: str, overrides: dict) -> tuple:
    """Build a config + model for the given feature combination."""
    mc = ModelConfig(**overrides)
    config = Config(model=mc)
    model = build_model(config, "composition")
    return config, model


def benchmark_parallel(model, config, seq_len, n_runs=5, compile_model=False):
    """Benchmark parallel forward throughput (tok/s)."""
    model.eval()
    total_tokens = 0
    total_time = 0

    # Build causal mask: [B, T] where each position can attend to itself and previous
    for run in range(n_runs):
        x = torch.randint(0, config.model.vocab_size, (1, seq_len))
        mask = torch.ones(1, seq_len, dtype=torch.bool)

        with torch.no_grad():
            if compile_model:
                compiled = torch.compile(model, mode="reduce-overhead")
                compiled(x, mask)  # warmup
                start = time.perf_counter()
                out = compiled(x, mask)
                end = time.perf_counter()
            else:
                start = time.perf_counter()
                out = model(x, mask)
                end = time.perf_counter()

        total_tokens += seq_len
        total_time += (end - start)

    tok_s = total_tokens / total_time if total_time > 0 else 0

    # Compute loss for reference
    with torch.no_grad():
        loss = model.loss(x, x, mask).item()

    return tok_s, loss


def benchmark_recurrent(model, config, prompt_len=64, gen_len=128, n_runs=3, compile_model=False):
    """Benchmark autoregressive generation throughput (tok/s).

    Since CompositionModel does not support true recurrent step() with KV cache,
    we simulate generation by growing the sequence one token at a time using
    full forward passes. This is a conservative measure — real inference with
    KV-cached decode would be faster.
    """
    model.eval()
    total_gen_tokens = 0
    total_time = 0

    for run in range(n_runs):
        prompt = torch.randint(0, config.model.vocab_size, (1, prompt_len))
        prompt_mask = torch.ones(1, prompt_len, dtype=torch.bool)
        with torch.no_grad():
            _ = model(prompt, prompt_mask)

        # Grow input starts as the prompt
        grow_input = prompt
        grow_mask = prompt_mask
        with torch.no_grad():
            if compile_model:
                compiled = torch.compile(model, mode="reduce-overhead")
                # Warmup: prefill
                compiled(prompt, prompt_mask)
                # Warmup: one-step grow
                next_token = torch.randint(0, config.model.vocab_size, (1, 1))
                grow_input = torch.cat([prompt, next_token], dim=-1)
                grow_mask = torch.ones(1, grow_input.size(1), dtype=torch.bool)
                compiled(grow_input, grow_mask)
                start = time.perf_counter()
                for _ in range(gen_len):
                    next_token = torch.randint(0, config.model.vocab_size, (1, 1))
                    grow_input = torch.cat([grow_input, next_token], dim=-1)
                    grow_mask = torch.ones(1, grow_input.size(1), dtype=torch.bool)
                    compiled(grow_input, grow_mask)
                end = time.perf_counter()
            else:
                start = time.perf_counter()
                for _ in range(gen_len):
                    next_token = torch.randint(0, config.model.vocab_size, (1, 1))
                    grow_input = torch.cat([grow_input, next_token], dim=-1)
                    grow_mask = torch.ones(1, grow_input.size(1), dtype=torch.bool)
                    model(grow_input, grow_mask)
                end = time.perf_counter()

        total_gen_tokens += gen_len
        total_time += (end - start)

    tok_s = total_gen_tokens / total_time if total_time > 0 else 0
    return tok_s


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Mamba-3 inference sweep")
    parser.add_argument("--seq-lens", nargs="+", type=int, default=[64, 256, 1024, 4096, 16384])
    parser.add_argument("--compile", action="store_true", help="Run with torch.compile")
    parser.add_argument("--parallel-runs", type=int, default=5, help="Parallel benchmark runs")
    parser.add_argument("--decode-runs", type=int, default=3, help="Decode benchmark runs")
    parser.add_argument("--output", type=str, default="bench_mamba3_inference_sweep.json")
    args = parser.parse_args()

    all_results = []

    for feat_name, overrides in FEATURES:
        print(f"\n{'='*70}")
        print(f"FEATURE: {feat_name}")
        print(f"  MIMO rank={overrides.get('mamba3_mimo_rank', 1)}")
        print(f"  Trapezoidal={overrides.get('mamba3_trapezoidal', False)}")
        print(f"  BC norm={overrides.get('mamba3_bc_norm', False)}")
        print(f"{'='*70}")

        config, model = build_model_cfg(feat_name, overrides)
        params = sum(p.numel() for p in model.parameters())
        print(f"  Params: {params:,}")

        feature_results = {
            "name": feat_name,
            "params": params,
            "overrides": overrides,
            "parallel": {},
            "decode": {},
        }

        # ── Parallel forward sweep ──────────────────────────────
        print(f"\n  --- Parallel Forward (bs=1, compile={args.compile}) ---")
        print(f"  {'Seq Len':>10} | {'Tok/s':>10} | {'Time (s)':>10} | {'Loss':>10}")
        print(f"  {'-'*50}")

        for seq_len in args.seq_lens:
            tok_s, loss = benchmark_parallel(
                model, config, seq_len,
                n_runs=args.parallel_runs,
                compile_model=args.compile,
            )
            fwd_time = seq_len / tok_s if tok_s > 0 else 0
            print(f"  {seq_len:>10} | {tok_s:>10.0f} | {fwd_time:>10.2f} | {loss:>10.4f}")
            feature_results["parallel"][str(seq_len)] = {
                "tok_s": round(tok_s, 1),
                "time_s": round(fwd_time, 3),
                "loss": round(loss, 4),
            }

        # ── Recurrent decode sweep ──────────────────────────────
        print(f"\n  --- Recurrent Decode (prompt=64, gen=128, compile={args.compile}) ---")
        decode_tok_s = benchmark_recurrent(
            model, config,
            prompt_len=64, gen_len=128,
            n_runs=args.decode_runs,
            compile_model=args.compile,
        )
        decode_time = 128 / decode_tok_s if decode_tok_s > 0 else 0
        print(f"  Decode tok/s: {decode_tok_s:.0f}  ({decode_time:.3f}s for 128 tokens)")
        feature_results["decode"] = {
            "tok_s": round(decode_tok_s, 1),
            "time_s": round(decode_time, 3),
            "prompt_len": 64,
            "gen_len": 128,
        }

        all_results.append(feature_results)
        print()

    # ── Summary table ───────────────────────────────────────────
    print(f"\n{'='*80}")
    print("SUMMARY TABLE")
    print(f"{'='*80}")
    header = f"{'Feature':<15}"
    for sl in args.seq_lens:
        header += f" | Par {sl:>8}"
    header += f" | Decode {'>'*8}"
    print(header)
    print("-" * len(header))

    for fr in all_results:
        row = f"{fr['name']:<15}"
        for sl in args.seq_lens:
            par = fr["parallel"].get(str(sl), {})
            tok_s = par.get("tok_s", 0)
            row += f" | {tok_s:>8.0f}"
        dec = fr["decode"].get("tok_s", 0)
        row += f" | {dec:>8.0f}"
        print(row)

    # ── Save results ────────────────────────────────────────────
    output = args.output
    with open(output, "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nResults saved to {output}")


if __name__ == "__main__":
    main()
