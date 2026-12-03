#!/usr/bin/env python3
"""Mamba-3 LoGo attention parameter sweep.

Sweeps the LoGo attention params that affect throughput:
  - logo_local_mode: "swa" (sliding window) vs "ssd" (structured state space)
  - logo_local_window: override window size for local branch
  - logo_global_window: override window size for global branch
  - logo_local_chunk_size: chunk size for local SSD branch
  - logo_global_chunk_size: chunk size for global SSD branch

Measures both parallel forward and recurrent decode throughput.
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


def build_mamba3_cfg(
    logo_local_mode="swa",
    logo_local_window=None,
    logo_global_window=None,
    logo_local_chunk_size=None,
    logo_global_chunk_size=None,
    logo=True,
    mamba3_mimo_rank=2,
    mamba3_trapezoidal=True,
    mamba3_bc_norm=True,
):
    """Build config + model for given LoGo + Mamba-3 params."""
    mc = ModelConfig(
        logo=logo,
        logo_local_mode=logo_local_mode,
        logo_local_window=logo_local_window,
        logo_global_window=logo_global_window,
        logo_local_chunk_size=logo_local_chunk_size,
        logo_global_chunk_size=logo_global_chunk_size,
        mamba3_mimo_rank=mamba3_mimo_rank,
        mamba3_trapezoidal=mamba3_trapezoidal,
        mamba3_bc_norm=mamba3_bc_norm,
    )
    config = Config(model=mc)
    model = build_model(config, "composition")
    return config, model


def benchmark_parallel(model, config, seq_len, n_runs=5, compile_model=False):
    """Benchmark parallel forward throughput (tok/s)."""
    model.eval()
    total_tokens = 0
    total_time = 0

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

    with torch.no_grad():
        loss = model.loss(x, x, mask).item()

    return tok_s, loss


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Mamba-3 LoGo param sweep")
    parser.add_argument("--seq-lens", nargs="+", type=int, default=[16384, 32768, 65536, 131072])
    parser.add_argument("--compile", action="store_true", help="Run with torch.compile")
    parser.add_argument("--parallel-runs", type=int, default=5)
    parser.add_argument("--output", type=str, default="bench_mamba3_logo_sweep.json")
    args = parser.parse_args()

    # Configuration matrix
    configs = [
        # (name, logo_local_mode, logo_local_window, logo_global_window, logo_local_chunk_size, logo_global_chunk_size)
        ("baseline", "swa", None, None, None, None),
        ("ssd_local", "ssd", None, None, None, None),
        ("ssd_local_w128", "ssd", 128, None, None, None),
        ("ssd_local_w512", "ssd", 512, None, None, None),
        ("ssd_local_w1024", "ssd", 1024, None, None, None),
        ("ssd_local_c64", "ssd", None, None, 64, None),
        ("ssd_local_c128", "ssd", None, None, 128, None),
        ("ssd_local_c256", "ssd", None, None, 256, None),
        ("ssd_global_w128", "ssd", None, 128, None, None),
        ("ssd_global_w512", "ssd", None, 512, None, None),
        ("ssd_global_w1024", "ssd", None, 1024, None, None),
        ("ssd_global_c64", "ssd", None, None, None, 64),
        ("ssd_global_c128", "ssd", None, None, None, 128),
        ("ssd_global_c256", "ssd", None, None, None, 256),
        ("ssd_both_w128", "ssd", 128, 128, None, None),
        ("ssd_both_w512", "ssd", 512, 512, None, None),
        ("ssd_both_c64", "ssd", None, None, 64, 64),
        ("ssd_both_c128", "ssd", None, None, 128, 128),
        ("ssd_both_w256_c256", "ssd", 256, 256, 256, 256),
    ]

    all_results = []

    for cfg_name, local_mode, local_win, glob_win, local_cs, glob_cs in configs:
        print(f"\n{'='*70}")
        print(f"CONFIG: {cfg_name}")
        print(f"  local_mode={local_mode} local_win={local_win} glob_win={glob_win}")
        print(f"  local_chunk={local_cs} glob_chunk={glob_cs}")
        print(f"{'='*70}")

        config, model = build_mamba3_cfg(
            logo_local_mode=local_mode,
            logo_local_window=local_win,
            logo_global_window=glob_win,
            logo_local_chunk_size=local_cs,
            logo_global_chunk_size=glob_cs,
        )
        params = sum(p.numel() for p in model.parameters())
        print(f"  Params: {params:,}")

        feature_results = {
            "name": cfg_name,
            "params": params,
            "overrides": {
                "logo_local_mode": local_mode,
                "logo_local_window": local_win,
                "logo_global_window": glob_win,
                "logo_local_chunk_size": local_cs,
                "logo_global_chunk_size": glob_cs,
            },
            "parallel": {},
        }

        print(f"\n  --- Parallel Forward (compile={args.compile}) ---")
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

        all_results.append(feature_results)
        print()

    # ── Summary table ───────────────────────────────────────────
    print(f"\n{'='*80}")
    print("SUMMARY TABLE")
    print(f"{'='*80}")
    header = f"{'Config':<25}"
    for sl in args.seq_lens:
        header += f" | Par {sl:>8}"
    print(header)
    print("-" * len(header))

    for fr in all_results:
        row = f"{fr['name']:<25}"
        for sl in args.seq_lens:
            par = fr["parallel"].get(str(sl), {})
            tok_s = par.get("tok_s", 0)
            row += f" | {tok_s:>8.0f}"
        print(row)

    # ── Save results ────────────────────────────────────────────
    output = args.output
    with open(output, "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\nResults saved to {output}")


if __name__ == "__main__":
    main()
