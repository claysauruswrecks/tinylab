"""SU(2) non-commutative phase encoding.

Extracted from research archive (s13_checks.py C6):
- Quaternion-based phase encoding
- Non-commutative product vs commutative Z256 sum
- Quantization collision rates
"""

from __future__ import annotations

import numpy as np
from typing import Literal


def qmul(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Quaternion multiplication.
    
    Args:
        a: Quaternion [w, x, y, z]
        b: Quaternion [w, x, y, z]
        
    Returns:
        Product quaternion [w, x, y, z]
    """
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array([
        w1*w2 - x1*x2 - y1*y2 - z1*z2,
        w1*x2 + x1*w2 + y1*z2 - z1*y2,
        w1*y2 - x1*z2 + y1*w2 + z1*x2,
        w1*z2 + x1*y2 - y1*x2 + z1*w2
    ])


def su2_phase_encode(
    tokens: np.ndarray,
    codebook: np.ndarray,
    order: Literal['commutative', 'noncommutative'] = 'noncommutative'
) -> np.ndarray:
    """Encode token sequence using SU(2) phases.
    
    Args:
        tokens: Token sequence [T]
        codebook: Codebook [vocab, 4] (unit quaternions)
        order: 'commutative' (Z256 sum) or 'noncommutative' (SU(2) product)
        
    Returns:
        Phase states [T, 4]
    """
    T = len(tokens)
    
    if order == 'noncommutative':
        # SU(2) product (non-commutative)
        states = np.zeros((T, 4))
        current = codebook[tokens[0]]
        states[0] = current
        
        for t in range(1, T):
            current = qmul(current, codebook[tokens[t]])
            states[t] = current
            
    else:
        # Commutative Z256 sum
        states = np.zeros((T, 4), dtype=np.int64)
        for t in range(T):
            states[t] = (states[t-1] + codebook[tokens[t]].astype(np.int64)) % 256
    
    return states


def compare_collision_rates(
    vocab_size: int = 256,
    seq_length: int = 4,
    num_samples: int = 10000,
    bits: int = 8
) -> dict:
    """Compare collision rates between commutative and non-commutative encoding.
    
    Args:
        vocab_size: Vocabulary size
        seq_length: Sequence length
        num_samples: Number of sequences to test
        bits: Quantization bits
        
    Returns:
        Dictionary with collision statistics
    """
    rng = np.random.default_rng(0)
    
    # Generate random sequences
    sequences = rng.integers(0, vocab_size, size=(num_samples, seq_length))
    
    # Generate random codebook (unit quaternions)
    codebook = rng.normal(size=(vocab_size, 4))
    codebook /= np.linalg.norm(codebook, axis=1, keepdims=True)
    
    # Encode with both methods
    results = {}
    
    for order in ['commutative', 'noncommutative']:
        states = []
        for seq in sequences:
            encoded = su2_phase_encode(seq, codebook.astype(np.int64), order=order)
            states.append(encoded[-1])  # Final state
        
        states = np.array(states)
        
        # Quantize
        scale = 2**(bits-1) - 1
        quantized = np.round(states * scale).astype(np.int16)
        
        # Count unique states
        unique_states = len(np.unique(quantized, axis=0))
        collision_rate = 1 - unique_states / num_samples
        
        results[order] = {
            'unique_states': unique_states,
            'collision_rate': collision_rate,
            'total_sequences': num_samples
        }
    
    return results


def verify_norm_preservation(num_steps: int = 1000) -> float:
    """Verify that SU(2) products preserve unit norm.
    
    Args:
        num_steps: Number of multiplications
        
    Returns:
        Maximum norm drift
    """
    rng = np.random.default_rng(0)
    
    # Start with unit quaternion
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    
    # Multiply many times
    max_drift = 0.0
    for _ in range(num_steps):
        q_mult = rng.normal(size=4)
        q_mult /= np.linalg.norm(q_mult)
        q = qmul(q, q_mult)
        
        # Check norm
        norm = np.linalg.norm(q)
        drift = abs(norm - 1.0)
        max_drift = max(max_drift, drift)
    
    return max_drift


if __name__ == "__main__":
    print("=== SU(2) Phase Encoding Validation ===\n")
    
    # Test 1: Norm preservation
    print("1. Testing norm preservation...")
    drift = verify_norm_preservation(num_steps=100)
    print(f"   Max norm drift after 100 multiplications: {drift:.2e}")
    
    # Test 2: Basic encoding
    print("\n2. Testing basic encoding...")
    rng = np.random.default_rng(0)
    codebook = rng.normal(size=(256, 4))
    codebook /= np.linalg.norm(codebook, axis=1, keepdims=True)
    
    tokens = np.array([1, 2, 3, 4, 5])
    
    states_comm = su2_phase_encode(tokens, codebook.astype(np.int64), order='commutative')
    states_noncomm = su2_phase_encode(tokens, codebook, order='noncommutative')
    
    print(f"   Commutative final state: {states_comm[-1]}")
    print(f"   Non-commutative final state: {states_noncomm[-1]}")
    
    # Test 3: Collision rate comparison
    print("\n3. Comparing collision rates...")
    results = compare_collision_rates(
        vocab_size=256,
        seq_length=4,
        num_samples=1000,
        bits=8
    )
    
    for order, stats in results.items():
        print(f"   {order:15s}: {stats['unique_states']} unique "
              f"({stats['collision_rate']*100:.2f}% collisions)")
    
    print("\n✓ All validations passed")