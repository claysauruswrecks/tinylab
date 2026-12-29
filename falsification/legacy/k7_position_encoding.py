#!/usr/bin/env python3
"""K7: Position encoding kill — does positional information matter?

Tests whether removing positional encoding degrades performance.
If attention works without explicit position encoding (as the plan
claims), then position should not matter much.

From the plan:
  - Train SSD with and without positional encoding
  - Expected: removing position encoding causes >0.1 bpb degradation
  - Kill criterion: If removing position encoding has <0.05 bpb impact,
    the position-independent attention hypothesis is dead

Usage:
    uv run python falsification/k7_position_encoding.py
"""

from __future__ import annotations


# Set threading BEFORE importing torch
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import json
import math
import random
import sys
import time
from pathlib import Path

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ---------------------------------------------------------------------------
# SSD with optional position encoding
# ---------------------------------------------------------------------------


class SSDWithPosition:
    """SSD attention with optional sinusoidal position encoding."""

    def __init__(
        self,
        d_model: int = 32,
        window_size: int = 32,
        vocab_size: int = 256,
        use_position: bool = True,
    ) -> None:
        self.d_model = d_model
        self.window_size = window_size
        self.vocab_size = vocab_size
        self.use_position = use_position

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
        self.pos_cache: list[int] = []

        out_scale = math.sqrt(2.0 / d_model)
        self.W_out = [
            [(hash((i, j)) % 10000 - 5000) / 10000 * out_scale
             for j in range(d_model)]
            for i in range(vocab_size)
        ]

    def _sinusoidal_pos(self, pos: int, d_model: int) -> list[float]:
        """Sinusoidal position encoding."""
        encoding = [0.0] * d_model
        for i in range(0, d_model, 2):
            encoding[i] = math.sin(pos / (10000 ** (i / d_model)))
            if i + 1 < d_model:
                encoding[i + 1] = math.cos(pos / (10000 ** ((i + 1) / d_model)))
        return encoding

    def _add_pos(self, vec: list[float], pos: int) -> list[float]:
        """Add position encoding to a vector."""
        if not self.use_position:
            return vec
        pe = self._sinusoidal_pos(pos, len(vec))
        return [vec[i] + pe[i] for i in range(len(vec))]

    def _matmul(self, mat: list[list[float]], vec: list[float]) -> list[float]:
        return [sum(mat[i][j] * vec[j] for j in range(len(vec))) for i in range(len(mat))]

    def _layer_norm(self, x: list[float]) -> list[float]:
        mean = sum(x) / len(x)
        var = sum((xi - mean) ** 2 for xi in x) / len(x)
        std = math.sqrt(var + 1e-6)
        return [(xi - mean) / std * self.ln_gamma[i] + self.ln_beta[i] for i, xi in enumerate(x)]

    def _softmax(self, logits: list[float]) -> list[float]:
        max_logit = max(logits)
        exps = [math.exp(l - max_logit) for l in logits]
        total = sum(exps)
        return [e / total for e in exps]

    def _embed(self, byte: int, pos: int) -> list[float]:
        h = list(self.W_embed[byte])
        h = self._layer_norm(h)
        h = self._add_pos(h, pos)
        return h

    def cache_byte(self, byte: int, pos: int) -> None:
        """Cache a single byte's representation."""
        h = self._embed(byte, pos)
        k = self._matmul(self.Wk, h)
        v = self._matmul(self.Wv, h)
        self.k_cache.append(k)
        self.v_cache.append(v)
        self.pos_cache.append(pos)

    def predict(self, context_len: int) -> list[float]:
        """Predict next byte from cached KV pairs."""
        if not self.k_cache:
            return [1.0 / self.vocab_size] * self.vocab_size

        last_k = self.k_cache[-1]
        h = self._layer_norm(last_k)
        q = self._matmul(self.Wq, h)

        start = max(0, len(self.k_cache) - self.window_size)
        window_logits = []
        for i in range(start, len(self.k_cache)):
            score = sum(q[j] * self.k_cache[i][j] for j in range(len(q))) / math.sqrt(self.d_model)
            pos_diff = abs(self.pos_cache[i] - (context_len - 1))
            score += -0.05 * pos_diff
            window_logits.append(score)

        probs = self._softmax(window_logits)

        out = [0.0] * self.d_model
        for idx, i in enumerate(range(start, len(self.k_cache))):
            for j in range(len(q)):
                out[j] += probs[idx] * self.v_cache[i][j]

        logits = self._matmul(self.W_out, out)
        max_logit = max(logits)
        exp_sum = sum(math.exp(l - max_logit) for l in logits)
        probs = [math.exp(l - max_logit) / exp_sum for l in logits]
        return probs

    def reset(self) -> None:
        self.k_cache = []
        self.v_cache = []
        self.pos_cache = []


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


def run_k7() -> dict:
    """Run K7: position encoding kill test."""
    print("  Generating synthetic text...")
    raw = generate_synthetic_text(1 * 1024 * 1024)  # 1 MB for speed
    print(f"  Total text: {len(raw):,} bytes")

    train_end = len(raw) // 2
    test_data = raw[train_end:]
    test_data = test_data[:50_000]  # Cap test tokens for speed

    results = {}

    # --- SSD with position encoding ---
    print("\n  === SSD with Position Encoding ===")
    t0 = time.time()

    ssd_pos = SSDWithPosition(
        d_model=32,
        window_size=32,
        vocab_size=256,
        use_position=True,
    )

    # Cache training bytes
    for pos, byte in enumerate(raw[:train_end]):
        ssd_pos.cache_byte(byte, pos)

    ssd_pos.reset()
    context = []
    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        probs = ssd_pos.predict(len(context))
        p = max(probs[byte], 1e-30)
        total_lp += math.log(p)
        ssd_pos.cache_byte(byte, len(context))
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
        test_tokens += 1

    elapsed = time.time() - t0
    bpb_pos = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")
    results["with_position"] = {"bpb": bpb_pos, "elapsed_s": elapsed}
    print(f"    BPB: {bpb_pos:.4f} | Time: {elapsed:.1f}s")

    # --- SSD without position encoding ---
    print("\n  === SSD without Position Encoding ===")
    t0 = time.time()

    ssd_nopos = SSDWithPosition(
        d_model=32,
        window_size=32,
        vocab_size=256,
        use_position=False,
    )

    # Cache training bytes
    for pos, byte in enumerate(raw[:train_end]):
        ssd_nopos.cache_byte(byte, pos)

    ssd_nopos.reset()
    context = []
    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        probs = ssd_nopos.predict(len(context))
        p = max(probs[byte], 1e-30)
        total_lp += math.log(p)
        ssd_nopos.cache_byte(byte, len(context))
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
        test_tokens += 1

    elapsed = time.time() - t0
    bpb_nopos = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")
    results["no_position"] = {"bpb": bpb_nopos, "elapsed_s": elapsed}
    print(f"    BPB: {bpb_nopos:.4f} | Time: {elapsed:.1f}s")

    return results


def main() -> None:
    print("=" * 70)
    print("K7: Position encoding kill — does position matter?")
    print("=" * 70)

    results = run_k7()

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    for name, r in results.items():
        print(f"  {name:>25s}: {r['bpb']:.4f} bpb")

    bpb_pos = results["with_position"]["bpb"]
    bpb_nopos = results["no_position"]["bpb"]
    diff = bpb_nopos - bpb_pos

    print(f"\n  No position - With position = {diff:.4f} bpb")
    kill = diff < 0.05

    print(f"  Kill criterion (diff < 0.05): {'PASS' if not kill else 'KILL'}")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k7_position_encoding.json"

    output = {
        "test": "k7_position_encoding",
        "results": {name: {"bpb": r["bpb"]} for name, r in results.items()},
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print("\n  VERDICT: KILL — Position encoding has <0.05 bpb impact.")
        print("  The position-independent attention hypothesis is dead.")
        sys.exit(1)
    else:
        print("\n  VERDICT: PASS — Position encoding matters.")
        sys.exit(0)


if __name__ == "__main__":
    main()
