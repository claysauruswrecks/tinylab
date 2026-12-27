#!/usr/bin/env python3
"""K2: Replay vs patch encoding — equal prediction quality comparison.

From the plan (§13 H12 / V9):
  Test whether replay encoding (n-gram count table) achieves comparable
  prediction quality to patch encoding (raw context bytes) at smaller size.

Key insight: Both encodings must achieve similar bpb for the comparison
to be meaningful. We measure:
  1. bpb achieved by replay (count table predictions)
  2. bpb achieved by patch (context-based predictions)
  3. Storage size of each encoding

Expected: Replay ≤ 1/10 the storage of patch at similar bpb.
Kill: Replay cannot match patch quality at any reasonable size.

Usage:
    uv run python falsification/k2_replay_vs_patch.py
"""

from __future__ import annotations

import json
import math
import os
import random
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

# Set threading BEFORE importing torch
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"


# ---------------------------------------------------------------------------
# Data generation
# ---------------------------------------------------------------------------

def generate_text(size: int, seed: int = 42) -> bytes:
    """Generate synthetic text with predictable patterns."""
    random.seed(seed)
    phrases = [
        "The quick brown fox jumps over the lazy dog.",
        "In the beginning there was nothing but potential.",
        "Knowledge is power, but wisdom is knowing how to use it.",
        "The universe expands in all directions simultaneously.",
        "Time flows like water, eroding even the strongest mountains.",
        "Light bends around massive objects in spacetime.",
        "Consciousness emerges from complex neural computation.",
        "Entropy always increases in isolated systems.",
        "Evolution selects for reproductive fitness above all.",
        "Quantum mechanics governs behavior at atomic scales.",
    ]
    text = ""
    while len(text.encode("utf-8")) < size:
        text += random.choice(phrases) + " "
    return text[:size].encode("utf-8")


# ---------------------------------------------------------------------------
# Encoding schemes
# ---------------------------------------------------------------------------

class ReplayEncoding:
    """Replay encoding: n-gram count table.

    Stores counts of (context, next_byte) pairs.
    Prediction: use count ratios to estimate probabilities.
    """

    def __init__(self, order: int = 4):
        self.order = order
        self.counts: dict[Any, dict[int, int]] = defaultdict(lambda: defaultdict(int))
        self.total_counts: dict[Any, int] = defaultdict(int)

    def fit(self, data: bytes) -> None:
        """Build count table from training data."""
        for i in range(self.order, len(data)):
            ctx = tuple(data[i - self.order : i])
            nxt = data[i]
            self.counts[ctx][nxt] += 1
            self.total_counts[ctx] += 1

    def predict(self, ctx_bytes: tuple[int, ...]) -> dict[int, float]:
        """Predict next byte distribution given context."""
        ctx = tuple(ctx_bytes[-self.order :])
        counts = self.counts.get(ctx, {})
        total = self.total_counts.get(ctx, 0)

        if total == 0:
            # Fallback to uniform
            return {b: 1.0 / 256 for b in range(256)}

        # Add-one smoothing
        probs = {}
        for b in range(256):
            probs[b] = (counts.get(b, 0) + 1) / (total + 256)
        return probs

    def storage_bytes(self) -> int:
        """Estimate storage size in bytes.

        Each entry: context hash (8 bytes) + byte count (2 bytes) = 10 bytes.
        Plus index overhead.
        """
        n_entries = sum(len(v) for v in self.counts.values())
        # Rough estimate: 10 bytes per (context, byte) pair + table overhead
        return n_entries * 10 + len(self.counts) * 8

    def evaluate(self, data: bytes) -> tuple[float, int]:
        """Evaluate bpb on held-out data.

        Returns:
            (bpb, n_tokens)
        """
        total_log_prob = 0.0
        n_tokens = 0

        for i in range(self.order, len(data)):
            ctx = tuple(data[i - self.order : i])
            nxt = data[i]
            probs = self.predict(ctx)
            p = probs.get(nxt, 1e-10)
            total_log_prob += math.log(max(p, 1e-30))
            n_tokens += 1

        bpb = -total_log_prob / (n_tokens * math.log(2)) if n_tokens > 0 else float("inf")
        return bpb, n_tokens


class PatchEncoding:
    """Patch encoding: store raw context bytes.

    For each position, store the last N bytes as the "patch".
    Prediction: find matching patches in training data, use empirical distribution.
    """

    def __init__(self, context_len: int = 64):
        self.context_len = context_len
        self.patches: list[tuple[tuple[int, ...], int]] = []  # (context, next_byte)
        self.lookup: dict[tuple[int, ...], list[int]] = {}  # Fast lookup: context -> [next_bytes]

    def fit(self, data: bytes) -> None:
        """Store all (context, next_byte) pairs with fast lookup."""
        for i in range(self.context_len, len(data)):
            ctx = tuple(data[i - self.context_len : i])
            nxt = data[i]
            self.patches.append((ctx, nxt))
            # Build fast lookup table
            if ctx not in self.lookup:
                self.lookup[ctx] = []
            self.lookup[ctx].append(nxt)

    def predict(self, ctx_bytes: tuple[int, ...]) -> dict[int, float]:
        """Predict next byte by finding matching patches."""
        ctx = tuple(ctx_bytes[-self.context_len :])

        # Fast lookup instead of scanning all patches
        matching = self.lookup.get(ctx, [])

        if not matching:
            return {b: 1.0 / 256 for b in range(256)}

        # Empirical distribution
        counts = defaultdict(int)
        for b in matching:
            counts[b] += 1

        total = len(matching)
        probs = {}
        for b in range(256):
            probs[b] = (counts.get(b, 0) + 1) / (total + 256)
        return probs

    def storage_bytes(self) -> int:
        """Storage size: context_len bytes per patch + 1 byte for next."""
        return len(self.patches) * (self.context_len + 1)

    def evaluate(self, data: bytes) -> tuple[float, int]:
        """Evaluate bpb on held-out data."""
        total_log_prob = 0.0
        n_tokens = 0

        for i in range(self.context_len, len(data)):
            ctx = tuple(data[i - self.context_len : i])
            nxt = data[i]
            probs = self.predict(ctx)
            p = probs.get(nxt, 1e-10)
            total_log_prob += math.log(max(p, 1e-30))
            n_tokens += 1

        bpb = -total_log_prob / (n_tokens * math.log(2)) if n_tokens > 0 else float("inf")
        return bpb, n_tokens


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------

def run_k2() -> dict:
    """Run K2: Replay vs patch encoding comparison.

    Returns:
        Results dict with bpb and storage for both encodings.
    """
    print("  Generating text...")
    raw = generate_text(512 * 1024)  # 512 KB for speed
    split = int(len(raw) * 0.8)
    train = raw[:split]
    test = raw[split:]

    results = {}

    # Test different orders/context lengths
    for order in [2, 4, 6]:
        print(f"\n  [Replay] Order {order}...")
        replay = ReplayEncoding(order=order)
        replay.fit(train)
        bpb_replay, n_tokens = replay.evaluate(test)
        storage_replay = replay.storage_bytes()

        print(f"    bpb = {bpb_replay:.4f}, storage = {storage_replay:,} bytes")
        results[f"replay_order_{order}"] = {
            "bpb": bpb_replay,
            "storage_bytes": storage_replay,
            "n_tokens": n_tokens,
        }

    for ctx_len in [16, 32, 64]:
        print(f"\n  [Patch] Context length {ctx_len}...")
        patch = PatchEncoding(context_len=ctx_len)
        patch.fit(train)
        bpb_patch, n_tokens = patch.evaluate(test)
        storage_patch = patch.storage_bytes()

        print(f"    bpb = {bpb_patch:.4f}, storage = {storage_patch:,} bytes")
        results[f"patch_ctx_{ctx_len}"] = {
            "bpb": bpb_patch,
            "storage_bytes": storage_patch,
            "n_tokens": n_tokens,
        }

    # Find best configurations
    best_replay = min(
        [(k, v) for k, v in results.items() if k.startswith("replay")],
        key=lambda x: x[1]["bpb"],
    )
    best_patch = min(
        [(k, v) for k, v in results.items() if k.startswith("patch")],
        key=lambda x: x[1]["bpb"],
    )

    # Compare at similar quality
    # Find patch config with bpb closest to best replay
    target_bpb = best_replay[1]["bpb"]
    closest_patch = min(
        [(k, v) for k, v in results.items() if k.startswith("patch")],
        key=lambda x: abs(x[1]["bpb"] - target_bpb),
    )

    # Calculate compression ratio
    if closest_patch[1]["bpb"] <= target_bpb * 1.05:  # Within 5% bpb
        compression_ratio = closest_patch[1]["storage_bytes"] / best_replay[1]["storage_bytes"]
    else:
        compression_ratio = float("inf")

    return {
        **results,
        "best_replay": best_replay[0],
        "best_replay_bpb": best_replay[1]["bpb"],
        "best_replay_storage": best_replay[1]["storage_bytes"],
        "best_patch": best_patch[0],
        "best_patch_bpb": best_patch[1]["bpb"],
        "best_patch_storage": best_patch[1]["storage_bytes"],
        "closest_patch_config": closest_patch[0],
        "closest_patch_bpb": closest_patch[1]["bpb"],
        "compression_ratio": compression_ratio,
    }


def main() -> None:
    print("=" * 70)
    print("K2: Replay vs patch encoding — equal prediction quality")
    print("=" * 70)

    t0 = time.time()
    results = run_k2()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Best replay:  {results['best_replay']}")
    print(f"    bpb = {results['best_replay_bpb']:.4f}")
    print(f"    storage = {results['best_replay_storage']:,} bytes")
    print(f"  Best patch:   {results['best_patch']}")
    print(f"    bpb = {results['best_patch_bpb']:.4f}")
    print(f"    storage = {results['best_patch_storage']:,} bytes")
    print(f"  Closest patch to replay quality: {results['closest_patch_config']}")
    print(f"    bpb = {results['closest_patch_bpb']:.4f}")
    print(f"  Compression ratio (patch/replay): {results['compression_ratio']:.2f}x")
    print(f"  Time: {elapsed:.1f}s")

    # Kill criterion: Replay cannot match patch quality at any reasonable size
    # If compression ratio < 10x, replay wins (smaller storage at similar quality)
    # If compression ratio > 10x or infinite, patch wins (much better quality)
    kill = results["compression_ratio"] > 10.0

    print(f"\n  Kill criterion (compression >10x): {'PASS' if not kill else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k2_replay_vs_patch.json"

    output = {
        "test": "k2_replay_vs_patch",
        "description": "Replay vs patch encoding — equal prediction quality",
        "best_replay": results["best_replay"],
        "best_replay_bpb": results["best_replay_bpb"],
        "best_replay_storage": results["best_replay_storage"],
        "best_patch": results["best_patch"],
        "best_patch_bpb": results["best_patch_bpb"],
        "best_patch_storage": results["best_patch_storage"],
        "closest_patch_config": results["closest_patch_config"],
        "closest_patch_bpb": results["closest_patch_bpb"],
        "compression_ratio": results["compression_ratio"],
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — Patch achieves much better quality ({results['compression_ratio']:.1f}x storage).")
        print("  Replay encoding does not provide sufficient compression.")
    else:
        print(f"\n  VERDICT: PASS — Replay achieves {results['compression_ratio']:.1f}x compression at similar quality.")
        print("  Count tables are more storage-efficient than raw patches.")


if __name__ == "__main__":
    main()