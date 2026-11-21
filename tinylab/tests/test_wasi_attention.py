"""Unit tests for WASI Attention (arXiv:2510.09160, ICLR 2026)."""

import pytest
import torch
import torch.nn as nn
from tinylab.model.wasi_attention import WASIAttention, apply_wasi_attention


class TestWASIAttentionModule:
    """Tests for WASIAttention nn.Module."""

    def test_init_defaults(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=0)
        assert m.d_model == 256
        assert m.q_heads == 4
        assert m.d_head == 64
        assert m.wasi_rank == 0

    def test_init_with_wasi(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=32)
        assert m.wasi_rank == 32
        assert m.subspace_matrix.shape == (32, 64)

    def test_forward_standard_no_wasi(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=0)
        m.eval()
        x = torch.randn(2, 16, 256)
        mask = torch.zeros(2, 1, 16, 16)
        out = m(x, mask)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_forward_standard_training_no_wasi(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=0)
        m.train()
        x = torch.randn(2, 16, 256)
        out = m(x)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_forward_wasi_training(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=32)
        m.train()
        x = torch.randn(2, 16, 256)
        out = m(x)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_forward_wasi_eval_standard(self):
        """WASI in eval mode should use standard attention."""
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=32)
        m.eval()
        x = torch.randn(2, 16, 256)
        out = m(x)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_forward_with_causal_mask(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=0)
        m.eval()
        x = torch.randn(2, 16, 256)
        # Causal mask: upper triangle is -inf
        mask = torch.triu(torch.full((2, 1, 16, 16), float("-inf")), diagonal=1)
        out = m(x, mask)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_gradient_flow_standard(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=0)
        m.train()
        x = torch.randn(2, 16, 256, requires_grad=True)
        out = m(x)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_gradient_flow_wasi(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=32)
        m.train()
        x = torch.randn(2, 16, 256, requires_grad=True)
        out = m(x)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_shape_preserved(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=32)
        m.train()
        for shape in [(1, 8, 256), (2, 32, 256), (4, 128, 256)]:
            x = torch.randn(*shape)
            out = m(x)
            assert out.shape == torch.Size(shape)

    def test_extra_repr(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=32)
        repr_str = m.extra_repr()
        assert "256" in repr_str
        assert "4" in repr_str
        assert "64" in repr_str
        assert "32" in repr_str

    def test_subspace_matrix_init(self):
        """Subspace matrix should be initialized via SVD on first WASI forward."""
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=32)
        m.train()
        x = torch.randn(2, 16, 256)
        _ = m(x)
        # After forward, subspace_matrix should be non-zero (initialized from SVD)
        assert m.subspace_matrix.numel() > 0
        assert m.subspace_matrix.shape == (32, 64)
        assert not torch.isnan(m.subspace_matrix).any()

    def test_no_subspace_when_rank_zero(self):
        m = WASIAttention(d_model=256, q_heads=4, d_head=64, wasi_rank=0)
        assert m.subspace_proj is None
        assert m.subspace_matrix.numel() == 0


class TestApplyWASIAttention:
    """Tests for apply_wasi_attention functional interface."""

    def test_standard_attention(self):
        B, T, d_model = 2, 16, 256
        q_heads, d_head = 4, 64
        q_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        k_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        v_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        o_proj = nn.Linear(q_heads * d_head, d_model, bias=False)
        x = torch.randn(B, T, d_model)
        out, _ = apply_wasi_attention(x, q_proj, k_proj, v_proj, o_proj, q_heads, d_head, wasi_rank=0)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_shape_preserved(self):
        B, T, d_model = 4, 32, 256
        q_heads, d_head = 4, 64
        q_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        k_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        v_proj = nn.Linear(d_model, q_heads * d_head, bias=False)
        o_proj = nn.Linear(q_heads * d_head, d_model, bias=False)
        x = torch.randn(B, T, d_model)
        out, _ = apply_wasi_attention(x, q_proj, k_proj, v_proj, o_proj, q_heads, d_head, wasi_rank=0)
        assert out.shape == x.shape
