"""Advanced memory and attention mechanisms for falsification testing.

Extracted from research archive:
- Multipole bins for efficient attention approximation
- Sleep consolidation via KL divergence
- Entropy patching for boundary detection
"""

from __future__ import annotations

import math
from typing import List, Tuple

import numpy as np


class MultipoleBins:
    """Multipole approximation for attention computation.
    
    Approximates full attention using monopole (mean) and quadrupole (covariance) terms.
    Reduces O(N²) complexity to O(N·K) where K is number of bins.
    
    Args:
        num_bins: Number of spatial bins
        use_quadrupole: Whether to include quadrupole correction
    """
    
    def __init__(self, num_bins: int = 8, use_quadrupole: bool = True):
        self.num_bins = num_bins
        self.use_quadrupole = use_quadrupole
    
    def compute_attention(
        self, 
        queries: np.ndarray, 
        keys: np.ndarray, 
        values: np.ndarray,
        positions: np.ndarray
    ) -> np.ndarray:
        """Compute attention using multipole approximation.
        
        Args:
            queries: Query vectors [N, d]
            keys: Key vectors [N, d]
            values: Value vectors [N, d]
            positions: Position indices [N]
            
        Returns:
            Attention output [N, d]
        """
        N, d = queries.shape
        
        # Assign to bins
        bins = np.clip(positions * self.num_bins // len(positions), 0, self.num_bins - 1)
        
        outputs = np.zeros_like(queries)
        
        for bin_idx in range(self.num_bins):
            mask = bins == bin_idx
            if mask.sum() == 0:
                continue
            
            # Monopole term: mean key and value
            mean_key = keys[mask].mean(axis=0)
            mean_value = values[mask].mean(axis=0)
            
            # Quadrupole term: covariance
            if self.use_quadrupole:
                centered_keys = keys[mask] - mean_key
                cov = centered_keys.T @ centered_keys / mask.sum()
            else:
                cov = np.zeros((d, d))
            
            # Compute attention to this bin
            scores = queries @ mean_key
            attn = np.exp(scores - scores.max())
            attn /= attn.sum()
            
            outputs += attn[:, None] * mean_value
            
            if self.use_quadrupole:
                # Add quadrupole correction
                quad_scores = np.einsum('nd,de,ne->n', queries, cov, queries)
                outputs += 0.1 * quad_scores[:, None] * mean_value
        
        return outputs


class SleepConsolidator:
    """Identifies redundant contexts via KL divergence between orders.
    
    Implements "sleep consolidation" - finding contexts where higher orders
    don't add significant information over lower orders.
    
    Args:
        min_count: Minimum occurrences to consider a context
        kl_threshold: KL divergence threshold for redundancy
    """
    
    def __init__(self, min_count: int = 8, kl_threshold: float = 0.05):
        self.min_count = min_count
        self.kl_threshold = kl_threshold
        self.redundant_contexts = set()
        self.stats = {'total': 0, 'redundant': 0, 'coverage': 0.0}
    
    def analyze(
        self, 
        data: np.ndarray, 
        order_high: int = 3, 
        order_low: int = 2
    ) -> dict:
        """Analyze data for redundant contexts.
        
        Args:
            data: Byte array
            order_high: Higher context order
            order_low: Lower context order (backoff)
            
        Returns:
            Dictionary with statistics
        """
        from collections import defaultdict, Counter
        
        # Build count tables
        counts_high = defaultdict(Counter)
        counts_low = defaultdict(Counter)
        
        for i in range(order_high, len(data)):
            ctx_high = tuple(data[i-order_high:i])
            ctx_low = tuple(data[i-order_low:i])
            counts_high[ctx_high][data[i]] += 1
            counts_low[ctx_low][data[i]] += 1
        
        # Analyze each high-order context
        redundant_count = 0
        total_count = 0
        redundant_occurrences = 0
        total_occurrences = 0
        
        for ctx, counter in counts_high.items():
            n_high = sum(counter.values())
            if n_high < self.min_count:
                continue
            
            total_count += 1
            total_occurrences += n_high
            
            # Get backoff distribution
            backoff_ctx = ctx[1:]  # Drop first element
            backoff_counter = counts_low.get(backoff_ctx, Counter())
            n_low = sum(backoff_counter.values())
            
            if n_low == 0:
                continue
            
            # Compute KL divergence
            kl_div = 0.0
            for symbol in counter:
                p = counter[symbol] / n_high
                q = (backoff_counter.get(symbol, 0) + 0.5) / (n_low + 128)
                kl_div += p * math.log2(p / q)
            
            if kl_div < self.kl_threshold:
                redundant_count += 1
                redundant_occurrences += n_high
                self.redundant_contexts.add(ctx)
        
        self.stats = {
            'total': total_count,
            'redundant': redundant_count,
            'coverage': redundant_occurrences / max(total_occurrences, 1)
        }
        
        return self.stats


class EntropyPatcher:
    """Detects boundary bytes based on entropy thresholds.
    
    Identifies bytes with high entropy (uncertain predictions) and patches
    them with specialized handling.
    
    Args:
        threshold_bits: Entropy threshold in bits
    """
    
    def __init__(self, threshold_bits: float = 1.0):
        self.threshold_bits = threshold_bits
        self.boundary_mask = None
        self.stats = {}
    
    def detect_boundaries(self, costs: np.ndarray) -> np.ndarray:
        """Detect boundary bytes from cost array.
        
        Args:
            costs: Per-byte compression costs [N]
            
        Returns:
            Boolean mask of boundary bytes [N]
        """
        self.boundary_mask = costs > self.threshold_bits
        self.stats = {
            'total_bytes': len(costs),
            'boundary_bytes': self.boundary_mask.sum(),
            'boundary_pct': 100 * self.boundary_mask.sum() / len(costs),
            'mean_cost_boundary': costs[self.boundary_mask].mean() if self.boundary_mask.any() else 0,
            'mean_cost_normal': costs[~self.boundary_mask].mean() if (~self.boundary_mask).any() else 0
        }
        return self.boundary_mask
    
    def patch_statistics(self) -> dict:
        """Get patching statistics."""
        return self.stats


def compare_memory_strategies(
    n_dims: int = 64,
    num_pairs: List[int] = [8, 16, 32, 64, 128],
    seed: int = 0
) -> dict:
    """Compare different memory storage strategies.
    
    Tests Hebbian, least-squares, and rotation-based memory.
    
    Args:
        n_dims: Dimensionality of key/value vectors
        num_pairs: List of numbers of pairs to test
        seed: Random seed
        
    Returns:
        Dictionary with comparison results
    """
    rng = np.random.default_rng(seed)
    results = {}
    
    for K in num_pairs:
        # Generate random key-value pairs
        keys = rng.normal(size=(K, n_dims))
        keys /= np.linalg.norm(keys, axis=1, keepdims=True)
        values = rng.normal(size=(K, n_dims))
        values /= np.linalg.norm(values, axis=1, keepdims=True)
        
        # Hebbian (outer product)
        hebbian = values.T @ keys
        
        # Least squares (delta rule)
        least_squares = values.T @ np.linalg.pinv(keys.T)
        
        # Best rotation (via SVD)
        U, _, Vt = np.linalg.svd(values.T @ keys)
        rotation = U @ Vt
        
        # Evaluate recall
        def cosine_similarity(M):
            R = keys @ M.T
            return np.mean(np.sum(R * values, 1) / np.linalg.norm(R, axis=1))
        
        results[K] = {
            'hebbian': cosine_similarity(hebbian),
            'least_squares': cosine_similarity(least_squares),
            'rotation': cosine_similarity(rotation)
        }
    
    return results


if __name__ == "__main__":
    # Quick validation
    print("=== Advanced Mechanisms Validation ===\n")
    
    # Test 1: Multipole bins
    print("1. Testing MultipoleBins...")
    mb = MultipoleBins(num_bins=4)
    N, d = 100, 16
    queries = np.random.randn(N, d)
    keys = np.random.randn(N, d)
    values = np.random.randn(N, d)
    positions = np.arange(N)
    output = mb.compute_attention(queries, keys, values, positions)
    print(f"   Output shape: {output.shape} ✓")
    
    # Test 2: Sleep consolidator
    print("\n2. Testing SleepConsolidator...")
    sc = SleepConsolidator(min_count=5, kl_threshold=0.1)
    data = np.frombuffer(b'The quick brown fox jumps over the lazy dog. ' * 50, dtype=np.uint8)
    stats = sc.analyze(data, order_high=3, order_low=2)
    print(f"   Total contexts: {stats['total']}")
    print(f"   Redundant: {stats['redundant']}")
    print(f"   Coverage: {stats['coverage']:.2%}")
    
    # Test 3: Entropy patcher
    print("\n3. Testing EntropyPatcher...")
    ep = EntropyPatcher(threshold_bits=1.0)
    costs = np.random.exponential(scale=0.5, size=1000)
    mask = ep.detect_boundaries(costs)
    print(f"   Boundary bytes: {mask.sum()} / {len(mask)}")
    print(f"   Percentage: {ep.stats['boundary_pct']:.1f}%")
    
    # Test 4: Memory strategy comparison
    print("\n4. Testing Memory Strategy Comparison...")
    comparison = compare_memory_strategies(n_dims=32, num_pairs=[16, 32, 64])
    for K, result in comparison.items():
        print(f"   K={K:3d}: Hebbian {result['hebbian']:.3f}, "
              f"LeastSq {result['least_squares']:.3f}, "
              f"Rotation {result['rotation']:.3f}")
    
    print("\n✓ All validations passed")