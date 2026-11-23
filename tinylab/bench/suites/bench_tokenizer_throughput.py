"""Benchmark tokenizer throughput.

Run:
    python -m tinylab.bench.suites.bench_tokenizer_throughput --steps 100

Derived from scripts/_profile_tokenizer.py, _profile_tokenizer2.py.
Measures tokenization speed for different tokenizer types.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

from ...data.dataset import TokenizedDataset


def bench_tokenizer_throughput(seq_len: int, vocab_size: int, steps: int) -> dict:
    """Benchmark tokenizer throughput for different tokenizer types.

    Returns:
        dict with throughput stats per tokenizer.
    """
    results = {}
    tokenizers = [
        ("amx_bpe", "AMX BPE"),
        ("unicode", "Unicode"),
    ]

    for tok_type, label in tokenizers:
        print(f"\n  Tokenizing with {label}...")
        t_start = time.perf_counter()

        try:
            ds = TokenizedDataset(
                seq_length=seq_len,
                vocab_size=vocab_size,
                tokenizer_type=tok_type,
                data_source="mathcamps",
                dataset_name="mathcamps/mathcamps",
                dataset_config="math",
            )
            # Run through the dataset once (this tokenizes everything)
            n_seq = len(ds) or 0
            elapsed = time.perf_counter() - t_start
            results[tok_type] = {
                "label": label,
                "elapsed": elapsed,
                "dataset_size": n_seq,
            }
            print(f"    {label}: {elapsed:.2f}s for {n_seq:,} sequences")
        except Exception as e:
            results[tok_type] = {
                "label": label,
                "error": str(e),
            }
            print(f"    {label}: ERROR — {e}")

    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=100, help="Dataset size steps")
    parser.add_argument("--seq-len", type=int, default=1024, help="Sequence length")
    parser.add_argument("--vocab-size", type=int, default=16384, help="Vocabulary size")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    args = parser.parse_args()

    print("=== Tokenizer Throughput Benchmark ===")
    results = bench_tokenizer_throughput(args.seq_len, args.vocab_size, args.steps)

    print(f"\n{'=' * 60}")
    print(f"{'Tokenizer':<12} {'Elapsed(s)':>12} {'Sequences':>12}")
    print(f"{'-' * 36}")
    for key, r in results.items():
        if "error" in r:
            print(f"{r['label']:<12} {'ERROR':>12} {r['error']}")
        else:
            print(f"{r['label']:<12} {r['elapsed']:>12.2f} {r['dataset_size']:>12,}")
    print(f"{'=' * 60}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_tokenizer_throughput_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["tokenizer_type", "label", "elapsed_s", "dataset_size", "seq_len", "vocab_size"])
        for key, r in results.items():
            if "error" not in r:
                writer.writerow([key, r["label"], f"{r['elapsed']:.2f}", r["dataset_size"],
                                 args.seq_len, args.vocab_size])
            else:
                writer.writerow([key, r["label"], "ERROR", "", args.seq_len, args.vocab_size])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
