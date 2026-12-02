"""Isolated benchmark of Mamba-3 SSD components.

Measures throughput impact of each Mamba-3 feature independently:
  1. MIMO B expansion (rank-1 vs rank-2)
  2. Trapezoidal discretization (off vs on)
  3. BC RMS normalization (off vs on)
  4. Full Mamba-3 (all features)

Compares both parallel forward and recurrent decode throughput.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")

import sys, time, json, argparse

sys.path.insert(0, "..")

import torch
from tinylab.config import ModelConfig
from tinylab.model.ssd import SSD


def make_ssd(mimo_rank=1, trapezoidal=False, bc_norm=False, mode="parallel"):
    """Create an SSD layer with specified Mamba-3 features."""
    c = ModelConfig(
        d_model=256, n_layers=1, d_ff=128, window=128, act="relu2",
        vocab_size=256, d_head=64, n_heads=4, kv_heads=4,
        chunk_size=64, n_rounds=2, rope_base=262144.0,
        mamba3_mimo_rank=mimo_rank,
        mamba3_trapezoidal=trapezoidal,
        mamba3_bc_norm=bc_norm,
    )

    ssd = SSD(
        d_model=256,
        n_heads=4,
        d_head=64,
        n_state=32,
        chunk_size=64,
        c=c,
        mode=mode,
    )
    return ssd


def benchmark_parallel(ssd, seq_len, runs=20):
    """Benchmark parallel forward throughput."""
    ssd.eval()
    x = torch.randn(1, seq_len, 256)

    # Warmup
    with torch.no_grad():
        ssd(x)
    torch.cuda.synchronize() if torch.cuda.is_available() else None

    times = []
    for _ in range(runs):
        with torch.no_grad():
            start = time.perf_counter()
            _ = ssd(x)
            end = time.perf_counter()
        times.append(end - start)

    # Remove first (cold) run
    times = sorted(times)[1:]
    avg_time = sum(times) / len(times)
    tok_per_sec = seq_len / avg_time
    return tok_per_sec, avg_time, times


def benchmark_recurrent(ssd, gen_len, runs=20):
    """Benchmark recurrent decode throughput."""
    ssd.eval()
    state = ssd.reset_state(1, torch.device("cpu"))

    # Warmup: prefill + one step
    prompt = torch.randn(1, 64, 256)
    with torch.no_grad():
        _ = ssd(prompt)
    state = ssd.reset_state(1, prompt.device)
    for _ in range(64):
        token = torch.randn(1, 1, 256)
        _, state = ssd.step(token, state)

    times = []
    for _ in range(runs):
        state = ssd.reset_state(1, prompt.device)
        start = time.perf_counter()
        for _ in range(gen_len):
            token = torch.randn(1, 1, 256)
            _, state = ssd.step(token, state)
        end = time.perf_counter()
        times.append(end - start)

    # Remove first (cold) run
    times = sorted(times)[1:]
    avg_time = sum(times) / len(times)
    tok_per_sec = gen_len / avg_time
    return tok_per_sec, avg_time, times


def make_label(mimo_rank, trapezoidal, bc_norm):
    parts = []
    if mimo_rank > 1:
        parts.append(f"mimo_r{mimo_rank}")
    if trapezoidal:
        parts.append("trap")
    if bc_norm:
        parts.append("bcnorm")
    return " + ".join(parts) if parts else "baseline"


def main():
    parser = argparse.ArgumentParser(description="Mamba-3 SSD component benchmark")
    parser.add_argument("--seq-len", type=int, default=4096, help="Sequence length for parallel benchmark")
    parser.add_argument("--gen-len", type=int, default=256, help="Generation length for recurrent benchmark")
    parser.add_argument("--runs", type=int, default=20, help="Number of benchmark runs")
    parser.add_argument("--ssd", choices=["global", "local"], default="global", help="Which SSD to benchmark")
    args = parser.parse_args()

    # Configuration matrix: each Mamba-3 feature as a binary flag
    configs = [
        (1, False, False),  # baseline (SISO, exp-Euler, no BC norm)
        (2, False, False),  # MIMO rank-2 only
        (1, True, False),   # trapezoidal only
        (1, False, True),   # BC norm only
        (2, True, True),    # all Mamba-3 features
    ]

    print("=" * 70)
    print(f"Mamba-3 SSD Component Benchmark ({args.ssd})")
    print(f"  parallel seq_len={args.seq_len}, recurrent gen_len={args.gen_len}")
    print(f"  runs={args.runs}, OMP_THREADS=12")
    print("=" * 70)

    # --- Parallel forward ---
    print(f"\n{'Feature':<35} {'Tok/s':>10} {'Time(s)':>10} {'vs base':>10}")
    print("-" * 65)

    baseline_parallel = None
    results_parallel = []

    for mimo, trap, bcn in configs:
        label = make_label(mimo, trap, bcn)
        ssd = make_ssd(mimo_rank=mimo, trapezoidal=trap, bc_norm=bcn, mode="parallel")
        tp, avg_t, raw = benchmark_parallel(ssd, args.seq_len, runs=args.runs)

        if baseline_parallel is None:
            baseline_parallel = tp
            vs = "—"
        else:
            vs = f"{(tp / baseline_parallel * 100):+.1f}%"

        results_parallel.append((label, tp, avg_t))
        print(f"  {label:<33} {tp:>10.0f} {avg_t:>10.3f} {vs:>10}")

    # --- Recurrent decode ---
    print(f"\n{'Feature':<35} {'Tok/s':>10} {'Time(s)':>10} {'vs base':>10}")
    print("-" * 65)

    baseline_recurrent = None
    results_recurrent = []

    for mimo, trap, bcn in configs:
        label = make_label(mimo, trap, bcn)
        ssd = make_ssd(mimo_rank=mimo, trapezoidal=trap, bc_norm=bcn, mode="recurrent")
        tp, avg_t, raw = benchmark_recurrent(ssd, args.gen_len, runs=args.runs)

        if baseline_recurrent is None:
            baseline_recurrent = tp
            vs = "—"
        else:
            vs = f"{(tp / baseline_recurrent * 100):+.1f}%"

        results_recurrent.append((label, tp, avg_t))
        print(f"  {label:<33} {tp:>10.0f} {avg_t:>10.3f} {vs:>10}")

    # --- Summary table ---
    print(f"\n{'Feature':<35} {'Par. Tok/s':>12} {'Dec. Tok/s':>12}")
    print("-" * 60)
    for i, (label, tp_par, _) in enumerate(results_parallel):
        tp_rec = results_recurrent[i][1]
        print(f"  {label:<35} {tp_par:>12.0f} {tp_rec:>12.0f}")

    print("\nDone.")


if __name__ == "__main__":
    main()
