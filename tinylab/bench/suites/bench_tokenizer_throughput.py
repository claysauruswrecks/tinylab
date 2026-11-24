"""Benchmark tokenizer throughput.

Run:
    python -m tinylab.bench.suites.bench_tokenizer_throughput --steps 100

Derived from scripts/_profile_tokenizer.py, _profile_tokenizer2.py.
Measures tokenization speed for different tokenizer types by encoding
8 texts of ~400 tokens each, repeated `steps` times.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

from ...data.tokenizer import UnicodeTokenizer


def bench_tokenizer_throughput(seq_len: int, vocab_size: int, steps: int) -> dict:
    """Benchmark tokenizer throughput for different tokenizer types.

    Tokenizes 8 sample texts of ~seq_len tokens each, repeated `steps` times.

    Returns:
        dict with throughput stats per tokenizer.
    """
    # Build sample texts: 8 strings of ~seq_len characters each
    samples = [f"Sample text {i} with repeated content " * (seq_len // 30 + 1) for i in range(8)]
    results = {}
    tokenizers = [
        ("unicode", "Unicode"),
    ]

    for tok_type, label in tokenizers:
        print(f"\n  Tokenizing with {label}...")
        t_start = time.perf_counter()
        total_tokens = 0

        tokenizer = UnicodeTokenizer(vocab_size=vocab_size)
        for _ in range(steps):
            for text in samples:
                encoded = tokenizer.encode(text)
                total_tokens += len(encoded)

        elapsed = time.perf_counter() - t_start
        results[tok_type] = {
            "label": label,
            "elapsed": elapsed,
            "total_tokens": total_tokens,
            "tokens_per_sec": total_tokens / elapsed if elapsed > 0 else 0,
            "texts_per_sec": 8 * steps / elapsed if elapsed > 0 else 0,
        }
        print(f"    {label}: {elapsed:.2f}s, {total_tokens:,} tokens, "
              f"{results[tok_type]['tokens_per_sec']:,.0f} tok/s")

    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=100, help="Number of encode rounds")
    parser.add_argument("--seq-len", type=int, default=400, help="Sample text length (tokens)")
    parser.add_argument("--vocab-size", type=int, default=16384, help="Vocabulary size")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    args = parser.parse_args()

    print("=== Tokenizer Throughput Benchmark ===")
    results = bench_tokenizer_throughput(args.seq_len, args.vocab_size, args.steps)

    print(f"\n{'=' * 60}")
    print(f"{'Tokenizer':<12} {'Elapsed(s)':>12} {'Tok/sec':>12} {'Texts/sec':>12}")
    print(f"{'-' * 48}")
    for key, r in results.items():
        if "error" in r:
            print(f"{r['label']:<12} {'ERROR':>12} {'N/A':>12} {'N/A':>12}  {r['error']}")
        else:
            print(f"{r['label']:<12} {r['elapsed']:>12.2f} "
                  f"{r['tokens_per_sec']:>12,.0f} {r['texts_per_sec']:>12,.0f}")
    print(f"{'=' * 60}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_tokenizer_throughput_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["tokenizer_type", "label", "elapsed_s", "total_tokens",
                         "tokens_per_sec", "texts_per_sec", "seq_len", "vocab_size", "steps"])
        for key, r in results.items():
            if "error" not in r:
                writer.writerow([key, r["label"], f"{r['elapsed']:.2f}", r["total_tokens"],
                                 f"{r['tokens_per_sec']:.0f}", f"{r['texts_per_sec']:.0f}",
                                 args.seq_len, args.vocab_size, args.steps])
            else:
                writer.writerow([key, r["label"], "ERROR", "", "", "",
                                 args.seq_len, args.vocab_size, args.steps])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
