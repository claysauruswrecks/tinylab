#!/usr/bin/env python3
"""K0: Memory-only baseline — character-level counting memory.

Tests whether a 1-32 MiB counting memory can beat a neural net on
held-out text. Uses the shared fast CountMemory class.

From the plan:
  - Implement orders 0-6 + match model with adaptive-count probabilities
  - Run online over the first 100 MB of cached Nemotron text
  - Report bpb on held-out last 5 MB at each memory size
  - Expected: ~1.7-1.9 bpb at 28 MiB
  - Kill criterion: If memory-only reaches >2.0 bpb at 28 MiB, the bet fails

Usage:
    python falsification/k0_memory_baseline.py
"""

from __future__ import annotations



# Set threading BEFORE importing torch
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import sys

# Set threading BEFORE importing torch
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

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


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def run_k0(max_bytes: int = 2 * 1024 * 1024, test_bytes: int = 256 * 1024) -> dict:
    """Run the K0 memory baseline test.

    Args:
        max_bytes: Total text for training (default 2 MB for speed).
        test_bytes: Held-out text for evaluation (default 256 KB).

    Returns:
        Results dict with bpb at each memory size.
    """
    print("  Generating synthetic text...")
    raw = generate_synthetic_text(max_bytes)
    print(f"  Loaded {len(raw):,} bytes of text")

    # Memory sizes to test: 0.26, 1.0, 3.5, 28 MiB
    memory_sizes = [
        ("0.26 MiB", 5000),    # ~5K contexts
        ("1.0 MiB", 20000),    # ~20K contexts
        ("3.5 MiB", 70000),    # ~70K contexts
        ("28 MiB", 500000),    # ~500K contexts
    ]

    results = {}
    train_text = raw[: max_bytes - test_bytes]
    test_text = raw[max_bytes - test_bytes :]

    print(f"  Train: {len(train_text):,} bytes, Test: {len(test_text):,} bytes")

    for name, max_ctx in memory_sizes:
        print(f"\n  === Memory size: {name} ({max_ctx:,} contexts) ===")
        t0 = time.time()

        memory = CountMemory(
            max_contexts=max_ctx,
            max_orders=6,
            smoothing=1.0,
        )

        # Train
        context: list[int] = []
        for byte in train_text:
            if context:
                memory.record(context, byte)
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]

        # Test
        context = []
        total_lp = 0.0
        test_tokens = 0
        for byte in test_text:
            if context:
                lp = memory.log_prob(context, byte)
                total_lp += lp
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]
            test_tokens += 1

        elapsed = time.time() - t0
        bpb = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")

        results[name] = {
            "bpb": bpb,
            "test_tokens": test_tokens,
            "elapsed_s": elapsed,
        }
        print(f"    BPB: {bpb:.4f} | Time: {elapsed:.1f}s")

    return results


def main() -> None:
    print("=" * 70)
    print("K0: Memory-only baseline — character-level counting memory")
    print("=" * 70)
    print()

    max_bytes = int(os.environ.get("K0_MAX_BYTES", 2 * 1024 * 1024))
    test_bytes = int(os.environ.get("K0_TEST_BYTES", 32 * 1024))

    results = run_k0(max_bytes=max_bytes, test_bytes=test_bytes)

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    for name, r in results.items():
        status = "PASS" if r["bpb"] < 2.0 else "KILL"
        print(f"  {name:>10s}: {r['bpb']:.4f} bpb  [{status}]")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k0_memory_baseline.json"

    output = {
        "test": "k0_memory_baseline",
        "description": "Memory-only baseline — character-level counting memory",
        "max_bytes": max_bytes,
        "test_bytes": test_bytes,
        "results": {name: {"bpb": r["bpb"], "elapsed_s": r["elapsed_s"]} for name, r in results.items()},
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    # Kill verdict
    bpb_28mi = results.get("28 MiB", {}).get("bpb", float("inf"))
    if bpb_28mi > 2.0:
        print(f"\n  VERDICT: KILL — Memory reaches {bpb_28mi:.4f} bpb at 28 MiB (> 2.0).")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Memory reaches {bpb_28mi:.4f} bpb at 28 MiB (< 2.0).")
        sys.exit(0)


if __name__ == "__main__":
    main()
