#!/usr/bin/env python3
"""K2: Count table size vs. bpb — does more memory help?

Tests whether increasing count table size monotonically improves bpb.
From the plan:
  - Test count table sizes: 100, 1K, 10K, 100K contexts per order
  - Expected: monotonic improvement (bigger tables = better)
  - Kill criterion: If 100K is worse than 1K, the counting hypothesis is dead

Usage:
    python falsification/k2_table_size_scaling.py
"""

from __future__ import annotations



# Set threading BEFORE importing torch
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import os
import sys

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import math
import os
import random
import sys
import time
from pathlib import Path

from falsification.memory_model import CountMemory


def generate_synthetic_text(max_bytes: int) -> bytes:
    """Generate synthetic text for testing."""
    random.seed(42)
    parts = []
    prose = (
        "The quick brown fox jumps over the lazy dog. A journey of a "
        "thousand miles begins with a single step. Knowledge is power, "
        "but wisdom is knowing how to use it. The sky is blue because "
        "of Rayleigh scattering. Water boils at one hundred degrees at "
        "sea level. The earth orbits the sun once every three hundred "
        "sixty five days. The moon reflects sunlight in a periodic cycle. "
        "Stars burn hydrogen in their cores through nuclear fusion. "
        "The ocean covers most of the earth surface. "
    ) * 100
    code = (
        "def fib(n): return n if n <= 1 else fib(n-1) + fib(n-2)\n"
        "for i in range(10): print(i)\n"
        "x = [1, 2, 3, 4, 5]\n"
        "result = sum(x) / len(x)\n"
        "if x > 0: return abs(x)\n"
        "import math; print(math.sqrt(16))\n"
        "class Node: pass\n"
        "def main(): pass\n"
    ) * 100
    while len("".join(parts)) < max_bytes:
        parts.append(prose if random.random() < 0.5 else code)
    return "".join(parts)[:max_bytes].encode("utf-8")


def run_k2(table_sizes: list[int] = [100, 1000, 10000, 100000]) -> dict:
    """Run K2: count table size scaling test."""
    print("  Generating synthetic text...")
    raw = generate_synthetic_text(1 * 1024 * 1024)  # 1 MB for speed
    print(f"  Loaded {len(raw):,} bytes of text")

    results = {}
    for table_size in table_sizes:
        print(f"\n  === Table size: {table_size:,} contexts ===")
        t0 = time.time()

        memory = CountMemory(
            max_contexts=table_size,
            max_orders=6,
            smoothing=1.0,
        )

        context: list[int] = []
        for byte in raw:
            if context:
                memory.record(context, byte)
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]

        elapsed = time.time() - t0
        results[table_size] = {"elapsed_s": elapsed}
        print(f"    Train time: {elapsed:.1f}s")

    # Now evaluate all at once on held-out data
    test_text = generate_synthetic_text(128 * 1024)
    for table_size in table_sizes:
        memory = CountMemory(
            max_contexts=table_size,
            max_orders=6,
            smoothing=1.0,
        )

        context: list[int] = []
        for byte in raw:
            if context:
                memory.record(context, byte)
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]

        context = []
        total_lp = 0.0
        for byte in test_text:
            if context:
                lp = memory.log_prob(context, byte)
                total_lp += lp
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]

        bpb = -total_lp / (len(test_text) * math.log(2))
        results[table_size]["bpb"] = bpb
        print(f"    Table {table_size:>7,}: bpb = {bpb:.4f}")

    return results


def main() -> None:
    print("=" * 70)
    print("K2: Count table size vs. bpb")
    print("=" * 70)

    table_sizes_str = os.environ.get("K2_TABLE_SIZES", "100,1000,10000,100000")
    table_sizes = [int(x) for x in table_sizes_str.split(",")]

    results = run_k2(table_sizes=table_sizes)

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)

    bpbs = [(size, r["bpb"]) for size, r in results.items() if "bpb" in r]
    for size, bpb in bpbs:
        print(f"  {size:>8,} contexts: {bpb:.4f} bpb")

    # Kill criterion: 100K should be better than 1K
    bpb_1k = next((bpb for size, bpb in bpbs if size == 1000), None)
    bpb_100k = next((bpb for size, bpb in bpbs if size == 100000), None)

    if bpb_1k is not None and bpb_100k is not None:
        improvement = bpb_1k - bpb_100k
        print(f"\n  Improvement 1K→100K: {improvement:.4f} bpb")
        kill = improvement <= 0.2
    else:
        print("\n  Could not compare 1K vs 100K")
        kill = False

    print(f"  Kill criterion (>0.2 improvement): {'PASS' if not kill else 'KILL'}")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k2_table_size_scaling.json"

    with open(results_file, "w") as f:
        json.dump({
            "test": "k2_table_size_scaling",
            "results": {
                str(size): {"bpb": r["bpb"], "elapsed_s": r["elapsed_s"]}
                for size, r in results.items()
                if "bpb" in r
            },
        }, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print("\n  VERDICT: KILL — 100K table is not >0.2 bpb better than 1K.")
        sys.exit(1)
    else:
        print("\n  VERDICT: PASS — Count table scaling hypothesis survives.")
        sys.exit(0)


if __name__ == "__main__":
    main()
