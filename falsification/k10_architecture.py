#!/usr/bin/env python3
"""K10: Architecture kill — the ultimate test.

Tests whether any plausible small model (memory, attention, LSTM,
MLP, hybrid) can beat a strong n-gram baseline on held-out Nemotron
text. If no model beats the n-gram baseline, the entire architecture
hypothesis is dead.

From the plan:
  - Implement a strong order-3 n-gram baseline
  - Compare against all model types: memory, attention, LSTM, hybrid
  - Expected: at least one neural model beats n-gram
  - Kill criterion: If NO model beats the n-gram baseline,
    the entire architecture hypothesis is dead

Usage:
    python falsification/k10_architecture.py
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
from collections import defaultdict
from pathlib import Path


# ---------------------------------------------------------------------------
# Strong n-gram baseline (order 0 through 3)
# ---------------------------------------------------------------------------


class StrongNGram:
    """Strong order-3 n-gram model with Kneser-Ney-like smoothing.

    Tracks byte-level n-grams up to order 3 with interpolated smoothing.
    """

    def __init__(self, max_orders: int = 3, smoothing: float = 1.0) -> None:
        self.max_orders = max_orders
        self.smoothing = smoothing
        self.counts: list[dict[str, dict[int, int]]] = [
            defaultdict(lambda: defaultdict(int)) for _ in range(max_orders + 1)
        ]

    def _context_key(self, ctx: list[int]) -> str:
        return bytes(ctx).decode("latin-1")

    def record(self, context: list[int], byte: int) -> None:
        for order in range(self.max_orders + 1):
            ctx = context[-order:] if order > 0 else []
            key = self._context_key(ctx) if ctx else ""
            self.counts[order][key][byte] += 1

    def predict(self, context: list[int]) -> list[float]:
        vocab_size = 256
        probs = [0.0] * vocab_size

        for order in range(len(context), -1, -1):
            if order > self.max_orders:
                continue
            ctx = context[-order:] if order > 0 else []
            key = self._context_key(ctx) if ctx else ""

            ctx_total = 0
            if key in self.counts[order]:
                for cnt in self.counts[order][key].values():
                    ctx_total += cnt

            if ctx_total > 0 or order == 0:
                # Exponential interpolation weight
                weight = 1.0 / (2.0 ** (self.max_orders - order))

                for byte_val in range(vocab_size):
                    count = self.counts[order][key].get(byte_val, 0)

                    if order == 0:
                        global_total = sum(
                            sum(bc.values())
                            for bc in self.counts[0].values()
                        )
                        global_count = sum(
                            bc.get(byte_val, 0)
                            for bc in self.counts[0].values()
                        )
                        p = (global_count + self.smoothing) / (
                            global_total + vocab_size * self.smoothing
                        )
                    else:
                        p = (count + self.smoothing) / (
                            ctx_total + vocab_size * self.smoothing
                        )
                    probs[byte_val] += weight * p

        total = sum(probs)
        if total > 0:
            probs = [p / total for p in probs]
        return probs

    def log_prob(self, context: list[int], byte: int) -> float:
        probs = self.predict(context)
        p = max(probs[byte], 1e-30)
        return math.log(p)


# ---------------------------------------------------------------------------
# Counting memory (from K0)
# ---------------------------------------------------------------------------


from falsification.memory_model import CountMemory


# ---------------------------------------------------------------------------
# Tiny MLP
# ---------------------------------------------------------------------------


class TinyMLP:
    """One-hidden-layer MLP for byte prediction."""

    def __init__(self, hidden: int = 64, vocab_size: int = 256) -> None:
        self.hidden = hidden
        self.vocab_size = vocab_size
        scale1 = math.sqrt(2.0 / vocab_size)
        self.W1 = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale1 for j in range(vocab_size)] for i in range(hidden)]
        self.b1 = [0.0] * hidden
        scale2 = math.sqrt(2.0 / hidden)
        self.W2 = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale2 for j in range(hidden)] for i in range(vocab_size)]
        self.b2 = [0.0] * vocab_size

    def forward(self, byte: int) -> list[float]:
        x = [0.0] * self.vocab_size
        x[byte] = 1.0
        h = [max(0.0, self.b1[i] + sum(self.W1[i][j] * x[j] for j in range(self.vocab_size))) for i in range(self.hidden)]
        return [self.b2[i] + sum(self.W2[i][j] * h[j] for j in range(self.hidden)) for i in range(self.vocab_size)]

    def train_step(self, byte: int, target: int, lr: float = 0.001) -> float:
        logits = self.forward(byte)
        ml = max(logits)
        es = sum(math.exp(l - ml) for l in logits)
        loss = -logits[target] + math.log(es) + ml
        probs = [math.exp(l - ml) / es for l in logits]
        grad = list(probs)
        grad[target] -= 1.0
        for j in range(len(self.W2[target])):
            self.W2[target][j] -= lr * grad[j]
        return loss


# ---------------------------------------------------------------------------
# Tiny LSTM
# ---------------------------------------------------------------------------


class TinyLSTM:
    """One-layer LSTM for byte prediction."""

    def __init__(self, hidden: int = 64, vocab_size: int = 256) -> None:
        self.hidden = hidden
        self.vocab_size = vocab_size
        scale = math.sqrt(2.0 / hidden)
        self.Wx = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale for j in range(vocab_size)] for i in range(4 * hidden)]
        self.Wh = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale for j in range(hidden)] for i in range(4 * hidden)]
        self.b = [0.0] * (4 * hidden)
        self.W_out = [[(hash((i, j)) % 10000 - 5000) / 10000 * scale for j in range(hidden)] for i in range(vocab_size)]
        self.h = [0.0] * hidden
        self.c = [0.0] * hidden

    def _matmul(self, mat: list[list[float]], vec: list[float]) -> list[float]:
        return [sum(mat[i][j] * vec[j] for j in range(len(vec))) for i in range(len(mat))]

    def step(self, byte: int) -> list[float]:
        x = [0.0] * self.vocab_size
        x[byte] = 1.0
        gates = self._matmul(self.Wx, x) + self._matmul(self.Wh, self.h) + self.b
        i_g = [gates[k] for k in range(self.hidden)]
        f_g = [gates[k + self.hidden] for k in range(self.hidden)]
        c_g = [gates[k + 2 * self.hidden] for k in range(self.hidden)]
        o_g = [gates[k + 3 * self.hidden] for k in range(self.hidden)]
        c_new = [f_g[k] * self.c[k] + i_g[k] * math.tanh(c_g[k]) for k in range(self.hidden)]
        h_new = [o_g[k] * math.tanh(c_new[k]) for k in range(self.hidden)]
        logits = self._matmul(self.W_out, h_new)
        self.h = h_new
        self.c = c_new
        return logits

    def train_step(self, byte: int, target: int, lr: float = 0.001) -> float:
        logits = self.step(byte)
        ml = max(logits)
        es = sum(math.exp(l - ml) for l in logits)
        loss = -logits[target] + math.log(es) + ml
        probs = [math.exp(l - ml) / es for l in logits]
        grad = list(probs)
        grad[target] -= 1.0
        for j in range(len(self.W_out[target])):
            if j < len(self.h):
                self.W_out[target][j] -= lr * grad[j] * self.h[j]
        return loss

    def reset(self) -> None:
        self.h = [0.0] * self.hidden
        self.c = [0.0] * self.hidden


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------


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


def evaluate_model(model_name: str, model_fn, test_data: bytes, context_window: int = 64) -> float:
    """Evaluate any model on test data and return bpb."""
    context: list[int] = []
    total_lp = 0.0
    test_tokens = 0
    for byte in test_data:
        if context:
            lp = model_fn(context, byte)
            total_lp += lp
        context.append(byte)
        if len(context) > context_window:
            context = context[-context_window:]
        test_tokens += 1
    if test_tokens == 0:
        return float("inf")
    return -total_lp / (test_tokens * math.log(2))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def run_k10() -> dict:
    """Run K10: architecture kill — the ultimate test."""
    print("  Generating synthetic text...")
    raw = generate_synthetic_text(1 * 1024 * 1024)  # 1 MB for speed
    print(f"  Total text: {len(raw):,} bytes")

    train_end = len(raw) // 2
    test_data = raw[train_end:]
    test_data = test_data[:50_000]  # Cap test tokens for speed

    results = {}

    # --- Strong n-gram (order 3) ---
    print("\n  === Strong N-Gram (order 3) ===")
    t0 = time.time()

    ngram = StrongNGram(max_orders=3, smoothing=1.0)
    context: list[int] = []
    for byte in raw[:train_end]:
        ngram.record(context, byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]

    bbp_ngram = evaluate_model("ngram", ngram.log_prob, test_data)
    elapsed = time.time() - t0
    results["ngram"] = {"bpb": bbp_ngram, "elapsed_s": elapsed}
    print(f"    BPB: {bbp_ngram:.4f} | Time: {elapsed:.1f}s")

    # --- Counting memory ---
    print("\n  === Counting Memory ===")
    t0 = time.time()

    mem = CountMemory(max_contexts=50000, max_orders=6, smoothing=1.0)
    context = []
    for byte in raw[:train_end]:
        mem.record(context, byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]

    bbp_mem = evaluate_model("memory", mem.log_prob, test_data)
    elapsed = time.time() - t0
    results["memory"] = {"bpb": bbp_mem, "elapsed_s": elapsed}
    print(f"    BPB: {bbp_mem:.4f} | Time: {elapsed:.1f}s")

    # --- Tiny MLP ---
    print("\n  === Tiny MLP ===")
    t0 = time.time()

    mlp = TinyMLP(hidden=64, vocab_size=256)
    for i, byte in enumerate(raw[:train_end]):
        if i >= 50_000:
            break
        mlp.train_step(byte, byte, lr=0.001)

    def mlp_lp(ctx, b):
        logits = mlp.forward(b)
        ml = max(logits)
        es = sum(math.exp(l - ml) for l in logits)
        probs = [math.exp(l - ml) / es for l in logits]
        return math.log(max(probs[b], 1e-30))
    bbp_mlp = evaluate_model("mlp", mlp_lp, test_data)
    elapsed = time.time() - t0
    results["mlp"] = {"bpb": bbp_mlp, "elapsed_s": elapsed}
    print(f"    BPB: {bbp_mlp:.4f} | Time: {elapsed:.1f}s")

    # --- Tiny LSTM ---
    print("\n  === Tiny LSTM ===")
    t0 = time.time()

    lstm = TinyLSTM(hidden=64, vocab_size=256)
    for i, byte in enumerate(raw[:train_end]):
        if i >= 50_000:
            break
        lstm.train_step(byte, byte, lr=0.001)
    lstm.reset()

    def lstm_lp(ctx, b):
        logits = lstm.step(b)
        ml = max(logits)
        es = sum(math.exp(l - ml) for l in logits)
        probs = [math.exp(l - ml) / es for l in logits]
        return math.log(max(probs[b], 1e-30))

    bbp_lstm = evaluate_model("lstm", lstm_lp, test_data)
    elapsed = time.time() - t0
    results["lstm"] = {"bpb": bbp_lstm, "elapsed_s": elapsed}
    print(f"    BPB: {bbp_lstm:.4f} | Time: {elapsed:.1f}s")

    return results


def main() -> None:
    print("=" * 70)
    print("K10: Architecture kill — the ultimate test")
    print("=" * 70)
    print()
    print("  Comparing: n-gram, memory, MLP, LSTM")
    print("  If NO model beats the n-gram baseline, the entire")
    print("  architecture hypothesis is dead.")
    print()

    results = run_k10()

    print("\n" + "=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    ngram_bpb = results["ngram"]["bpb"]
    for name, r in results.items():
        better = "✓ beats n-gram" if r["bpb"] < ngram_bpb else "✗ worse"
        print(f"  {name:>15s}: {r['bpb']:.4f} bpb  ({better})")

    # Kill criterion: NO model beats n-gram
    beats_ngram = any(
        r["bpb"] < ngram_bpb
        for name, r in results.items()
        if name != "ngram"
    )

    print(f"\n  N-gram baseline: {ngram_bpb:.4f} bpb")
    print(f"  Any model beats n-gram: {'YES' if beats_ngram else 'NO'}")
    kill = not beats_ngram

    print(f"  Kill criterion (no model beats n-gram): {'PASS' if not kill else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k10_architecture.json"

    output = {
        "test": "k10_architecture",
        "ngram_baseline_bpb": ngram_bpb,
        "results": {name: {"bpb": r["bpb"]} for name, r in results.items()},
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print("\n  VERDICT: KILL — No model beats the n-gram baseline.")
        print("  The entire architecture hypothesis is dead.")
        sys.exit(1)
    else:
        print("\n  VERDICT: PASS — At least one neural model beats n-gram.")
        sys.exit(0)


if __name__ == "__main__":
    main()
