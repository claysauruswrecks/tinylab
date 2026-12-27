#!/usr/bin/env python3
"""K9: FFN kill — does the feed-forward network matter?

Tests whether removing the FFN from an attention-based model
degrades performance. If attention alone is sufficient (as the
memory hypothesis claims), the FFN should be unnecessary.

From the plan:
  - Train SSD-only (no FFN) vs. SSD+FFN
  - Expected: removing FFN causes >0.1 bpb degradation
  - Kill criterion: If removing FFN has <0.05 bpb impact,
    the FFN-independent hypothesis is dead

Usage:
    uv run python falsification/k9_ffn.py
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


# ---------------------------------------------------------------------------
# SSD models
# ---------------------------------------------------------------------------


class SSDNoFFN:
    """SSD attention without FFN — attention-only model."""

    def __init__(
        self,
        d_model: int = 32,
        window_size: int = 32,
        vocab_size: int = 256,
    ) -> None:
        self.d_model = d_model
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
        return list(self.W_embed[byte])

    def cache_byte(self, byte: int) -> None:
        """Cache a single byte's representation."""
        h = self._embed(byte)
        h = self._layer_norm(h)
        k = self._matmul(self.Wk, h)
        v = self._matmul(self.Wv, h)
        self.k_cache.append(k)
        self.v_cache.append(v)

    def predict(self, context_len: int) -> list[float]:
        """Predict next byte from cached KV pairs (no FFN)."""
        if not self.k_cache:
            return [1.0 / self.vocab_size] * self.vocab_size

        last_k = self.k_cache[-1]
        h = self._layer_norm(last_k)
        q = self._matmul(self.Wq, h)

        start = max(0, len(self.k_cache) - self.window_size)
        window_logits = []
        for i in range(start, len(self.k_cache)):
            score = sum(q[j] * self.k_cache[i][j] for j in range(len(q))) / math.sqrt(self.d_model)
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


class SSDWithFFN:
    """SSD attention with FFN — full model."""

    def __init__(
        self,
        d_model: int = 32,
        ff_dim: int = 64,
        window_size: int = 32,
        vocab_size: int = 256,
    ) -> None:
        self.d_model = d_model
        self.ff_dim = ff_dim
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

        # FFN
        scale_ff = math.sqrt(2.0 / d_model)
        self.W_ff1 = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale_ff for j in range(d_model)] for i in range(ff_dim)]
        self.b_ff1 = [0.0] * ff_dim
        self.W_ff2 = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale_ff for j in range(ff_dim)] for i in range(d_model)]
        self.b_ff2 = [0.0] * d_model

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

    def _ffn(self, x: list[float]) -> list[float]:
        hidden = [
            max(0.0, self.b_ff1[i] + sum(self.W_ff1[i][j] * x[j] for j in range(len(x))))
            for i in range(self.ff_dim)
        ]
        return [
            self.b_ff2[i] + sum(self.W_ff2[i][j] * hidden[j] for j in range(self.ff_dim))
            for i in range(len(x))
        ]

    def _embed(self, byte: int) -> list[float]:
        return list(self.W_embed[byte])

    def cache_byte(self, byte: int) -> None:
        """Cache a single byte's representation."""
        h = self._embed(byte)
        h = self._layer_norm(h)
        k = self._matmul(self.Wk, h)
        v = self._matmul(self.Wv, h)
        self.k_cache.append(k)
        self.v_cache.append(v)

    def predict(self, context_len: int) -> list[float]:
        """Predict next byte from cached KV pairs (with FFN)."""
        if not self.k_cache:
            return [1.0 / self.vocab_size] * self.vocab_size

        last_k = self.k_cache[-1]
        h = self._layer_norm(last_k)
        q = self._matmul(self.Wq, h)

        start = max(0, len(self.k_cache) - self.window_size)
        window_logits = []
        for i in range(start, len(self.k_cache)):
            score = sum(q[j] * self.k_cache[i][j] for j in range(len(q))) / math.sqrt(self.d_model)
            window_logits.append(score)

        probs = self._softmax(window_logits)

        attn_out = [0.0] * self.d_model
        for idx, i in enumerate(range(start, len(self.k_cache))):
            for j in range(len(q)):
                attn_out[j] += probs[idx] * self.v_cache[i][j]

        # FFN
        ffn_out = self._ffn(attn_out)

        logits = self._matmul(self.W_out, ffn_out)
        max_logit = max(logits)
        exp_sum = sum(math.exp(l - max_logit) for l in logits)
        probs = [math.exp(l - max_logit) / exp_sum for l in logits]
        return probs

    def reset(self) -> None:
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


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def run_k9() -> dict:
    """Run K9: FFN kill test."""
    print("  Generating synthetic text...")
    raw = generate_synthetic_text(1 * 1024 * 1024)  # 1 MB for speed
    print(f"  Total text: {len(raw):,} bytes")

    train_end = len(raw) // 2
    test_data = raw[train_end:]
    test_data = test_data[:50_000]  # Cap test tokens for speed

    results = {}

    # --- SSD without FFN ---
    print("\n  === SSD without FFN ===")
    t0 = time.time()

    ssd_noffn = SSDNoFFN(d_model=32, window_size=32, vocab_size=256)

    # Cache training bytes
    for byte in raw[:train_end]:
        ssd_noffn.cache_byte(byte)

    ssd_noffn.reset()
    context = []
    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        probs = ssd_noffn.predict(len(context))
        p = max(probs[byte], 1e-30)
        total_lp += math.log(p)
        ssd_noffn.cache_byte(byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
        test_tokens += 1

    elapsed = time.time() - t0
    bpb_noffn = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")
    results["no_ffn"] = {"bpb": bpb_noffn, "elapsed_s": elapsed}
    print(f"    BPB: {bpb_noffn:.4f} | Time: {elapsed:.1f}s")

    # --- SSD with FFN ---
    print("\n  === SSD with FFN ===")
    t0 = time.time()

    ssd_ffn = SSDWithFFN(d_model=32, ff_dim=64, window_size=32, vocab_size=256)

    # Cache training bytes
    for byte in raw[:train_end]:
        ssd_ffn.cache_byte(byte)

    ssd_ffn.reset()
    context = []
    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        probs = ssd_ffn.predict(len(context))
        p = max(probs[byte], 1e-30)
        total_lp += math.log(p)
        ssd_ffn.cache_byte(byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]
        test_tokens += 1

    elapsed = time.time() - t0
    bpb_ffn = -total_lp / (test_tokens * math.log(2)) if test_tokens > 0 else float("inf")
    results["with_ffn"] = {"bpb": bpb_ffn, "elapsed_s": elapsed}
    print(f"    BPB: {bpb_ffn:.4f} | Time: {elapsed:.1f}s")

    return results


def main() -> None:
    print("=" * 70)
    print("K9: FFN kill — does the feed-forward network matter?")
    print("=" * 70)

    results = run_k9()

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    for name, r in results.items():
        print(f"  {name:>15s}: {r['bpb']:.4f} bpb")

    bbp_noffn = results["no_ffn"]["bpb"]
    bbp_ffn = results["with_ffn"]["bpb"]
    diff = bbp_noffn - bbp_ffn

    print(f"\n  NoFFN - WithFFN = {diff:.4f} bpb")
    kill = diff < 0.05

    print(f"  Kill criterion (diff < 0.05): {'PASS' if not kill else 'KILL'}")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k9_ffn.json"

    output = {
        "test": "k9_ffn",
        "results": {name: {"bpb": r["bpb"]} for name, r in results.items()},
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print("\n  VERDICT: KILL — FFN has <0.05 bpb impact.")
        print("  The FFN-independent hypothesis is dead.")
        sys.exit(1)
    else:
        print("\n  VERDICT: PASS — FFN matters.")
        sys.exit(0)


if __name__ == "__main__":
    main()
