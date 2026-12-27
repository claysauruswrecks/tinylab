#!/usr/bin/env python3
"""K1: Count cap / decay at topic switch — bounded count tables.

Tests whether bounded count tables cause a measurable bpb spike at
topic switches. From §13 H8 (J13): counting memory 'forgives' topic
switches because old counts decay.

From the plan:
  - Run memory from K0 with count caps (60, 120, ∞)
  - Measure bpb in 1 MB windows across the switch
  - Expected: Cap=60 shows a 0.02+ bpb spike right after the switch
  - Kill criterion: If no cap shows a >0.02 bpb spike, decay hypothesis is dead

Usage:
    python falsification/k1_count_cap_decay.py
"""

from __future__ import annotations



# Set threading BEFORE importing torch
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import sys

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import math
import os
import sys
import time
from pathlib import Path

from falsification.memory_model import CountMemory


def generate_topic_switch_text(
    topic_a_size: int = 3 * 1024 * 1024,
    topic_b_size: int = 3 * 1024 * 1024,
    switch_window: int = 512 * 1024,
) -> bytes:
    """Generate text with a sharp topic switch."""
    import random

    random.seed(42)

    prose = (
        "The quick brown fox jumps over the lazy dog. A journey of a "
        "thousand miles begins with a single step. Knowledge is power, "
        "but wisdom is knowing how to use it. The sky is blue because "
        "of Rayleigh scattering. Water boils at one hundred degrees at "
        "sea level. The earth orbits the sun once every three hundred "
        "sixty five days. The moon reflects sunlight in a periodic cycle. "
        "Stars burn hydrogen in their cores through nuclear fusion. "
        "The ocean covers most of the earth surface. Mountains form when "
        "tectonic plates collide. Rivers carve valleys over millennia. "
        "Rain falls when water vapor condenses into droplets. Wind moves "
        "air from high to low pressure zones. Seasons change as the earth "
        "tilts toward or away from the sun. Snow forms when temperatures "
        "drop below freezing. Thunderstorms bring lightning and heavy rain. "
    ) * 50

    code = (
        "def fib(n): return n if n <= 1 else fib(n-1) + fib(n-2)\n"
        "for i in range(10): print(i)\n"
        "x = [1, 2, 3, 4, 5]\n"
        "result = sum(x) / len(x)\n"
        "if x > 0: return abs(x)\n"
        "import math; print(math.sqrt(16))\n"
        "class Node: pass\n"
        "def main(): pass\n"
        "y = lambda x: x * 2\n"
        "z = {k: v for k, v in enumerate(range(10))}\n"
        "while True: break\n"
        "try: raise Exception()\n"
        "except: pass\n"
        "a, b = 0, 1\n"
        "for _ in range(100): a, b = b, a + b\n"
        "print(a)\n"
    ) * 50

    topic_a = prose[:topic_a_size]
    switch_zone = (prose + code)[:switch_window]
    topic_b = code[:topic_b_size]

    return (topic_a + switch_zone + topic_b).encode("utf-8")


def run_k1(
    max_contexts: int = 60,
    window_bytes: int = 1024 * 1024,
) -> dict:
    """Run K1: count cap / decay at topic switch."""
    print(f"  Generating text with topic switch...")
    raw = generate_topic_switch_text(
        topic_a_size=2 * 1024 * 1024,
        topic_b_size=2 * 1024 * 1024,
        switch_window=256 * 1024,
    )
    print(f"  Total text: {len(raw):,} bytes")

    switch_pos = len(raw) // 3

    caps = {
        "cap=60": 60,
        "cap=120": 120,
        "cap=inf": 10_000_000,
    }

    results = {}

    for cap_name, cap_value in caps.items():
        print(f"\n  === {cap_name} ===")
        memory = CountMemory(
            max_contexts=cap_value,
            max_orders=6,
            smoothing=1.0,
        )

        train_end = len(raw) // 2
        context: list[int] = []
        for byte in raw[:train_end]:
            if context:
                memory.record(context, byte)
            context.append(byte)
            if len(context) > 64:
                context = context[-64:]

        windows = []
        context = []
        total_lp = 0.0
        window_lp = 0.0

        for i, byte in enumerate(raw[train_end:]):
            if context:
                lp = memory.log_prob(context, byte)
                total_lp += lp
                window_lp += lp

            context.append(byte)
            if len(context) > 64:
                context = context[-64:]

            if (i + 1) % window_bytes == 0 or i == len(raw[train_end:]) - 1:
                abs_pos = train_end + i
                dist_from_switch = abs_pos - switch_pos
                bpb = -window_lp / (window_bytes * math.log(2)) if window_lp < 0 else 0.0
                windows.append({
                    "window_start": abs_pos,
                    "dist_from_switch": dist_from_switch,
                    "bpb": bpb,
                })
                window_lp = 0.0

        avg_bpb = -total_lp / ((len(raw[train_end:]) - len(context)) * math.log(2))
        results[cap_name] = {"avg_bpb": avg_bpb, "windows": windows}

        spike = max(w["bpb"] for w in windows) - avg_bpb if windows else 0
        results[cap_name]["max_spike"] = spike
        print(f"    Avg BPB: {avg_bpb:.4f} | Max spike above avg: {spike:.4f}")

    return results


def main() -> None:
    print("=" * 70)
    print("K1: Count cap / decay at topic switch")
    print("=" * 70)

    max_contexts = int(os.environ.get("K1_MAX_CONTEXTS", 60))
    results = run_k1(max_contexts=max_contexts)

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    for name, r in results.items():
        print(f"  {name:>12s}: avg bpb={r['avg_bpb']:.4f}, max spike={r['max_spike']:.4f}")

    max_spike = max(r["max_spike"] for r in results.values())
    kill = max_spike <= 0.02

    print(f"\n  Max spike across all caps: {max_spike:.4f}")
    print(f"  Kill criterion (>0.02 spike): {'PASS' if not kill else 'KILL'}")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k1_count_cap_decay.json"

    output = {
        "test": "k1_count_cap_decay",
        "results": {
            name: {"avg_bpb": r["avg_bpb"], "max_spike": r["max_spike"]}
            for name, r in results.items()
        },
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print("\n  VERDICT: KILL — No count cap shows >0.02 bpb spike at switch.")
        print("  The decay hypothesis is dead.")
        sys.exit(1)
    else:
        print("\n  VERDICT: PASS — Decay hypothesis survives this test.")
        sys.exit(0)


if __name__ == "__main__":
    main()
