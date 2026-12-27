#!/usr/bin/env python3
"""K3: Order-0 vs. n-gram — does context length matter?

Tests whether increasing context order improves bpb. If memory works
because it counts, longer contexts should help significantly.

From the plan:
  - Test max_orders: 0, 1, 2, 3, 6
  - Expected: monotonic improvement with order
  - Kill criterion: If order 0 is within 0.05 bpb of order 6,
    the n-gram mechanism hypothesis is dead

Usage:
    uv run python falsification/k3_order_comparison.py
"""

from __future__ import annotations


# Set threading BEFORE importing torch
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import json
import math
import os
import random
import sys
import time
from pathlib import Path

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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


def run_k3(orders: list[int] | None = None) -> dict:
    """Run K3: order-0 vs. n-gram comparison."""
    if orders is None:
        orders = [0, 1, 2, 3, 6]

    print("  Generating synthetic text...")
    raw = generate_synthetic_text(1 * 1024 * 1024)  # 1 MB for speed
    print(f"  Total text: {len(raw):,} bytes")

    train_end = len(raw) // 2
    test_data = raw[train_end:]
    test_data = test_data[:50_000]  # Cap test tokens for speed

    results = {}

    for max_order in orders:
        print(f"\n  === max_order={max_order} ===")
        t0 = time.time()

        memory = CountMemory(
            max_contexts=50_000,
            max_orders=max_order,
            smoothing=1.0,
        )

        context: list[int] = []
        for byte in raw[:train_end]:
            if context:
                memory.record(context, byte)
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]

        context = []
        total_lp = 0.0
        test_tokens = 0
        for byte in test_data:
            if context:
                lp = memory.log_prob(context, byte)
                total_lp += lp
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]
            test_tokens += 1

        elapsed = time.time() - t0
        bpb = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")

        results[max_order] = {"bpb": bpb, "elapsed_s": elapsed}
        print(f"    BPB: {bpb:.4f} | Time: {elapsed:.1f}s")

    return results


def main() -> None:
    print("=" * 70)
    print("K3: Order-0 vs. n-gram — does context length matter?")
    print("=" * 70)

    results = run_k3()

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    for order, r in results.items():
        print(f"  order={order:>2d}: {r['bpb']:.4f} bpb")

    bpb_0 = results.get(0, {}).get("bpb", float("inf"))
    bpb_6 = results.get(6, {}).get("bpb", float("inf"))
    diff = bpb_0 - bpb_6

    print(f"\n  BPB(order=0) - BPB(order=6) = {diff:.4f}")
    kill = diff <= 0.05

    print(f"  Kill criterion (diff <= 0.05): {'PASS' if not kill else 'KILL'}")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k3_order_comparison.json"

    output = {
        "test": "k3_order_comparison",
        "results": {str(k): {"bpb": v["bpb"]} for k, v in results.items()},
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print("\n  VERDICT: KILL — Order 0 is within 0.05 bpb of order 6.")
        print("  The n-gram mechanism hypothesis is dead.")
        sys.exit(1)
    else:
        print("\n  VERDICT: PASS — Longer context helps.")
        sys.exit(0)


if __name__ == "__main__":
    main()
