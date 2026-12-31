#!/usr/bin/env python3
"""K2: Count-table vs raw-context storage at equal quality.

From the plan (storage at equal quality; the §14 V9 patch-text claim
is tested by K13 — §13 has no H12):

  Criterion (plan §5, corrected 2026-12-29):
  Compare ONLY at equal quality: pairs (replay arm, patch arm) with
  abs(bpb_replay - bpb_patch) <= 0.01. PASS if the storage ratio
  (patch_storage / replay_storage) at equal quality is >= 10x.
  KILL if no equal-quality pair reaches 10x. INCONCLUSIVE if no
  equal-quality pair exists at all. Never PASS by default.

  With the 2026-12-28 numbers the best equal-quality pair is order-4
  replay vs ctx-4 patch at 4.22x -> KILL. The old 60.9x headline
  compared UNEQUAL quality (best replay vs closest patch) and is void.

  Also reported (not part of the verdict):
  - lzma(preset 9) compressed sizes of both encodings + compressed ratio.
  - Replay order degradation: bpb gets worse with order (no backoff),
    so high orders are not usable; reported, not fixed here.

Deterministic test: the three "seeds" are corpus rotations
(MEMORY_ROTATIONS) — the scored text differs per rotation. Verdict
aggregates the per-rotation best equal-quality ratio by mean.

FIXED per the 2026-12-27 falsification audit (data leakage, inverted
kill, missing sys.exit) — see git history. This revision replaces the
closest-quality pairing with the plan's equal-quality pairing.

Caveat (documented, not "fixed"): the storage models are the original
design's. Replay is billed 10 B per (context, byte) pair + 8 B per
context; patch is billed (context_len + 1) B per TRAINING POSITION
(duplicates included). The lzma numbers below show what the tables
actually compress to. Read ratios as "under these billing rules" AND
"as compressed".

Usage:
    uv run python falsification/k2_replay_vs_patch.py
"""

from __future__ import annotations

import lzma
import math
import os
import struct
import sys
import time
from collections import defaultdict
from typing import Any

# Ensure the project root is on the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.data import load_corpus, overlap_fraction, set_seed
from falsification.harness import MEMORY_ROTATIONS, base_payload, finish

SEEDS = (42, 43, 44)  # nominal; deterministic test -> rotations are the seeds
TRAIN_BYTES = 2 * 1024 * 1024  # 2 MB train (bounds PatchEncoding RAM)
TEST_BYTES = 256 * 1024  # 256 KB held-out tail of the split

QUALITY_TOL = 0.01  # |bpb_replay - bpb_patch| <= this -> "equal quality" pair
RATIO_PASS = 10.0   # PASS needs patch/replay storage >= 10x at equal quality

# Memory/C test — smoke only per plan §2.3 (issue #17).
TIERS = ("smoke",)


# ---------------------------------------------------------------------------
# Encoding schemes (unchanged from the original — these are the systems
# under test; only the verdict logic changed)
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
        """Evaluate bpb on held-out data.

        Returns:
            (bpb, n_tokens)
        """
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
# Equal-quality pairing + compression (plan §5)
# ---------------------------------------------------------------------------

def equal_quality_pairs(results: dict) -> list[dict]:
    """All (replay, patch) pairs within QUALITY_TOL bpb, with storage ratios."""
    pairs = []
    for rk, rv in results.items():
        if not rk.startswith("replay"):
            continue
        for pk, pv in results.items():
            if not pk.startswith("patch"):
                continue
            diff = abs(rv["bpb"] - pv["bpb"])
            if diff <= QUALITY_TOL:
                pairs.append({
                    "replay": rk,
                    "patch": pk,
                    "bpb_replay": rv["bpb"],
                    "bpb_patch": pv["bpb"],
                    "bpb_diff": diff,
                    "storage_replay": rv["storage_bytes"],
                    "storage_patch": pv["storage_bytes"],
                    "ratio": pv["storage_bytes"] / rv["storage_bytes"],
                })
    pairs.sort(key=lambda p: -p["ratio"])
    return pairs


def lzma_compressed_sizes(replay: ReplayEncoding, patch: PatchEncoding) -> dict:
    """Serialize both encodings to byte streams and lzma(preset 9) them.

    Replay stream: per (context, next_byte) pair: ctx bytes + next byte +
    count as uint32. Patch stream: per training position: ctx bytes +
    next byte (the literal stored patches). Reported, not verdict-bearing.
    """
    out = bytearray()
    for ctx, nxt_counts in sorted(replay.counts.items(), key=lambda kv: kv[0]):
        cb = bytes(ctx)
        for nxt, cnt in sorted(nxt_counts.items()):
            out += cb
            out.append(nxt)
            out += struct.pack("<I", cnt)
    replay_raw = bytes(out)

    out2 = bytearray()
    for ctx, nxt in patch.patches:
        out2 += bytes(ctx)
        out2.append(nxt)
    patch_raw = bytes(out2)

    t0 = time.time()
    replay_c = len(lzma.compress(replay_raw, preset=9))
    patch_c = len(lzma.compress(patch_raw, preset=9))
    return {
        "replay_raw_bytes": len(replay_raw),
        "replay_lzma_bytes": replay_c,
        "patch_raw_bytes": len(patch_raw),
        "patch_lzma_bytes": patch_c,
        "lzma_ratio": patch_c / replay_c if replay_c else float("inf"),
        "lzma_seconds": time.time() - t0,
    }


def run_k2_once(corpus: bytes, label: str) -> dict:
    """Fit all arms on one corpus order; return per-arm results + pairs."""
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES : TRAIN_BYTES + TEST_BYTES]
    frac = overlap_fraction(train, test)
    print(f"\n  [{label}] train {len(train):,} / test {len(test):,} | "
          f"overlap: {frac:.4f}")

    results: dict[str, dict] = {}

    for order in [2, 4, 6]:
        t0 = time.time()
        replay = ReplayEncoding(order=order)
        replay.fit(train)
        bpb_replay, n_tokens = replay.evaluate(test)
        storage_replay = replay.storage_bytes()
        print(f"    [replay order {order}] bpb = {bpb_replay:.4f}, "
              f"storage = {storage_replay:,} B ({time.time() - t0:.0f}s)")
        results[f"replay_order_{order}"] = {
            "bpb": bpb_replay,
            "storage_bytes": storage_replay,
            "n_tokens": n_tokens,
        }
        if order == 4:
            best_replay_obj = replay  # keep for lzma

    best_patch_obj = None
    for ctx_len in [4, 8, 16, 32, 64]:
        t0 = time.time()
        patch = PatchEncoding(context_len=ctx_len)
        patch.fit(train)
        bpb_patch, n_tokens = patch.evaluate(test)
        storage_patch = patch.storage_bytes()
        print(f"    [patch ctx {ctx_len}] bpb = {bpb_patch:.4f}, "
              f"storage = {storage_patch:,} B ({time.time() - t0:.0f}s)")
        results[f"patch_ctx_{ctx_len}"] = {
            "bpb": bpb_patch,
            "storage_bytes": storage_patch,
            "n_tokens": n_tokens,
        }
        if ctx_len == 4:
            best_patch_obj = patch  # the equal-quality partner in today's numbers
        del patch  # free the lookup dict

    pairs = equal_quality_pairs(results)
    best_ratio = pairs[0]["ratio"] if pairs else None

    # lzma on the order-4 replay vs ctx-4 patch (today's decisive pair)
    lz = lzma_compressed_sizes(best_replay_obj, best_patch_obj)
    print(f"    lzma: replay {lz['replay_lzma_bytes']:,} B, "
          f"patch {lz['patch_lzma_bytes']:,} B, ratio {lz['lzma_ratio']:.2f}x "
          f"({lz['lzma_seconds']:.0f}s)")

    # Order degradation report (plan: report, don't fix)
    order_degradation = {
        f"order_{o}": results[f"replay_order_{o}"]["bpb"] for o in (2, 4, 6)
    }

    return {
        "label": label,
        "overlap_fraction": frac,
        "arms": results,
        "equal_quality_pairs": pairs,
        "best_ratio": best_ratio,
        "lzma": lz,
        "order_degradation": order_degradation,
        "train_bytes": len(train),
        "test_bytes": len(test),
    }


def main() -> None:
    # Issue #17 task 3a guard: run_all delivers the requested tier through
    # the FALSIFICATION_TIER env variable (plan section 2.2). This test
    # declares smoke only (TIERS above), so a request for any other tier
    # is not applicable: write the result with tier_status "not_applicable"
    # and exit 3 (INCONCLUSIVE), never 0 (plan section 2.3). The guard runs
    # before any corpus or training work.
    requested = [t.strip() for t in os.environ.get("FALSIFICATION_TIER", "smoke").split(",")]
    requested = [t for t in requested if t] or ["smoke"]
    if requested != ["smoke"]:
        first_long = next((t for t in requested if t != "smoke"), "smoke")
        finish(
            "k2_replay_vs_patch",
            {"test": "k2_replay_vs_patch",
             "requested_tiers": requested,
             "declared_tiers": list(TIERS)},
            "INCONCLUSIVE",
            "requested tier(s) " + ",".join(requested) + " are not declared "
            "by this test; it declares smoke only per plan section 2.3 "
            "(issue #17)",
            tier=first_long,
            tier_status="not_applicable",
        )
    print("=" * 70)
    print("K2: Count-table vs raw-context storage at equal quality")
    print("=" * 70)

    per_rotation = []
    t0 = time.time()
    for i, rotation in enumerate(MEMORY_ROTATIONS):
        set_seed(SEEDS[i])
        corpus = load_corpus(*rotation)
        per_rotation.append(run_k2_once(corpus, f"rotation {i}: {rotation}"))
    elapsed = time.time() - t0

    # Aggregate: mean of per-rotation best equal-quality ratio
    ratios = [r["best_ratio"] for r in per_rotation if r["best_ratio"] is not None]
    any_pairs = len(ratios) > 0
    mean_ratio = sum(ratios) / len(ratios) if ratios else float("nan")

    print(f"\n{'=' * 70}")
    print("AGGREGATE (3 rotations)")
    print("=" * 70)
    for r in per_rotation:
        br = "none" if r["best_ratio"] is None else f"{r['best_ratio']:.2f}x"
        npairs = len(r["equal_quality_pairs"])
        print(f"  {r['label']}: {npairs} equal-quality pairs, best ratio {br}")
    print(f"  mean best ratio: {mean_ratio:.2f}x  (PASS needs >= {RATIO_PASS}x)")

    # lzma aggregate (rotation 0's numbers are representative; all logged)
    lz0 = per_rotation[0]["lzma"]

    thresholds = {"pass_at": RATIO_PASS, "kill_below": None}
    if not any_pairs:
        verdict, reason = "INCONCLUSIVE", "no equal-quality pair exists on any rotation"
    elif mean_ratio >= RATIO_PASS:
        verdict, reason = "PASS", (
            f"mean equal-quality storage ratio {mean_ratio:.2f}x >= {RATIO_PASS}x "
            f"across {len(ratios)} rotations")
    else:
        verdict, reason = "KILL", (
            f"no equal-quality pair reaches {RATIO_PASS}x: mean best ratio "
            f"{mean_ratio:.2f}x (best pair today: order-4 replay vs ctx-4 patch)")

    # Order degradation note (plan: report)
    deg = per_rotation[0]["order_degradation"]
    print(f"\n  Order degradation (rotation 0, report only): "
          f"order2 {deg['order_2']:.4f} -> order4 {deg['order_4']:.4f} -> "
          f"order6 {deg['order_6']:.4f} bpb (no backoff; high orders unusable)")

    corpus = load_corpus(*MEMORY_ROTATIONS[0])
    payload = base_payload(
        "k2_replay_vs_patch",
        "count-table vs raw-context storage at equal quality (plan §5 criterion)",
        ["§13 storage-at-equal-quality", "V9->K13"],
        SEEDS, TRAIN_BYTES, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "corpus_rotations": [list(r) for r in MEMORY_ROTATIONS],
        "quality_tolerance": QUALITY_TOL,
        "per_rotation": per_rotation,
        "mean_best_ratio": mean_ratio,
        "n_rotations_with_pairs": len(ratios),
        "lzma_rotation0": lz0,
        "order_degradation_rotation0": deg,
        "thresholds": thresholds,
        "elapsed_s": elapsed,
    }
    finish("k2_replay_vs_patch", payload, verdict, reason)


if __name__ == "__main__":
    main()