"""Shared fast memory model — character-level counting memory.

Used by all falsification tests K0-K10. Optimized for speed:
- Iterates only over the actual vocabulary (not all 256 bytes)
- Uses string keys for contexts
- Evicts least-frequent contexts when table is full
"""

from __future__ import annotations

import math
from collections import defaultdict


class CountMemory:
    """Character-level context-mixing memory with bounded count tables.

    Tracks byte frequencies per context (up to order 6).
    Optimized for speed by iterating only over the actual vocabulary.

    Args:
        max_contexts: Maximum distinct contexts per order.
        max_orders: Maximum context order (0-6).
        smoothing: Additive smoothing for unseen contexts.
    """

    def __init__(
        self,
        max_contexts: int = 50000,
        max_orders: int = 6,
        smoothing: float = 1.0,
    ) -> None:
        self.max_contexts = max_contexts
        self.max_orders = max_orders
        self.smoothing = smoothing
        # counts[order] = {context_key: {byte: count}}
        self.counts: list[dict[str, dict[int, int]]] = [
            defaultdict(lambda: defaultdict(int)) for _ in range(max_orders + 1)
        ]
        self.vocab: set[int] = set()

    def _context_key(self, ctx: list[int]) -> str:
        return bytes(ctx).decode("latin-1", errors="replace")

    def _evict(self, order: int) -> None:
        if len(self.counts[order]) < 2:
            return
        min_total = float("inf")
        min_ctx = None
        for ctx_key, bc in self.counts[order].items():
            total = sum(bc.values())
            if total < min_total:
                min_total = total
                min_ctx = ctx_key
        if min_ctx is not None:
            del self.counts[order][min_ctx]

    def record(self, context: list[int], byte: int) -> None:
        """Record that 'byte' followed 'context' at all orders."""
        self.vocab.add(byte)
        for order in range(self.max_orders + 1):
            ctx = context[-order:] if order > 0 else []
            key = self._context_key(ctx) if ctx else ""
            if len(self.counts[order]) >= self.max_contexts:
                self._evict(order)
            self.counts[order][key][byte] += 1

    def predict(self, context: list[int]) -> list[float]:
        """Predict next byte probabilities using exponential order mixing."""
        vocab_size = 256
        probs = [0.0] * vocab_size

        for order in range(len(context), -1, -1):
            if order > self.max_orders:
                continue
            ctx = context[-order:] if order > 0 else []
            key = self._context_key(ctx) if ctx else ""
            ctx_total = 0
            ctx_counts = self.counts[order].get(key, {})
            for cnt in ctx_counts.values():
                ctx_total += cnt

            if ctx_total > 0 or order == 0:
                weight = 2.0 ** (order - self.max_orders)

                if order == 0:
                    # Zeroth order: global frequency
                    global_total = sum(
                        sum(bc.values())
                        for bc in self.counts[0].values()
                    )
                    for bv in self.vocab:
                        gc = sum(
                            bc.get(bv, 0)
                            for bc in self.counts[0].values()
                        )
                        p = (gc + self.smoothing) / (
                            global_total + vocab_size * self.smoothing
                        )
                        probs[bv] += weight * p
                else:
                    for bv, cnt in ctx_counts.items():
                        p = (cnt + self.smoothing) / (
                            ctx_total + vocab_size * self.smoothing
                        )
                        probs[bv] += weight * p

        # Add uniform prior for unseen bytes
        for bv in range(vocab_size):
            if probs[bv] == 0:
                probs[bv] = self.smoothing / vocab_size

        total = sum(probs)
        return [p / total for p in probs] if total > 0 else probs

    def log_prob(self, context: list[int], byte: int) -> float:
        """Get log probability of 'byte' given 'context'."""
        probs = self.predict(context)
        p = max(probs[byte], 1e-30)
        return math.log(p)
