#!/usr/bin/env python3
"""K5: SSD-only kill — does SSD attention beat counting memory?

Tests whether a small SSD (Sparse Sliced Diagonal) attention model
outperforms counting memory. This tests the claim that SSD is the
primary mechanism for context modeling.

From the plan:
  - Implement a minimal SSD model (simplified from tinylab's SSD)
  - Compare against K0 memory baseline
  - Expected: SSD should beat memory by a significant margin
  - Kill criterion: If SSD is worse than memory, the SSD hypothesis is dead

Usage:
    uv run python falsification/k5_ssd_only.py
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


# ---------------------------------------------------------------------------
# Simplified SSD attention (from tinylab's ssd.py)
# ---------------------------------------------------------------------------


class SimpleSSD:
    """Minimal SSD (Sparse Sliced Diagonal) attention model.

    Implements a simplified version of the SSD mechanism:
    - Input: sequence of byte tokens
    - Attention: banded diagonal attention with KV cache
    - Uses softmax attention over a sliding window with diagonal bias

    This is a toy implementation for falsification testing.
    """

    def __init__(
        self,
        d_model: int = 32,
        n_heads: int = 2,
        window_size: int = 32,
        vocab_size: int = 256,
    ) -> None:
        self.d_model = d_model
        self.d_head = d_model // n_heads
        self.n_heads = n_heads
        self.window_size = window_size
        self.vocab_size = vocab_size

        embed_scale = math.sqrt(2.0 / vocab_size)
        self.W_embed = [
            [(hash((i, j)) % 10000 - 5000) / 10000 * embed_scale
             for j in range(d_model)]
            for i in range(vocab_size)
        ]

        scale = math.sqrt(2.0 / d_model)
        self.Wq = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale for j in range(d_model)] for i in range(d_model)]
        self.Wk = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale for j in range(d_model)] for i in range(d_model)]
        self.Wv = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale for j in range(d_model)] for i in range(d_model)]

        self.ln_gamma = [1.0] * d_model
        self.ln_beta = [0.0] * d_model

        self.k_cache: list[list[float]] = []
        self.v_cache: list[list[float]] = []

        out_scale = math.sqrt(2.0 / d_model)
        self.W_out = [
            [(hash((i, j)) % 10000 - 5000) / 10000 * out_scale
             for j in range(d_model)]
            for i in range(vocab_size)
        ]

    def _layer_norm(self, x: list[float]) -> list[float]:
        mean = sum(x) / len(x)
        var = sum((xi - mean) ** 2 for xi in x) / len(x)
        std = math.sqrt(var + 1e-6)
        return [(xi - mean) / std * self.ln_gamma[i] + self.ln_beta[i] for i, xi in enumerate(x)]

    def _matmul(self, mat: list[list[float]], vec: list[float]) -> list[float]:
        return [sum(mat[i][j] * vec[j] for j in range(len(vec))) for i in range(len(mat))]

    def _softmax(self, logits: list[float]) -> list[float]:
        max_logit = max(logits)
        exps = [math.exp(l - max_logit) for l in logits]
        total = sum(exps)
        return [e / total for e in exps]

    def _embed(self, byte: int) -> list[float]:
        """One-hot byte -> d_model embedding via lookup."""
        return list(self.W_embed[byte])

    def cache_byte(self, byte: int) -> None:
        """Cache a single byte's representation. Called during training."""
        h = self._embed(byte)
        h = self._layer_norm(h)
        q = self._matmul(self.Wq, h)
        k = self._matmul(self.Wk, h)
        v = self._matmul(self.Wv, h)
        self.k_cache.append(k)
        self.v_cache.append(v)

    def predict(self, context_len: int) -> list[float]:
        """Predict next byte from cached KV pairs (no training)."""
        if not self.k_cache:
            return [1.0 / self.vocab_size] * self.vocab_size

        # Query from last cached key
        last_k = self.k_cache[-1]
        h = self._layer_norm(last_k)
        q = self._matmul(self.Wq, h)

        start = max(0, len(self.k_cache) - self.window_size)
        out = [0.0] * self.d_model

        for i in range(start, len(self.k_cache)):
            score = sum(q[j] * self.k_cache[i][j] for j in range(len(q))) / math.sqrt(self.d_head)
            pos_diff = abs(context_len - i)
            diag_bias = -0.1 * pos_diff
            score += diag_bias

            window_logits = [
                sum(q[j] * self.k_cache[j2][j] for j in range(len(q))) / math.sqrt(self.d_head)
                - 0.1 * abs(context_len - j2)
                for j2 in range(start, len(self.k_cache))
            ]
            window_probs = self._softmax(window_logits)

            for j in range(len(q)):
                idx = i - start
                if idx < len(window_probs):
                    out[j] += window_probs[idx] * self.v_cache[i][j]

        logits = self._matmul(self.W_out, out)
        max_logit = max(logits)
        exp_sum = sum(math.exp(l - max_logit) for l in logits)
        probs = [math.exp(l - max_logit) / exp_sum for l in logits]
        return probs

    def reset(self) -> None:
        """Reset KV cache."""
        self.k_cache = []
        self.v_cache = []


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


def run_k5() -> dict:
    """Run K5: SSD-only kill test."""
    print("  Generating synthetic text...")
    raw = generate_synthetic_text(1 * 1024 * 1024)  # 1 MB for speed
    print(f"  Total text: {len(raw):,} bytes")

    train_end = len(raw) // 2
    test_data = raw[train_end:]
    test_data = test_data[:50_000]  # Cap test tokens for speed

    results = {}

    # Pure counting memory
    print("\n  === Pure Counting Memory ===")
    t0 = time.time()

    mem = CountMemory(
        max_contexts=50_000,
        max_orders=6,
        smoothing=1.0,
    )

    context: list[int] = []
    for byte in raw[:train_end]:
        if context:
            mem.record(context, byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]

    context = []
    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        if context:
            lp = mem.log_prob(context, byte)
            total_lp += lp
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
        test_tokens += 1

    elapsed = time.time() - t0
    bpb_mem = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")
    results["pure_memory"] = {"bpb": bpb_mem, "elapsed_s": elapsed}
    print(f"    BPB: {bpb_mem:.4f} | Time: {elapsed:.1f}s")

    # SSD-only (trained on a small sample, evaluated on full test)
    print("\n  === SSD-only Attention ===")
    t0 = time.time()

    ssd = SimpleSSD(
        d_model=32,
        n_heads=2,
        window_size=32,
        vocab_size=256,
    )

    # Train: cache bytes from training data (simple pass-through)
    # In a real SSD, weights would be trained; here we just cache
    # to test whether the attention mechanism itself helps
    context = []
    for byte in raw[:train_end]:
        ssd.cache_byte(byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]

    # Evaluate on test data
    ssd.reset()
    context = []
    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        probs = ssd.predict(len(context))
        p = max(probs[byte], 1e-30)
        total_lp += math.log(p)
        ssd.cache_byte(byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
        test_tokens += 1

    elapsed = time.time() - t0
    bpb_ssd = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")
    results["ssd_only"] = {"bpb": bpb_ssd, "elapsed_s": elapsed}
    print(f"    BPB: {bpb_ssd:.4f} | Time: {elapsed:.1f}s")

    return results


def main() -> None:
    print("=" * 70)
    print("K5: SSD-only kill — SSD attention vs. counting memory")
    print("=" * 70)

    results = run_k5()

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    for name, r in results.items():
        print(f"  {name:>20s}: {r['bpb']:.4f} bpb")

    bpb_mem = results["pure_memory"]["bpb"]
    bpb_ssd = results["ssd_only"]["bpb"]
    improvement = bpb_mem - bpb_ssd

    print(f"\n  Improvement (memory - SSD): {improvement:.4f} bpb")
    kill = improvement < 0.05

    print(f"  Kill criterion (<0.05 bpb improvement): {'PASS' if not kill else 'KILL'}")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k5_ssd_only.json"

    output = {
        "test": "k5_ssd_only",
        "results": {name: {"bpb": r["bpb"]} for name, r in results.items()},
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print("\n  VERDICT: KILL — SSD does not improve >0.05 bpb over memory.")
        print("  The SSD-only hypothesis is dead.")
        sys.exit(1)
    else:
        print("\n  VERDICT: PASS — SSD improves >0.05 bpb over memory.")
        sys.exit(0)


if __name__ == "__main__":
    main()
