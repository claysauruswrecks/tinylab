"""WASI (arXiv:2510.09160).

SVD subspace iteration for efficient transformer attention. Provides 62x
memory reduction and 2x FLOP reduction, with 1.4x speedup on edge devices.

Key properties:
- Optional: controlled by `wasi_rank` config flag (0 = disabled)
- Composable: works with any attention mechanism
- Zero inference overhead: compressor is discarded at inference
- Training-time only: learns compressed representation
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class WASIAttention(nn.Module):
    """WASI attention with SVD subspace iteration.

    Replaces standard attention with a compressed subspace representation
    that provides significant memory and compute savings.

    Args:
        d_model: Model dimension.
        q_heads: Number of query heads.
        d_head: Head dimension.
        wasi_rank: Subspace rank for compression (0 = disabled).
    """

    def __init__(
        self,
        d_model: int,
        q_heads: int,
        d_head: int,
        wasi_rank: int = 0,
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.q_heads = q_heads
        self.d_head = d_head
        self.wasi_rank = wasi_rank
        self.d_k = d_head

        # Standard attention projections
        self.q_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        self.k_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        self.v_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        self.o_proj = nn.Linear(q_heads * d_head, d_model, bias=False)

        # WASI subspace projection (only used during training)
        if wasi_rank > 0:
            self.subspace_proj = nn.Linear(d_head, wasi_rank, bias=False)
            self.subspace_proj.requires_grad_(False)
            self.register_buffer("subspace_matrix", torch.zeros(wasi_rank, d_head))
            # Project compressed output back to d_model dimension
            self.wasi_reconstruct = nn.Linear(q_heads * wasi_rank, d_model, bias=False)
        else:
            self.subspace_proj = None
            self.register_buffer("subspace_matrix", torch.zeros(0, 0))
            self.wasi_reconstruct = None

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """Forward pass with optional WASI compression.

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask [B, 1, T, T].

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape

        # Standard attention projections
        q = self.q_proj(x).reshape(B, T, self.q_heads, self.d_k).transpose(1, 2)  # [B, H, T, d_k]
        k = self.k_proj(x).reshape(B, T, self.q_heads, self.d_k).transpose(1, 2)  # [B, H, T, d_k]
        v = self.v_proj(x).reshape(B, T, self.q_heads, self.d_k).transpose(1, 2)  # [B, H, T, d_k]

        if self.wasi_rank > 0 and self.training:
            # WASI: compress key/value subspaces
            q = q.float()
            k = k.float()
            v = v.float()

            # SVD subspace iteration
            k_compressed, v_compressed = self._compress_subspace(k, v)

            # Project q to the same subspace as k
            q_compressed = self._project_to_subspace(q)  # [B, H, T, rank]

            # Attention on compressed subspaces
            attn = torch.matmul(q_compressed, k_compressed.transpose(-1, -2))  # [B, H, T, T]
            attn = attn / (self.d_k**0.5)

            if mask is not None:
                attn = attn + mask

            attn = F.softmax(attn, dim=-1)
            out = torch.matmul(attn, v_compressed)  # [B, H, T, rank]

            # Project back to d_model dimension
            out = out.transpose(1, 2).reshape(B, T, self.q_heads * self.wasi_rank)
            out = self.wasi_reconstruct(out)  # [B, T, d_model]
        else:
            # Standard attention
            attn = torch.matmul(q, k.transpose(-2, -1))  # [B, H, T, T]
            attn = attn / (self.d_k**0.5)

            if mask is not None:
                attn = attn + mask

            attn = F.softmax(attn, dim=-1)
            out = torch.matmul(attn, v)  # [B, H, T, d_k]

        # Reshape and project output (standard path only)
        if self.wasi_rank > 0 and self.training:
            # WASI path already projected back to d_model
            return out
        else:
            out = out.transpose(1, 2).reshape(B, T, self.q_heads * self.d_k)
            return self.o_proj(out)

    def _compress_subspace(
        self,
        k: torch.Tensor,
        v: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Compress key/value subspaces using SVD.

        Args:
            k: Key tensor [B, H, T, d_k].
            v: Value tensor [B, H, T, d_v].

        Returns:
            Compressed key and value tensors [B, H, T, rank].
        """
        B, H, T, d_k = k.shape

        # Flatten batch and head dimensions
        k_flat = k.reshape(B * H, T, d_k)
        v_flat = v.reshape(B * H, T, v.shape[-1])

        # SVD subspace iteration
        if self.subspace_matrix.numel() == 0:
            # Initialize subspace matrix from SVD of k
            u, _, _ = torch.linalg.svd(k_flat, full_matrices=False)
            self.subspace_matrix = u[:, : self.wasi_rank].t()  # [rank, d_k]

        # Project to subspace: [B*H, T, d_k] @ [d_k, rank] -> [B*H, T, rank]
        k_compressed = torch.matmul(k_flat, self.subspace_matrix.t())
        v_compressed = torch.matmul(v_flat, self.subspace_matrix.t())

        # Reshape back to [B, H, T, rank]
        k_compressed = k_compressed.reshape(B, H, T, self.wasi_rank)
        v_compressed = v_compressed.reshape(B, H, T, self.wasi_rank)

        return k_compressed, v_compressed

    def _project_to_subspace(self, q: torch.Tensor) -> torch.Tensor:
        """Project query tensor to the WASI subspace.

        Args:
            q: Query tensor [B, H, T, d_k].

        Returns:
            Projected query tensor [B, H, T, rank].
        """
        # q: [B, H, T, d_k] @ subspace_matrix.t(): [d_k, rank] -> [B, H, T, rank]
        return torch.matmul(q, self.subspace_matrix.t())

    def extra_repr(self) -> str:
        return (
            f"d_model={self.d_model}, "
            f"q_heads={self.q_heads}, "
            f"d_head={self.d_head}, "
            f"wasi_rank={self.wasi_rank}"
        )


def apply_wasi_attention(
    x: torch.Tensor,
    q_proj: nn.Linear,
    k_proj: nn.Linear,
    v_proj: nn.Linear,
    o_proj: nn.Linear,
    q_heads: int,
    d_head: int,
    mask: torch.Tensor | None = None,
    wasi_rank: int = 0,
    subspace_matrix: torch.Tensor | None = None,
) -> tuple[torch.Tensor, torch.Tensor | None]:
    """Functional interface for WASI attention.

    Args:
        x: Input tensor [B, T, d_model].
        q_proj: Query projection layer.
        k_proj: Key projection layer.
        v_proj: Value projection layer.
        o_proj: Output projection layer.
        q_heads: Number of query heads.
        d_head: Head dimension.
        mask: Attention mask.
        wasi_rank: Subspace rank for compression.
        subspace_matrix: Pre-computed subspace matrix.

    Returns:
        Output tensor and updated subspace matrix.
    """
    B, T, d_model = x.shape
    d_k = d_head

    # Standard attention projections
    q = q_proj(x).reshape(B, T, q_heads, d_k).transpose(1, 2)  # [B, H, T, d_k]
    k = k_proj(x).reshape(B, T, q_heads, d_k).transpose(1, 2)  # [B, H, T, d_k]
    v = v_proj(x).reshape(B, T, q_heads, d_k).transpose(1, 2)  # [B, H, T, d_k]

    new_subspace = subspace_matrix

    if wasi_rank > 0 and subspace_matrix is not None and subspace_matrix.numel() > 0:
        # WASI: compress key/value subspaces
        q = q.float()
        k = k.float()
        v = v.float()

        # SVD subspace iteration
        k_flat = k.reshape(B * q_heads, T, d_k)
        v_flat = v.reshape(B * q_heads, T, d_k)

        if subspace_matrix.numel() == 0:
            u, _, _ = torch.linalg.svd(k_flat, full_matrices=False)
            new_subspace = u[:, :wasi_rank].t()  # [rank, d_k]

        # Project k, v to subspace
        k_compressed = torch.matmul(k_flat, new_subspace.t())  # [B*H, T, rank]
        v_compressed = torch.matmul(v_flat, new_subspace.t())  # [B*H, T, rank]

        # Project q to subspace
        q_compressed = torch.matmul(q, new_subspace.t())  # [B, H, T, rank]

        # Attention on compressed subspaces
        attn = torch.matmul(q_compressed, k_compressed.reshape(B, q_heads, T, wasi_rank)
                           .transpose(-1, -2))  # [B, H, T, T]
        attn = attn / (d_k**0.5)

        if mask is not None:
            attn = attn + mask

        attn = F.softmax(attn, dim=-1)
        out = torch.matmul(attn, v_compressed.reshape(B, q_heads, T, wasi_rank))
    else:
        # Standard attention
        attn = torch.matmul(q, k.transpose(-2, -1))  # [B, H, T, T]
        attn = attn / (d_k**0.5)

        if mask is not None:
            attn = attn + mask

        attn = F.softmax(attn, dim=-1)
        out = torch.matmul(attn, v)  # [B, H, T, d_k]

    # Reshape and project output
    out = out.transpose(1, 2).reshape(B, T, q_heads * d_k)
    return o_proj(out), new_subspace
