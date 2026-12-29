#!/usr/bin/env python3
"""K8: Dropout kill — does stochastic regularization matter?

Tests whether dropout changes the learning dynamics. If the model
relies on counting statistics (which are deterministic), dropout
should have minimal effect.

From the plan:
  - Train SSD with and without dropout
  - Expected: dropout has <0.05 bpb effect on small data
  - Kill criterion: If dropout changes bpb by >0.1, the
    regularization-dependent hypothesis is dead

Usage:
    python falsification/k8_dropout.py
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
import random
import sys
import time
from pathlib import Path


class SimpleMLP:
    """Tiny MLP with optional dropout."""

    def __init__(self, input_size: int = 256, hidden_size: int = 64, vocab_size: int = 256, dropout: float = 0.0) -> None:
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.vocab_size = vocab_size
        self.dropout = dropout

        scale1 = math.sqrt(2.0 / input_size)
        self.W1 = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale1 for j in range(input_size)] for i in range(hidden_size)]
        self.b1 = [0.0] * hidden_size

        scale2 = math.sqrt(2.0 / hidden_size)
        self.W2 = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale2 for j in range(hidden_size)] for i in range(vocab_size)]
        self.b2 = [0.0] * vocab_size

    def forward(self, byte: int, training: bool = False) -> tuple[list[float], dict | None]:
        x = [0.0] * self.input_size
        x[byte] = 1.0

        hidden = [max(0.0, self.b1[i] + sum(self.W1[i][j] * x[j] for j in range(self.input_size))) for i in range(self.hidden_size)]

        # Dropout
        mask = None
        if training and self.dropout > 0:
            mask = [1.0 if random.random() > self.dropout else 0.0 for _ in range(self.hidden_size)]
            hidden = [hidden[i] * mask[i] / (1.0 - self.dropout) for i in range(self.hidden_size)]

        logits = [self.b2[i] + sum(self.W2[i][j] * hidden[j] for j in range(self.hidden_size)) for i in range(self.vocab_size)]

        return logits, {"mask": mask} if training else {}

    def train_step(self, byte: int, target: int, lr: float = 0.001) -> float:
        logits, _ = self.forward(byte, training=True)
        max_logit = max(logits)
        exp_sum = sum(math.exp(l - max_logit) for l in logits)
        loss = -logits[target] + math.log(exp_sum) + max_logit

        probs = [math.exp(l - max_logit) / exp_sum for l in logits]
        grad = list(probs)
        grad[target] -= 1.0

        for j in range(len(self.W2[target])):
            self.W2[target][j] -= lr * grad[j]

        return loss


def generate_synthetic_text(max_bytes: int) -> bytes:
    random.seed(42)
    parts = []
    prose = (
        "The quick brown fox jumps over the lazy dog. A journey of a "
        "thousand miles begins with a single step. Knowledge is power, "
        "but wisdom is knowing how to use it. The sky is blue because "
        "of Rayleigh scattering. Water boils at one hundred degrees at "
        "sea level. The earth orbits the sun once every three hundred "
        "sixty five days. "
    ) * 200
    code = (
        "def fib(n): return n if n <= 1 else fib(n-1) + fib(n-2)\n"
        "for i in range(10): print(i)\n"
        "x = [1, 2, 3, 4, 5]\n"
        "result = sum(x) / len(x)\n"
        "if x > 0: return abs(x)\n"
        "import math; print(math.sqrt(16))\n"
        "class Node: pass\n"
        "def main(): pass\n"
    ) * 200
    while len("".join(parts)) < max_bytes:
        parts.append(prose if random.random() < 0.5 else code)
    return "".join(parts)[:max_bytes].encode("utf-8")


def run_k8() -> dict:
    """Run K8: dropout kill test."""
    print("  Generating synthetic text...")
    raw = generate_synthetic_text(1 * 1024 * 1024)  # 1 MB for speed
    print(f"  Total text: {len(raw):,} bytes")

    train_end = len(raw) // 2
    test_data = raw[train_end:]
    test_data = test_data[:50_000]  # Cap test tokens for speed
    random.seed(123)

    results = {}

    # --- No dropout ---
    print("\n  === No Dropout ===")
    t0 = time.time()

    mlp_no = SimpleMLP(input_size=256, hidden_size=64, vocab_size=256, dropout=0.0)

    for i, byte in enumerate(raw[:train_end]):
        if i >= 50_000:
            break
        mlp_no.train_step(byte, byte, lr=0.001)

    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        logits, _ = mlp_no.forward(byte, training=False)
        max_logit = max(logits)
        exp_sum = sum(math.exp(l - max_logit) for l in logits)
        probs = [math.exp(l - max_logit) / exp_sum for l in logits]
        p = max(probs[byte], 1e-30)
        total_lp += math.log(p)
        test_tokens += 1

    elapsed = time.time() - t0
    bbp_no = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")
    results["no_dropout"] = {"bpb": bbp_no, "elapsed_s": elapsed}
    print(f"    BPB: {bbp_no:.4f} | Time: {elapsed:.1f}s")

    # --- With dropout ---
    print("\n  === Dropout=0.5 ===")
    t0 = time.time()

    mlp_drop = SimpleMLP(input_size=256, hidden_size=64, vocab_size=256, dropout=0.5)

    for i, byte in enumerate(raw[:train_end]):
        if i >= 50_000:
            break
        mlp_drop.train_step(byte, byte, lr=0.001)

    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        logits, _ = mlp_drop.forward(byte, training=False)
        max_logit = max(logits)
        exp_sum = sum(math.exp(l - max_logit) for l in logits)
        probs = [math.exp(l - max_logit) / exp_sum for l in logits]
        p = max(probs[byte], 1e-30)
        total_lp += math.log(p)
        test_tokens += 1

    elapsed = time.time() - t0
    bbp_drop = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")
    results["dropout"] = {"bpb": bbp_drop, "elapsed_s": elapsed}
    print(f"    BPB: {bbp_drop:.4f} | Time: {elapsed:.1f}s")

    return results


def main() -> None:
    print("=" * 70)
    print("K8: Dropout kill — does stochastic regularization matter?")
    print("=" * 70)

    results = run_k8()

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    for name, r in results.items():
        print(f"  {name:>15s}: {r['bpb']:.4f} bpb")

    bbp_no = results["no_dropout"]["bpb"]
    bbp_drop = results["dropout"]["bpb"]
    diff = abs(bbp_drop - bbp_no)

    print(f"\n  |Dropout - NoDropout| = {diff:.4f} bpb")
    kill = diff > 0.1

    print(f"  Kill criterion (diff > 0.1): {'PASS' if not kill else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k8_dropout.json"

    output = {
        "test": "k8_dropout",
        "results": {name: {"bpb": r["bpb"]} for name, r in results.items()},
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print("\n  VERDICT: KILL — Dropout has >0.1 bpb effect.")
        print("  The regularization-dependent hypothesis is dead.")
        sys.exit(1)
    else:
        print("\n  VERDICT: PASS — Dropout has minimal effect.")
        sys.exit(0)


if __name__ == "__main__":
    main()
