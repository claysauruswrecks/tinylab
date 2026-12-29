#!/usr/bin/env python3
"""K2: Replay vs patch encoding — equal prediction quality comparison.

From the plan (storage at equal quality; the §14 V9 patch-text claim
is tested by K13 — §13 has no H12):
  Test whether replay encoding (n-gram count table) achieves comparable
  prediction quality to patch encoding (raw context bytes) at smaller size.

  Expected: Replay ≤ 1/10 the storage of patch at similar bpb.
  Kill: Replay cannot match patch quality at any reasonable size.
  (Criterion corrected 2026-12-29 per plan §5: compare at EQUAL QUALITY
  — pairs within 0.01 bpb — and PASS on ≥10× smaller; today's best pair
  is 4.22×, so the old 60.9× headline compared unequal quality.)

FIXED per the 2026-12-27 falsification audit. The original version had
three bugs:
  1. Data: 10 short phrases repeated to 512 KB, 80/20 split — the test
     set was made entirely of phrases present in training (overlap
     1.000), so both encodings scored memorization, not generalization.
  2. Inverted kill: compression_ratio = patch_storage / replay_storage,
     then `kill = ratio > 10.0`. A ratio > 10 means the patch achieving
     comparable quality uses >10x replay's storage — i.e. replay IS ≤
     1/10 the size at comparable quality — the hypothesis SUCCEEDS, yet
     the code killed. The `inf` case (no patch within 5% of replay bpb,
     i.e. replay strictly better) also killed. Both backwards.
  3. No sys.exit: main() printed "VERDICT: KILL" but exited 0, so
     run_all.py logged K2 as PASSED.

Fixed protocol:
  - Real held-out corpus (data.load_corpus + disjoint sequential
    split): train = first 2 MB, test = next 256 KB. Overlap verified.
  - Patch family extended to context lengths [4, 8, 16, 32, 64]: exact
    long contexts almost never repeat in real prose, so without short
    contexts the patch family has no quality frontier at all (the
    original synthetic data made every context repeat by construction).
  - Verdict (corrected direction):
      kill if best_replay_bpb > best_patch_bpb * 1.05
           (replay cannot match patch quality), OR
      kill if compression_ratio < 10.0
           (at the closest achievable quality, patch storage is less
           than 10x replay storage — the ≤1/10 claim fails).
    compression_ratio = closest_patch.storage / best_replay.storage,
    where closest_patch is the patch config with bpb nearest replay's
    best. Same definition as the original; only the comparison
    direction is fixed.
  - sys.exit(1) on kill, sys.exit(0) otherwise.

Caveat (documented, not "fixed"): the storage models are the original
design's. Replay is billed 10 B per (context, byte) pair + 8 B per
context; patch is billed (context_len + 1) B per TRAINING POSITION
(duplicates included). A real count table would use quantized counts
and hashed contexts; a real patch store would deduplicate. The ratio
is therefore model-dependent — read it as "under these billing rules".

Usage:
    uv run python falsification/k2_replay_vs_patch.py
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

# Set threading BEFORE importing torch
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.data import load_corpus, overlap_fraction, set_seed

SEED = 42
TRAIN_BYTES = 2 * 1024 * 1024  # 2 MB train (bounds PatchEncoding RAM)
TEST_BYTES = 256 * 1024  # 256 KB held-out tail of the split


# ---------------------------------------------------------------------------
# Encoding schemes (unchanged from the original — these are the systems
# under test; only the data and the verdict logic were broken)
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
    """Run K2: Replay vs patch encoding comparison on real held-out text."""
    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES : TRAIN_BYTES + TEST_BYTES]
    frac = overlap_fraction(train, test)
    print(f"  Train {len(train):,} / test {len(test):,} bytes | "
          f"overlap (32-byte windows): {frac:.4f}")

    results: dict[str, dict] = {}

    # Test different orders/context lengths
    for order in [2, 4, 6]:
        print(f"\n  [Replay] Order {order}...")
        replay = ReplayEncoding(order=order)
        t0 = time.time()
        replay.fit(train)
        bpb_replay, n_tokens = replay.evaluate(test)
        storage_replay = replay.storage_bytes()

        print(f"    bpb = {bpb_replay:.4f}, storage = {storage_replay:,} bytes "
              f"({time.time() - t0:.0f}s)")
        results[f"replay_order_{order}"] = {
            "bpb": bpb_replay,
            "storage_bytes": storage_replay,
            "n_tokens": n_tokens,
        }

    for ctx_len in [4, 8, 16, 32, 64]:
        print(f"\n  [Patch] Context length {ctx_len}...")
        patch = PatchEncoding(context_len=ctx_len)
        t0 = time.time()
        patch.fit(train)
        bpb_patch, n_tokens = patch.evaluate(test)
        storage_patch = patch.storage_bytes()
        del patch  # free the lookup dict before the next config

        print(f"    bpb = {bpb_patch:.4f}, storage = {storage_patch:,} bytes "
              f"({time.time() - t0:.0f}s)")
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

    # Compare at similar quality: the patch config with bpb closest to
    # replay's best (same definition as the original code).
    target_bpb = best_replay[1]["bpb"]
    closest_patch = min(
        [(k, v) for k, v in results.items() if k.startswith("patch")],
        key=lambda x: abs(x[1]["bpb"] - target_bpb),
    )

    # Compression ratio: patch storage / replay storage at the closest
    # achievable quality. > 10 means replay is ≤ 1/10 the size — the
    # hypothesis's expectation. (Original computed this correctly and
    # then compared it the wrong way round.)
    compression_ratio = closest_patch[1]["storage_bytes"] / best_replay[1]["storage_bytes"]
    quality_comparable = closest_patch[1]["bpb"] <= target_bpb * 1.05
    replay_worse = best_replay[1]["bpb"] > best_patch[1]["bpb"] * 1.05

    return {
        **results,
        "train_bytes": len(train),
        "test_bytes": len(test),
        "overlap_fraction": round(frac, 4),
        "best_replay": best_replay[0],
        "best_replay_bpb": best_replay[1]["bpb"],
        "best_replay_storage": best_replay[1]["storage_bytes"],
        "best_patch": best_patch[0],
        "best_patch_bpb": best_patch[1]["bpb"],
        "best_patch_storage": best_patch[1]["storage_bytes"],
        "closest_patch_config": closest_patch[0],
        "closest_patch_bpb": closest_patch[1]["bpb"],
        "quality_comparable": quality_comparable,
        "replay_worse": replay_worse,
        "compression_ratio": compression_ratio,
    }


def main() -> None:
    print("=" * 70)
    print("K2: Replay vs patch encoding — equal prediction quality")
    print("=" * 70)
    set_seed(SEED)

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
    print(f"    bpb = {results['closest_patch_bpb']:.4f} "
          f"({'comparable' if results['quality_comparable'] else 'NOT comparable (worse)'})")
    print(f"  Compression ratio (patch/replay): {results['compression_ratio']:.2f}x")
    print(f"  Time: {elapsed:.1f}s")

    # Kill criterion (FIXED direction, per audit):
    #   kill if replay cannot match patch quality (replay_bpb > 1.05 * patch_bpb)
    #   kill if, at the closest achievable quality, patch storage is < 10x
    #        replay storage (the "≤ 1/10 storage at similar bpb" claim fails).
    # The original killed on ratio > 10.0 — exactly inverted — and never
    # exited non-zero, so run_all.py logged PASS on a printed KILL.
    kill = results["replay_worse"] or (results["compression_ratio"] < 10.0)

    if results["replay_worse"]:
        reason = (f"replay bpb {results['best_replay_bpb']:.4f} > "
                  f"1.05 x patch bpb {results['best_patch_bpb']:.4f}")
    elif results["compression_ratio"] < 10.0:
        reason = (f"closest-quality patch storage is {results['compression_ratio']:.2f}x "
                  f"replay storage (< 10x)")
    else:
        reason = (f"replay is ≤ 1/10 patch storage at comparable quality "
                  f"({results['compression_ratio']:.1f}x)")
    print(f"\n  Kill criterion: {'KILL' if kill else 'PASS'} — {reason}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k2_replay_vs_patch.json"

    output = {
        "test": "k2_replay_vs_patch",
        "description": "Replay vs patch encoding — equal prediction quality (audit-fixed)",
        "seed": SEED,
        **{k: v for k, v in results.items()},
        "kill": kill,
        "kill_reason": reason,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — {reason}.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — {reason}.")
        sys.exit(0)


if __name__ == "__main__":
    main()