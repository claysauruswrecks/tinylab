"""Fast weight implementations for falsification testing.

Extracted from archive/scratch-grokbot-research/code/llm_mechanism_snippets.py
Validates delta rule and related fast weight mechanisms.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F


def delta_rule_recurrent(q: torch.Tensor, k: torch.Tensor, v: torch.Tensor, beta: torch.Tensor) -> torch.Tensor:
    """Recurrent delta rule update (fast weights).
    
    Implements: S_t = S_{t-1} - β_t (S_{t-1} k_t - v_t) k_t^T
    
    Args:
        q: Query keys [T, dk]
        k: Key vectors [T, dk] (should be normalized)
        v: Value vectors [T, dv]
        beta: Learning rates [T]
    
    Returns:
        outputs: Attention outputs [T, dv]
    """
    S = torch.zeros(v.shape[1], k.shape[1], device=q.device, dtype=q.dtype)
    outputs = []
    
    for t in range(len(q)):
        # Delta rule update: S(I - β k k^T) + β v k^T
        S = S - beta[t] * torch.outer(S @ k[t] - v[t], k[t])
        outputs.append(S @ q[t])
    
    return torch.stack(outputs)


def delta_rule_chunked(q: torch.Tensor, k: torch.Tensor, v: torch.Tensor, beta: torch.Tensor, chunk_size: int = 10) -> torch.Tensor:
    """Chunked WY decomposition for parallel delta rule processing.
    
    Uses the Woodbury identity to process chunks in parallel:
    ∏(I - β_i k_i k_i^T) = I - W^T K where W and T are computed via (I + A)^{-1}
    
    Args:
        q: Query keys [T, dk]
        k: Key vectors [T, dk] (should be normalized)
        v: Value vectors [T, dv]
        beta: Learning rates [T]
        chunk_size: Size of chunks for parallel processing
    
    Returns:
        outputs: Attention outputs [T, dv]
    """
    S = torch.zeros(v.shape[1], k.shape[1], device=q.device, dtype=q.dtype)
    outputs = []
    
    for c0 in range(0, len(q), chunk_size):
        K = k[c0:c0 + chunk_size]
        V = v[c0:c0 + chunk_size]
        Q = q[c0:c0 + chunk_size]
        b = beta[c0:c0 + chunk_size]
        
        # Compute WY decomposition
        A = torch.tril(b[:, None] * (K @ K.T), -1)  # Strictly lower triangular
        Tm = torch.linalg.inv(torch.eye(len(b), device=q.device) + A)  # (I + A)^{-1}
        W = Tm @ (b[:, None] * K)  # WY matrix
        U = Tm @ (b[:, None] * V)  # Transformed values
        
        # Correct for old state
        Unew = U - W @ S.T
        
        # Compute attention
        attn = torch.tril(Q @ K.T)
        outputs.append(Q @ S.T + attn @ Unew)
        
        # Update state
        S = S + Unew.T @ K
    
    return torch.cat(outputs)


def verify_delta_rule_exact_recall(dk: int = 64, seed: int = 0) -> dict:
    """Verify that delta rule with β=1 gives exact recall.
    
    After writing (k, v) with β=1, we should have S k = v exactly.
    
    Args:
        dk: Dimension of key/value vectors
        seed: Random seed
    
    Returns:
        Dictionary with verification results
    """
    torch.manual_seed(seed)
    
    # Generate random key-value pair
    k = torch.randn(dk)
    k = k / k.norm()
    v = torch.randn(dk)
    
    # Initialize state randomly
    S = torch.randn(dk, dk)
    
    # Write with β=1
    S = S - torch.outer(S @ k - v, k)
    
    # Verify exact recall
    recall_error = (S @ k - v).abs().max().item()
    
    return {
        'recall_error': recall_error,
        'exact_recall': recall_error < 1e-6
    }


def compare_delta_vs_rotation(n: int = 16, K: int = 64, seed: int = 0) -> dict:
    """Compare delta rule vs rotational memory (best rotation via SVD).
    
    Tests how well each method stores K random key-value pairs.
    
    Args:
        n: Dimension of key/value vectors
        K: Number of pairs to store
        seed: Random seed
    
    Returns:
        Dictionary with comparison results
    """
    torch.manual_seed(seed)
    
    # Generate random key-value pairs
    Kk = torch.randn(K, n)
    Kk = Kk / Kk.norm(dim=1, keepdim=True)
    V = torch.randn(K, n)
    V = V / V.norm(dim=1, keepdim=True)
    
    # Hebbian (outer product)
    Hb = V.T @ Kk
    
    # Least squares (delta rule)
    Ls = V.T @ torch.linalg.pinv(Kk.T)
    
    # Best rotation (via SVD)
    U, _, Vt = torch.linalg.svd(V.T @ Kk)
    Ro = U @ Vt
    
    # Evaluate recall
    def cos_similarity(M):
        R = Kk @ M.T
        return torch.mean(torch.sum(R * V, 1) / torch.norm(R, dim=1)).item()
    
    return {
        'hebbian_cos': cos_similarity(Hb),
        'least_squares_cos': cos_similarity(Ls),
        'best_rotation_cos': cos_similarity(Ro),
    }


if __name__ == "__main__":
    # Quick validation
    print("=== Delta Rule Validation ===")
    
    # Test 1: Chunked vs recurrent equivalence
    T, dk, dv = 50, 16, 16
    q = torch.randn(T, dk)
    k = torch.randn(T, dk)
    k = k / k.norm(dim=-1, keepdim=True)
    v = torch.randn(T, dv)
    beta = torch.sigmoid(torch.randn(T))
    
    out_rec = delta_rule_recurrent(q, k, v, beta)
    out_chunk = delta_rule_chunked(q, k, v, beta)
    
    max_err = (out_rec - out_chunk).abs().max().item()
    print(f"Chunked vs recurrent max error: {max_err:.2e}")
    assert max_err < 1e-5, "Chunked and recurrent should match"
    
    # Test 2: Exact recall
    result = verify_delta_rule_exact_recall()
    print(f"Exact recall error: {result['recall_error']:.2e}")
    assert result['exact_recall'], "Should have exact recall with β=1"
    
    # Test 3: Delta vs rotation comparison
    comparison = compare_delta_vs_rotation()
    print(f"\n=== Memory Comparison (K=64, n=16) ===")
    print(f"Hebbian cosine: {comparison['hebbian_cos']:.3f}")
    print(f"Least squares cosine: {comparison['least_squares_cos']:.3f}")
    print(f"Best rotation cosine: {comparison['best_rotation_cos']:.3f}")
    
    print("\n✓ All validations passed")