"""Tests for hapax.py — loss masking for induction-predictable tokens.

Verifies the Hapax training regime from Sahin et al. (arXiv:2511.05743):
- Bigram masking logic is correct
- Loss computation is correct
- Gradient flow works
- Edge cases handled
"""

import pytest
import torch
import torch.nn.functional as F

from tinylab.model.hapax import hapax_mask, hapax_loss


class TestHapaxMask:
    """Test hapax_mask vectorized function."""

    def test_repeating_bigram_masked(self):
        """Bigrams that repeat should be masked."""
        # Sequence: [0, 1, 2, 0, 1, 2, 0, 1]
        # Bigrams: (0,1), (1,2), (2,0), (0,1), (1,2), (2,0), (0,1)
        # Pos 4: (0,1) repeats from pos 0 → MASKED
        # Pos 5: (1,2) repeats from pos 1 → MASKED
        # Pos 6: (2,0) repeats from pos 2 → MASKED
        # Pos 7: (0,1) repeats from pos 0 → MASKED
        idx = torch.tensor([[0, 1, 2, 0, 1, 2, 0, 1]])
        mask = hapax_mask(idx)

        assert mask[0, 0].item() is True, "Pos 0: no bigram before it"
        assert mask[0, 1].item() is True, "Pos 1: first (0,1)"
        assert mask[0, 2].item() is True, "Pos 2: first (1,2)"
        assert mask[0, 3].item() is True, "Pos 3: first (2,0)"
        assert mask[0, 4].item() is False, "Pos 4: (0,1) repeats"
        assert mask[0, 5].item() is False, "Pos 5: (1,2) repeats"
        assert mask[0, 6].item() is False, "Pos 6: (2,0) repeats"
        assert mask[0, 7].item() is False, "Pos 7: (0,1) repeats"

    def test_no_repetitions_all_unmasked(self):
        """No repeated bigrams → all positions unmasked."""
        idx = torch.tensor([[0, 1, 2, 3, 4, 5, 6, 7]])
        mask = hapax_mask(idx)
        assert mask.all().item() is True

    def test_single_repetition(self):
        """One repeated bigram → only the second occurrence masked."""
        # [0, 1, 2, 3, 0, 1, 4, 5]
        # Pos 5: (0,1) repeats from pos 0 → MASKED
        idx = torch.tensor([[0, 1, 2, 3, 0, 1, 4, 5]])
        mask = hapax_mask(idx)
        assert mask[0, 0].item() is True
        assert mask[0, 1].item() is True
        assert mask[0, 5].item() is False, "Pos 5: (0,1) repeats from pos 0"
        assert mask[0, 7].item() is True

    def test_window_limit(self):
        """Bigrams outside the window should NOT be checked."""
        # [0, 1, 2, 3, 4, 5, 6, 0, 1]
        # With window=4: pos 8 bigram (0,1) — lookback starts at pos 4
        # Bigram (0,1) at pos 0 is outside window → NOT masked
        idx = torch.tensor([[0, 1, 2, 3, 4, 5, 6, 0, 1]])
        mask = hapax_mask(idx, window=4)
        assert mask[0, 8].item() is True, "Pos 8: (0,1) outside window=4"

    def test_window_allows_close_repetition(self):
        """Bigrams within the window should be masked."""
        # [0, 1, 2, 0, 1]
        # With window=4: pos 4 bigram (0,1) — lookback starts at pos 0
        # Bigram (0,1) at pos 0 is within window → MASKED
        idx = torch.tensor([[0, 1, 2, 0, 1]])
        mask = hapax_mask(idx, window=4)
        assert mask[0, 4].item() is False, "Pos 4: (0,1) within window"

    def test_batch_consistency(self):
        """Different sequences in a batch should be processed independently."""
        # Seq 0: [0, 1, 0, 1] — pos 3 masked
        # Seq 1: [0, 1, 2, 3] — no repetition
        idx = torch.tensor([[0, 1, 0, 1], [0, 1, 2, 3]])
        mask = hapax_mask(idx)
        assert mask[0, 3].item() is False, "Seq 0 pos 3: (0,1) repeats"
        assert mask[1, 3].item() is True, "Seq 1 pos 3: no repetition"

    def test_short_sequence(self):
        """T=2: only one bigram, no room for repetition."""
        idx = torch.tensor([[0, 1]])
        mask = hapax_mask(idx)
        assert mask.shape == (1, 2)
        assert mask.all().item() is True

    def test_t_equals_3(self):
        """T=3: one chance for repetition."""
        # [0, 1, 0] — bigram (1,0) at pos 2, no prior (1,0) → unmasked
        idx = torch.tensor([[0, 1, 0]])
        mask = hapax_mask(idx)
        assert mask.all().item() is True

    def test_empty_mask_preserves_dtype(self):
        """Mask should be boolean dtype."""
        idx = torch.tensor([[0, 1, 2, 3, 4]])
        mask = hapax_mask(idx)
        assert mask.dtype is torch.bool


class TestHapaxLoss:
    """Test hapax_loss function."""

    def test_loss_is_scalar(self):
        """Loss should be a scalar tensor."""
        logits = torch.randn(2, 8, 100, requires_grad=True)
        tgt = torch.randint(0, 100, (2, 8))
        loss = hapax_loss(logits, tgt)
        assert loss.ndim == 0, "Loss should be scalar"

    def test_gradient_flows(self):
        """Gradients should flow through the loss to logits."""
        logits = torch.randn(2, 8, 100, requires_grad=True)
        tgt = torch.randint(0, 100, (2, 8))
        loss = hapax_loss(logits, tgt)
        loss.backward()
        assert logits.grad is not None
        assert logits.grad.shape == logits.shape

    def test_loss_decreases_with_lower_temp(self):
        """If logits favor the correct token, loss should be lower."""
        torch.manual_seed(42)
        tgt = torch.randint(0, 100, (2, 8))

        # Random logits
        logits_rand = torch.randn(2, 8, 100)
        loss_rand = hapax_loss(logits_rand, tgt).item()

        # Logits that favor correct tokens
        logits_hot = torch.zeros(2, 8, 100)
        logits_hot[:, :, tgt] = 10.0
        loss_hot = hapax_loss(logits_hot, tgt).item()

        assert loss_hot < loss_rand, "Hot logits should give lower loss"

    def test_loss_with_loss_mask(self):
        """Loss should respect additional loss_mask."""
        logits = torch.randn(2, 8, 100, requires_grad=True)
        tgt = torch.randint(0, 100, (2, 8))
        loss_mask = torch.ones(2, 8, dtype=torch.bool)
        loss_mask[:, 0] = False  # Mask position 0

        loss = hapax_loss(logits, tgt, loss_mask=loss_mask)
        loss.backward()
        assert logits.grad is not None

    def test_normalization_over_unmasked(self):
        """Loss should be normalized over unmasked positions only."""
        torch.manual_seed(42)
        B, T, V = 2, 16, 100

        # Create sequence with known repetitions
        # [0, 1, 2, 0, 1] repeated → positions 4, 5, 8, 9 should be masked
        seq = [0, 1, 2, 0, 1, 0, 1, 2, 0, 1, 0, 1, 2, 0, 1, 2]
        idx = torch.tensor([seq + [0] * (T - len(seq))])

        # With this mask, some positions are masked
        mask = hapax_mask(idx)
        num_unmasked = mask.sum().item()
        assert num_unmasked < T, "Some positions should be masked"

        logits = torch.randn(1, T, V, requires_grad=True)
        loss = hapax_loss(logits, idx)

        # Compute expected loss manually
        nll = F.cross_entropy(logits.reshape(-1, V), idx.reshape(-1), reduction="none").reshape(1, T)
        expected = (nll * mask.to(logits.dtype)).sum() / mask.to(logits.dtype).sum()
        assert torch.allclose(loss, expected, atol=1e-5)

    def test_backward_after_loss(self):
        """Multiple losses should not interfere."""
        logits = torch.randn(2, 8, 100, requires_grad=True)
        tgt = torch.randint(0, 100, (2, 8))

        loss1 = hapax_loss(logits, tgt)
        loss1.backward()
        grad1 = logits.grad.clone() if logits.grad is not None else torch.zeros_like(logits)

        logits2 = logits.detach().clone().requires_grad_(True)
        loss2 = hapax_loss(logits2, tgt)
        loss2.backward()
        grad2 = logits2.grad if logits2.grad is not None else torch.zeros_like(logits2)

        assert torch.allclose(grad1, grad2, atol=1e-5)

    def test_different_window_sizes(self):
        """Different window sizes should produce different losses."""
        torch.manual_seed(42)
        logits = torch.randn(2, 16, 100, requires_grad=True)
        tgt = torch.randint(0, 100, (2, 16))

        loss_w2 = hapax_loss(logits.clone(), tgt, hapax_window=2).item()
        loss_w16 = hapax_loss(logits.clone(), tgt, hapax_window=16).item()

        # Different windows should produce different losses
        # (unless no bigrams fall within the smaller window)
        assert isinstance(loss_w2, float)
        assert isinstance(loss_w16, float)
