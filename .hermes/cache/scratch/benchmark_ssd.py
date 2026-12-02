#!/usr/bin/env python3
"""Benchmark SSD throughput with composition-optimized config values.

Measures forward+backward throughput (tok/s) at various seq_lens.
Config values (composition-d256-l3-r3-w128):
  d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=512
  n_layers=3, vocab=256

Seq lenses tested: 1024, 4096, 16384, 65536, 131072
Batch sizes: 4 (pretrain), 1 (SFT)
"""

import os
import time
import torch
import json

from tinylab.model.ssd import SSD
from tinylab.config import ModelConfig


def benchmark_ssd():
    """Run SSD benchmark suite."""
    print("=" * 80)
    print("SSD Throughput Benchmark — Composition-Optimized Config")
    print("=" * 80)
    print("Config: d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=512")
    print("Environment:")
    print(f"  OMP_NUM_THREADS={os.environ.get('OMP_NUM_THREADS', 'unset')}")
    print(f"  MKL_NUM_THREADS={os.environ.get('MKL_NUM_THREADS', 'unset')}")
    print(f"  TORCHINDUCTOR_VECTORIZE={os.environ.get('TORCHINDUCTOR_VECTORIZE', 'unset')}")
    print(f"  TORCHINDUCTOR_FREEZING={os.environ.get('TORCHINDUCTOR_FREEZING', 'unset')}")
    print(f"  Torch: {torch.__version__}")
    print(f"  Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
    print()

    d_model = 256
    n_heads = 2
    d_head = 64
    n_state = 32
    chunk_size = 512
    dt_min = 0.001
    dt_max = 0.1
    rope_base = 262144

    seq_lens = [1024, 4096, 16384, 65536, 131072]
    batch_sizes = [4, 1]  # pretrain, sft

    results = []

    for bs in batch_sizes:
        print(f"\n{'─' * 80}")
        print(f"Batch size: {bs}")
        print(f"{'─' * 80}")
        print(f"{'SeqLen':>10s} | {'Fwd(ms)':>8s} {'Bwd(ms)':>8s} {'Total(ms)':>10s} | "
              f"{'Tok/s fwd':>10s} {'Tok/s total':>12s} | {'NaN%':>8s}")
        print(f"{'─' * 80}")

        for sl in seq_lens:
            B = bs
            T = sl
            x = torch.randn(B, T, d_model, dtype=torch.float32)

            # Create fresh model per test (avoids graph reuse issues)
            cfg = ModelConfig(rope_base=rope_base)
            model = SSD(
                d_model=d_model, n_heads=n_heads, d_head=d_head,
                n_state=n_state, chunk_size=chunk_size,
                dt_min=dt_min, dt_max=dt_max, c=cfg,
            )
            model.train()

            # Warmup
            for _ in range(2):
                _ = model(x)

            # Forward + backward timing (one fwd+bwd per iteration)
            t_start = time.perf_counter()
            for _ in range(5):
                out = model(x)
                loss = out.mean()
                loss.backward()
                for p in model.parameters():
                    if p.grad is not None:
                        p.grad.zero_()
            t_end = time.perf_counter()
            total_ms = (t_end - t_start) * 1000.0 / 5

            # Split fwd vs bwd: run just forward
            for _ in range(2):
                _ = model(x)
            t_fwd_start = time.perf_counter()
            for _ in range(5):
                out = model(x)
            t_fwd_end = time.perf_counter()
            fwd_ms = (t_fwd_end - t_fwd_start) * 1000.0 / 5
            bwd_ms = total_ms - fwd_ms

            tok_s_fwd = (B * T) / (fwd_ms / 1000.0)
            tok_s_total = (B * T) / (total_ms / 1000.0)

            # NaN check: fresh forward+backward
            out = model(x)
            loss = out.mean()
            loss.backward()
            nan_count = 0
            inf_count = 0
            total_params = 0
            for p in model.parameters():
                if p.grad is not None:
                    total_params += p.numel()
                    nan_count += int(torch.isnan(p.grad).sum().item())
                    inf_count += int(torch.isinf(p.grad).sum().item())
            pct = (nan_count + inf_count) / total_params * 100 if total_params > 0 else 0
            status = f"{pct:.4f}%"

            print(f"  {T:>10,} | {fwd_ms:>8.1f} {bwd_ms:>8.1f} {total_ms:>10.1f} | "
                  f"{tok_s_fwd:>10.0f} {tok_s_total:>12.0f} | {status:>8s}")

            results.append({
                "batch_size": bs, "seq_len": T,
                "fwd_ms": fwd_ms, "bwd_ms": bwd_ms, "total_ms": total_ms,
                "tok_s_fwd": tok_s_fwd, "tok_s_total": tok_s_total,
                "nan_pct": pct,
            })

    # Summary table
    print(f"\n{'=' * 80}")
    print("SUMMARY")
    print(f"{'=' * 80}")
    print(f"{'BS':>3s} {'SeqLen':>10s} | {'Fwd(ms)':>8s} {'Bwd(ms)':>8s} {'Total(ms)':>10s} | "
          f"{'Tok/s fwd':>10s} {'Tok/s total':>12s} | {'NaN%':>8s}")
    print(f"{'─' * 80}")
    for r in results:
        print(f"{r['batch_size']:>3d} {r['seq_len']:>10,} | "
              f"{r['fwd_ms']:>8.1f} {r['bwd_ms']:>8.1f} {r['total_ms']:>10.1f} | "
              f"{r['tok_s_fwd']:>10.0f} {r['tok_s_total']:>12.0f} | "
              f"{r['nan_pct']:>8.4f}%")

    # Write results to file
    out_path = "/Users/couchetard/openagent-workspace/private/tinylab/.hermes/cache/scratch/benchmark_ssd_results.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")


if __name__ == "__main__":
    benchmark_ssd()
