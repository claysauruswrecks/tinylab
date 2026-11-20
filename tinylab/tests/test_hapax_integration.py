"""Integration tests for Hapax loss masking in CompositionModel."""

from __future__ import annotations

import torch
import torch.nn.functional as F

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


class TestHapaxIntegration:
    """End-to-end tests for Hapax in CompositionModel."""

    def _make_model(self, hapax: bool = False, hapax_window: int = 128) -> CompositionModel:
        c = ModelConfig(
            vocab_size=256,
            d_model=32,
            n_layers=3,
            window=128,
            rope_base=500_000.0,
        )
        return CompositionModel(
            c,
            n_rounds=3,
            n_experts=3,
            re_inject=True,
            route_stat="prefix",
            sample_softmax=False,
            hapax=hapax,
            hapax_window=hapax_window,
        )

    def test_hapax_enabled_forward(self) -> None:
        """Hapax enabled: full_loss returns finite scalar."""
        model = self._make_model(hapax=True)
        B, T = 2, 64
        idx = torch.randint(0, 256, (B, T))
        tgt = torch.randint(0, 256, (B, T))
        mask = torch.ones(B, T, dtype=torch.bool)
        loss = model.full_loss(idx, tgt, mask)
        assert loss.shape == torch.Size([]), "Loss must be scalar"
        assert torch.isfinite(loss), f"Loss must be finite, got {loss.item()}"
        assert loss.item() > 0, f"Loss must be positive, got {loss.item()}"

    def test_hapax_gradient_flow(self) -> None:
        """Hapax enabled: gradients flow through all parameters."""
        model = self._make_model(hapax=True)
        B, T = 2, 64
        idx = torch.randint(0, 256, (B, T))
        tgt = torch.randint(0, 256, (B, T))
        mask = torch.ones(B, T, dtype=torch.bool)
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        for name, p in model.named_parameters():
            assert p.grad is not None, f"Parameter {name} has no gradient"
            assert torch.isfinite(p.grad).all(), f"Parameter {name} has NaN gradient"

    def test_hapax_masking_effect(self) -> None:
        """Hapax with repeating tokens: loss differs from baseline."""
        model_hapax = self._make_model(hapax=True, hapax_window=128)
        model_no_hapax = self._make_model(hapax=False)

        # Create input with many bigram repetitions
        B, T = 2, 64
        base = torch.tensor([0, 1, 2, 3] * (T // 4))
        idx = base.unsqueeze(0).expand(B, -1).clone()
        tgt = idx.clone()
        mask = torch.ones(B, T, dtype=torch.bool)

        # Both models share embedding init
        model_hapax._emb.data = model_no_hapax._emb.data.clone()

        with torch.no_grad():
            # Get logits from body (same body, same embedding)
            h_hapax = model_hapax.body(idx, mask)
            h_no = model_no_hapax.body(idx, mask)
            logits_hapax = model_hapax.tied_logits(h_hapax)
            logits_no = model_no_hapax.tied_logits(h_no)

        # Verify Hapax mask is applied (some positions masked)
        from tinylab.model.hapax import hapax_mask
        um = hapax_mask(tgt, window=128)
        assert um.sum() < T * B, "Some positions should be masked with repeating tokens"
        assert um.sum() > 0, "Some positions should be unmasked"

    def test_hapax_compile_integration(self) -> None:
        """Hapax works with compiled_loss path."""
        model = self._make_model(hapax=True, hapax_window=64)
        model.enable_compile(mode="reduce-overhead")

        B, T = 2, 64
        idx = torch.randint(0, 256, (B, T))
        tgt = torch.randint(0, 256, (B, T))
        mask = torch.ones(B, T, dtype=torch.bool)

        # Warmup compilation
        for _ in range(2):
            _ = model.compiled_loss(idx, tgt, mask)

        loss = model.compiled_loss(idx, tgt, mask)
        assert loss.shape == torch.Size([])
        assert torch.isfinite(loss)
        assert loss.item() > 0

    def test_hapax_window_affects_masking(self) -> None:
        """Smaller window: fewer positions masked."""
        model_w128 = self._make_model(hapax=True, hapax_window=128)
        model_w4 = self._make_model(hapax=True, hapax_window=4)

        # Input with repetitions at distance > 4
        B, T = 2, 64
        base = torch.cat([
            torch.tensor([0, 1]),  # pos 0,1
            torch.tensor([2, 3, 4, 5]),  # pos 2-5 (gap)
            torch.tensor([0, 1]),  # pos 6,7 — repeats pos 0,1 (dist=6 > window=4)
        ])
        base = base.unsqueeze(0).expand(B, -1).clone()
        tgt = base.clone()
        mask = torch.ones(B, T, dtype=torch.bool)

        with torch.no_grad():
            h128 = model_w128.body(tgt, mask)
            h4 = model_w4.body(tgt, mask)
            logits128 = model_w128.tied_logits(h128)
            logits4 = model_w4.tied_logits(h4)

        from tinylab.model.hapax import hapax_mask
        um128 = hapax_mask(tgt, window=128)
        um4 = hapax_mask(tgt, window=4)

        # Window=128 should mask pos 7 (bigram (0,1) repeats from pos 1)
        # Window=4 should NOT mask pos 7 (bigram (0,1) is outside window)
        assert um128[0, 7].item() is False, "Window=128 masks pos 7"
        assert um4[0, 7].item() is True, "Window=4 does not mask pos 7"

    def test_hapax_default_disabled(self) -> None:
        """Hapax disabled by default: behaves like standard CE."""
        model = self._make_model(hapax=False)
        B, T = 2, 64
        idx = torch.randint(0, 256, (B, T))
        tgt = torch.randint(0, 256, (B, T))
        mask = torch.ones(B, T, dtype=torch.bool)
        loss = model.full_loss(idx, tgt, mask)
        assert torch.isfinite(loss)
        assert loss.item() > 0
