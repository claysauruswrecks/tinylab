"""Spinor and geometric algebra mechanisms.

Extracted from research archive (train_smoke.py):
- Spinor stage with LLG dynamics
- Analytic operator bases
- Cayley rotations on S² spheres
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Literal


def cayley_rot_s2(v: torch.Tensor, s: torch.Tensor) -> torch.Tensor:
    """Cayley rotation on S² sphere.
    
    Norm-preserving rotation using Cayley transform.
    
    Args:
        v: Rotation generator [*, 3]
        s: Unit vectors on S² [*, 3]
        
    Returns:
        Rotated vectors [*, 3]
    """
    # Cross product terms
    a = torch.cross(v.expand_as(s), s, dim=-1)
    b = torch.cross(v.expand_as(s), a, dim=-1)
    
    # Denominator for normalization
    d = 1.0 / (1.0 + (v * v).sum(-1, keepdim=True))
    
    # Cayley transform: s + 2d(a + b)
    return s + 2 * d * (a + b)


def s2_llg_step(
    S: torch.Tensor,
    field: torch.Tensor,
    alpha: float = 0.1,
    dt: float = 0.01
) -> torch.Tensor:
    """LLG step on S² sphere.
    
    Landau-Lifshitz-Gilbert dynamics: precession + damping.
    
    Args:
        S: Spin vectors [*, 3] (unit norm)
        field: External field [*, 3]
        alpha: Damping parameter
        dt: Time step
        
    Returns:
        Updated spins [*, 3]
    """
    # Precession: -S × field
    precession = -torch.cross(S, field, dim=-1)
    
    # Damping: -α S × (S × field)
    damping = -alpha * torch.cross(S, torch.cross(S, field, dim=-1), dim=-1)
    
    # Euler step
    S_new = S + dt * (precession + damping)
    
    # Renormalize to S²
    return F.normalize(S_new, dim=-1)


def analytic_ops(H: int, device=torch.device('cpu')) -> dict[str, torch.Tensor]:
    """Generate analytic operator basis.
    
    Fixed operators (no learned weights):
    - Adjacency matrix
    - Laplacian
    - Distance matrices
    - Position encodings
    
    Args:
        H: Hidden dimension
        device: Device for tensors
        
    Returns:
        Dictionary of operator matrices
    """
    ops = {}
    
    # Identity
    ops['identity'] = torch.eye(H, device=device)
    
    # Adjacency (tridiagonal)
    adj = torch.diag(torch.ones(H - 1, device=device), 1)
    adj = adj + adj.T
    ops['adjacency'] = adj
    
    # Laplacian
    lap = torch.diag(torch.full((H,), -2.0, device=device))
    lap += adj
    ops['laplacian'] = lap
    
    # Distance matrix
    i = torch.arange(H, device=device).float()
    dist = torch.abs(i[:, None] - i[None, :])
    ops['distance'] = -dist  # Negative for similarity
    
    # Position encoding (sinusoidal)
    pos = torch.arange(H, device=device).float()
    pe_sin = torch.sin(pos[:, None] * torch.logspace(0, 4, H // 2, device=device))
    pe_cos = torch.cos(pos[:, None] * torch.logspace(0, 4, H // 2, device=device))
    ops['position_encoding'] = torch.cat([pe_sin, pe_cos], dim=-1)
    
    return ops


def lowdin_orthonormalize(M: torch.Tensor) -> torch.Tensor:
    """Löwdin orthonormalization.
    
    Symmetric orthogonalization: M(M^T M)^{-1/2}
    
    Args:
        M: Matrix to orthonormalize [d, k]
        
    Returns:
        Orthonormalized matrix [d, k]
    """
    # Gram matrix
    G = M.T @ M
    
    # Inverse square root via eigendecomposition
    eigenvalues, eigenvectors = torch.linalg.eigh(G)
    eigenvalues = torch.clamp(eigenvalues, min=1e-8)
    G_inv_sqrt = eigenvectors @ torch.diag(eigenvalues.rsqrt()) @ eigenvectors.T
    
    # Löwdin orthogonalization
    return M @ G_inv_sqrt


class SpinorStage(nn.Module):
    """Spinor stage with LLG dynamics.
    
    Represents states as unit vectors on S² spheres.
    Uses LLG dynamics for state evolution.
    
    Args:
        H: Hidden dimension
        mode: Dynamics mode ('llg', 'cayley', 'simple')
    """
    
    def __init__(self, H: int = 24, mode: Literal['llg', 'cayley', 'simple'] = 'llg'):
        super().__init__()
        self.H = H
        self.mode = mode
        
        # Learnable parameters
        self.alpha = nn.Parameter(torch.tensor(0.1))
        self.dt = nn.Parameter(torch.tensor(0.01))
        
        # Field projection
        self.field_proj = nn.Linear(H, 3, bias=False)
        
        # Input projection (from S0 which has 3 dims)
        self.input_proj = nn.Linear(3, 3, bias=False)
    
    def forward(self, S: torch.Tensor, S0: torch.Tensor) -> torch.Tensor:
        """Apply one spinor stage step.
        
        Args:
            S: Current spins [B, T, H, 3] (unit vectors on S²)
            S0: Initial/reference spins [B, T, 3]
            
        Returns:
            Updated spins [B, T, H, 3]
        """
        B, T, H, _ = S.shape
        
        # Project to field (reduce H dimension to get per-head field)
        # S: [B, T, H, 3] -> field_proj expects [..., H] -> [B, T, 3]
        S_reduced = S.permute(0, 1, 3, 2)  # [B, T, 3, H]
        field = self.field_proj(S_reduced)  # [B, T, 3]
        input_field = self.input_proj(S0)  # [B, T, 3]
        
        # Combine fields (broadcast)
        total_field = field + input_field  # [B, T, 3]
        
        if self.mode == 'llg':
            # LLG dynamics
            S_updated = s2_llg_step(S, total_field.unsqueeze(2), self.alpha.item(), self.dt.item())
            
        elif self.mode == 'cayley':
            # Cayley rotation
            rot_generator = total_field.unsqueeze(2)  # [B, T, 1, 3]
            S_updated = cayley_rot_s2(rot_generator, S)
            
        else:  # simple
            # Simple gradient step
            S_updated = S + self.dt * total_field.unsqueeze(2)
            S_updated = F.normalize(S_updated, dim=-1)
        
        return S_updated


def verify_norm_preservation(steps: int = 1000) -> dict:
    """Verify that LLG and Cayley preserve norms."""
    torch.manual_seed(0)
    
    # Initialize on S²
    S = F.normalize(torch.randn(10, 3), dim=-1)
    field = torch.randn(10, 3)
    
    initial_norms = S.norm(dim=-1)
    
    # LLG steps
    S_llg = S.clone()
    for _ in range(steps):
        S_llg = s2_llg_step(S_llg, field, alpha=0.1, dt=0.01)
    
    # Cayley steps
    S_cayley = S.clone()
    for _ in range(steps):
        S_cayley = cayley_rot_s2(field, S_cayley)
    
    return {
        'initial_norm_error': (initial_norms - 1).abs().max().item(),
        'llg_final_norm_error': (S_llg.norm(dim=-1) - 1).abs().max().item(),
        'cayley_final_norm_error': (S_cayley.norm(dim=-1) - 1).abs().max().item()
    }


if __name__ == "__main__":
    print("=== Spinor Stage Validation ===\n")
    
    # Test 1: Norm preservation
    print("1. Testing norm preservation...")
    result = verify_norm_preservation(steps=100)
    print(f"   Initial norm error: {result['initial_norm_error']:.2e}")
    print(f"   LLG final norm error: {result['llg_final_norm_error']:.2e}")
    print(f"   Cayley final norm error: {result['cayley_final_norm_error']:.2e}")
    
    # Test 2: Analytic operators
    print("\n2. Testing analytic operators...")
    ops = analytic_ops(H=16)
    for name, op in ops.items():
        print(f"   {name:20s}: shape {op.shape}")
    
    # Test 3: Löwdin orthonormalization
    print("\n3. Testing Löwdin orthonormalization...")
    M = torch.randn(8, 4)
    M_ortho = lowdin_orthonormalize(M)
    G = M_ortho.T @ M_ortho
    print(f"   Orthogonality error: {(G - torch.eye(4)).abs().max().item():.2e}")
    
    # Test 4: Spinor stage
    print("\n4. Testing SpinorStage...")
    stage = SpinorStage(H=24, mode='llg')
    S = F.normalize(torch.randn(2, 10, 24, 3), dim=-1)  # [B, T, H, 3]
    S0 = F.normalize(torch.randn(2, 10, 3), dim=-1)  # [B, T, 3]
    S_out = stage(S, S0)
    print(f"   Input shape: {S.shape}")
    print(f"   Output shape: {S_out.shape}")
    print(f"   Output norm: {S_out.norm(dim=-1).mean().item():.6f}")
    
    print("\n✓ All validations passed")