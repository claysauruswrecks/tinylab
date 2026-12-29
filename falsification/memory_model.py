"""Shared fast memory model — character-level counting memory.

Used by all falsification tests K0-K10. Fixed per the 2026-12-27
falsification audit:

- Eviction is batched and O(n log batch) amortized. The original
  _evict scanned the whole table on EVERY insertion once full — at
  500K contexts that is unusable (the audit's scale requirement).
- predict() uses cached per-slot totals instead of re-summing each
  slot's counts on every call (~2x faster log_prob).
- New `count_cap` parameter: true per-slot count halving. The old K1
  passed its "cap" as max_contexts (table size), so it never tested
  count decay at all. With count_cap=C, a context slot whose total
  count reaches C has all its counts halved (zeros purged), bounding
  the evidence horizon and letting the memory adapt to new topics.
- Order-0 global stats are cached flat and updated incrementally.

Includes reference implementations extracted from research archive:
- CountMemory: Bounded context-mixing memory (original)
- HashNGramBaseline: Exact 64-bit hashed n-gram model (from hash_ngram_calibration.py)
"""

from __future__ import annotations

import heapq
import math
from collections import defaultdict
from typing import List

import numpy as np


class CountMemory:
    """Character-level context-mixing memory with bounded count tables.

    Tracks byte frequencies per context (up to order 6).

    Args:
        max_contexts: Maximum distinct contexts per order. Enforced in
            batches: when the table reaches the cap, the
            ``evict_batch`` least-frequent contexts are dropped in one
            scan, so the table oscillates in
            [max_contexts - evict_batch, max_contexts].
        max_orders: Maximum context order (0-6).
        smoothing: Additive smoothing for unseen contexts.
        count_cap: Per-slot count-halving cap (K1). When a slot's total
            count reaches this value, every count in the slot is halved
            (integer division; zero counts purged; empty slots removed).
            None (default) = no decay, counts grow forever.
        evict_batch: Override for the eviction batch size. Default
            max(1, min(max_contexts // 10, 50_000)).
    """

    def __init__(
        self,
        max_contexts: int = 50000,
        max_orders: int = 6,
        smoothing: float = 1.0,
        count_cap: int | None = None,
        evict_batch: int | None = None,
    ) -> None:
        self.max_contexts = max_contexts
        self.max_orders = max_orders
        self.smoothing = smoothing
        self.count_cap = count_cap
        self.evict_batch = evict_batch or max(1, min(max_contexts // 10, 50_000))
        # counts[order] = {context_key: {byte: count}}
        self.counts: list[dict[str, dict[int, int]]] = [
            defaultdict(lambda: defaultdict(int)) for _ in range(max_orders + 1)
        ]
        # totals[order] = {context_key: slot_total} — cached, kept in sync
        # with counts so predict() never re-sums a slot.
        self.totals: list[dict[str, int]] = [dict() for _ in range(max_orders + 1)]
        self.vocab: set[int] = set()
        # Cached order-0 (global unigram) stats, flat and incremental.
        self.order0_counts = [0] * 256
        self.order0_total = 0
        # Total contexts dropped by _evict since construction (K1 logs this
        # per window: eviction at max_contexts is itself a forgetting
        # mechanism and confounds the count-cap arms, plan §5 K1).
        self.evict_count = 0

    def _context_key(self, ctx: list[int]) -> str:
        return bytes(ctx).decode("latin-1", errors="replace")

    def _evict(self, order: int) -> None:
        """Batch-evict the evict_batch least-frequent contexts of one order.

        One O(n log batch) scan per evict_batch insertions instead of an
        O(n) scan per insertion.
        """
        counts = self.counts[order]
        if len(counts) < 2:
            return
        totals = self.totals[order]
        batch = min(self.evict_batch, len(counts) - 1)
        victims = heapq.nsmallest(batch, counts.keys(), key=totals.get)
        for key in victims:
            del counts[key]
            totals.pop(key, None)
        self.evict_count += len(victims)

    def _halve_slot(self, order: int, key: str) -> None:
        """Per-slot count halving (K1 decay). Slot total reached count_cap."""
        bc = self.counts[order][key]
        for b in list(bc):
            bc[b] //= 2
        for b in [b for b, c in bc.items() if c <= 0]:
            del bc[b]
        new_total = sum(bc.values())
        if new_total == 0:
            del self.counts[order][key]
            self.totals[order].pop(key, None)
        else:
            self.totals[order][key] = new_total

    def record(self, context: list[int], byte: int) -> None:
        """Record that 'byte' followed 'context' at all orders."""
        self.vocab.add(byte)
        if byte < 256:
            self.order0_counts[byte] += 1
            self.order0_total += 1
        for order in range(self.max_orders + 1):
            ctx = context[-order:] if order > 0 else []
            key = self._context_key(ctx) if ctx else ""
            if len(self.counts[order]) >= self.max_contexts:
                self._evict(order)
            bc = self.counts[order][key]
            bc[byte] = bc.get(byte, 0) + 1
            new_total = self.totals[order].get(key, 0) + 1
            self.totals[order][key] = new_total
            if self.count_cap is not None and new_total >= self.count_cap:
                self._halve_slot(order, key)

    def predict(self, context: list[int]) -> list[float]:
        """Predict next byte probabilities using exponential order mixing.

        Semantics identical to the original implementation (same weights,
        same smoothing, same uniform-prior-then-normalize step); only the
        slot totals and order-0 stats are cached instead of re-computed.
        """
        vocab_size = 256
        s = self.smoothing
        denom = vocab_size * s
        probs = [0.0] * vocab_size

        for order in range(min(len(context), self.max_orders), -1, -1):
            weight = 2.0 ** (order - self.max_orders)
            if order == 0:
                # Zeroth order: cached global frequency
                d0 = self.order0_total + denom
                for bv in self.vocab:
                    probs[bv] += weight * (self.order0_counts[bv] + s) / d0
            else:
                key = self._context_key(context[-order:])
                ctx_counts = self.counts[order].get(key)
                if not ctx_counts:
                    continue
                ctx_total = self.totals[order].get(key, 0)
                if ctx_total <= 0:
                    continue
                d = ctx_total + denom
                for bv, cnt in ctx_counts.items():
                    probs[bv] += weight * (cnt + s) / d

        # Add uniform prior for unseen bytes, then normalize (one pass).
        prior = s / vocab_size
        total = 0.0
        for i in range(vocab_size):
            p = probs[i]
            if p == 0.0:
                probs[i] = prior
                total += prior
            else:
                total += p
        if total > 0:
            inv = 1.0 / total
            return [p * inv for p in probs]
        return probs

    def log_prob(self, context: list[int], byte: int) -> float:
        """Get log probability of 'byte' given 'context'."""
        probs = self.predict(context)
        p = max(probs[byte], 1e-30)
        return math.log(p)

    def table_sizes(self) -> list[int]:
        """Distinct contexts per order (diagnostics)."""
        return [len(c) for c in self.counts]


class HashNGramBaseline:
    """Pure byte n-gram model with exact 64-bit hashed counts.

    Ground truth baseline for counting memory tests (K0, K1, K2).
    Uses murmur3-style finalizer for context hashing and adaptive count mixing.

    Args:
        order: Maximum context order (default 5)
        prime1: First hash prime (murmur3 constant)
        prime2: Second hash prime (murmur3 constant)
    """

    def __init__(
        self,
        order: int = 5,
        prime1: int = 0x9E3779B97F4A7C15,
        prime2: int = 0xC2B2AE3D27D4EB4F,
    ) -> None:
        self.order = order
        self.P1 = np.uint64(prime1)
        self.P2 = np.uint64(prime2)
        self.tables: List[tuple] = []  # [(keys, counts, ctx_keys, ctx_counts), ...]
        self.mem_bytes = 0

    def ctx_hash(self, arr: np.ndarray, t: np.ndarray, o: int) -> np.ndarray:
        """Compute context hash for order-o context.

        Args:
            arr: Byte array
            t: Indices into arr
            o: Context order

        Returns:
            Hash values for each context
        """
        # murmur3-style finalizer: all arithmetic is mod 2^64 — wraparound
        # is the intended mixing, not an error. The scalar seed product is
        # computed in Python and masked explicitly so numpy never raises an
        # overflow warning (array ops below wrap silently per numpy integer
        # semantics, which is also intended).
        seed = np.uint64(((o + 1) * int(self.P2)) & 0xFFFFFFFFFFFFFFFF)
        h = np.full(t.shape, seed, dtype=np.uint64)
        for j in range(1, o + 1):
            h = (h ^ arr[t - j].astype(np.uint64)) * self.P1
        return h

    def pair_hash(self, h: np.ndarray, nxt: np.ndarray) -> np.ndarray:
        """Combine context hash with next byte."""
        return (h ^ (nxt.astype(np.uint64) + np.uint64(1)) * self.P2) * self.P1

    def fit(self, data: np.ndarray) -> None:
        """Build count tables from training data.

        Args:
            data: Training bytes (uint8 array)
        """
        idx = np.arange(self.order, len(data))
        self.tables = []

        for o in range(self.order + 1):
            h = self.ctx_hash(data, idx, o)

            # Count (context, next_byte) pairs
            kp, cp = np.unique(self.pair_hash(h, data[idx]), return_counts=True)

            # Count context occurrences
            kc, cc = np.unique(h, return_counts=True)

            self.tables.append((kp, cp, kc, cc))

        # Calculate memory usage
        self.mem_bytes = sum(
            a.nbytes + b.nbytes + c.nbytes + d.nbytes
            for a, b, c, d in self.tables
        )

    def look(self, keys: np.ndarray, vals: np.ndarray, q: np.ndarray) -> np.ndarray:
        """Look up values for queries in sorted array."""
        i = np.searchsorted(keys, q)
        i = np.minimum(i, len(keys) - 1)
        return np.where(keys[i] == q, vals[i], 0).astype(np.float64)

    def predict(self, context: np.ndarray, temperature: float = 1.0) -> np.ndarray:
        """Predict next byte distribution.

        Args:
            context: Last 'order' bytes
            temperature: Sampling temperature

        Returns:
            Probability distribution over 256 bytes
        """
        buf = np.concatenate([context[-self.order:], np.zeros(1, np.uint8)]).astype(np.uint8)
        p = np.full(256, 1 / 256)

        for o, (kp, cp, kc, cc) in enumerate(self.tables):
            h = self.ctx_hash(buf, np.array([len(buf) - 1]), o)[0]
            n = self.look(kc, cc, np.array([h]))[0]

            if n == 0:
                continue

            nxt = np.arange(256, dtype=np.uint8)
            c = self.look(kp, cp, self.pair_hash(np.full(256, h, dtype=np.uint64), nxt))

            # Adaptive mixing: weight by context frequency
            w = n / (n + 2.0)
            p = (1 - w) * p + w * (c + 0.01) / (n + 0.01 * 256)

        # Apply temperature
        p = p ** (1 / temperature)
        return p / p.sum()

    def log_prob(self, context: np.ndarray, byte: int) -> float:
        """Get log probability of 'byte' given 'context'."""
        probs = self.predict(context)
        return math.log(max(probs[byte], 1e-30))

    def memory_mb(self) -> float:
        """Get memory usage in megabytes."""
        return self.mem_bytes / (1024 * 1024)