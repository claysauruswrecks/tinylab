"""Shared fast memory model — character-level counting memory.

Used by all falsification tests K0-K10. Optimized for speed:
- Iterates only over the actual vocabulary (not all 256 bytes)
- Uses string keys for contexts
- Evicts least-frequent contexts when table is full

Includes reference implementations extracted from research archive:
- CountMemory: Bounded context-mixing memory (original)
- HashNGramBaseline: Exact 64-bit hashed n-gram model (from hash_ngram_calibration.py)
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import List

import numpy as np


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


class HashNGramBaseline:
    """Pure byte n-gram model with exact 64-bit hashed counts.
    
    Reference implementation extracted from archive/scratch-grokbot-research/code/hash_ngram_calibration.py.
    Provides ground truth baseline for counting memory tests (K0, K1, K2).
    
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
        h = np.full(t.shape, np.uint64(o + 1) * self.P2, dtype=np.uint64)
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
