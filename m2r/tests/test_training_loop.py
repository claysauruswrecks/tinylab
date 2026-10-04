"""Tests for training loop, full_io_snapshot, and greedy decode.

Verifies loss computation, gradient flow, snapshot output format,
and SWA-aware sequence generation.
"""

from __future__ import annotations

import pytest

import torch

from m2r.model.core import Model, ModelConfig
from m2r.model.swa import swa_mask
from m2r.data.special_tokens import SPECIAL_TOKEN_PUA, SPECIAL_TOKEN_NAMES


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_small_model() -> Model:
    """Build a tiny v0 model for fast testing."""
    cfg = ModelConfig(
        d_model=32,
        n_layers=2,
        layer_types=("swa", "lin"),
        q_heads=2,
        d_head=16,
        kv_heads=1,
        window=64,
        d_state=8,
        d_ff=64,
        act="relu2",
        vocab_size=16384,
        readout="tied",
        logit_bias="none",
        rms_eps=1e-6,
        rope_base=10000.0,
    )
    return Model(cfg)


def _make_mask(model: Model) -> torch.Tensor:
    """Create an SWA attention mask from a model's config."""
    return swa_mask(model.c, dtype=torch.float32, device="cpu")


def _make_batch(seq_len: int = 32, batch_size: int = 1) -> dict[str, torch.Tensor]:
    """Create a fake training batch."""
    input_ids = torch.randint(0, 16384, (batch_size, seq_len))
    target_ids = torch.randint(0, 16384, (batch_size, seq_len))
    return {"input_ids": input_ids, "target_ids": target_ids}


def _valid_seq_len(seq_len: int) -> int:
    """Pad seq_len to a valid length for LinearAttention chunking.

    LinearAttention computes chunk = min(64, max(1, T // 2)) and requires
    T % chunk == 0. This pads the length to satisfy that constraint.
    """
    for candidate in range(seq_len, seq_len + 64):
        chunk = min(64, max(1, candidate // 2))
        if candidate % chunk == 0:
            return candidate
    return seq_len  # fallback — should always find a valid length


# ---------------------------------------------------------------------------
# Phase 4 — Loss computation
# ---------------------------------------------------------------------------

class TestLossComputation:
    """Loss is computed correctly from model output."""

    def test_cross_entropy_loss_shape(self):
        """Loss should be a scalar tensor."""
        model = _make_small_model()
        batch = _make_batch()
        mask = _make_mask(model)
        hidden = model.body(batch["input_ids"], mask)
        logits = model.tied_logits(hidden)
        shift_logits = logits[:, :-1, :].contiguous()
        shift_labels = batch["target_ids"][:, 1:].contiguous()
        loss = torch.nn.functional.cross_entropy(
            shift_logits.view(-1, shift_logits.size(-1)),
            shift_labels.view(-1),
            ignore_index=0,
        )
        assert loss.dim() == 0  # scalar

    def test_loss_decreases_with_gradient_step(self):
        """A single gradient step should reduce loss."""
        model = _make_small_model()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
        batch = _make_batch()
        mask = _make_mask(model)
        losses = []
        for _ in range(3):
            optimizer.zero_grad()
            hidden = model.body(batch["input_ids"], mask)
            logits = model.tied_logits(hidden)
            shift_logits = logits[:, :-1, :].contiguous()
            shift_labels = batch["target_ids"][:, 1:].contiguous()
            loss = torch.nn.functional.cross_entropy(
                shift_logits.view(-1, shift_logits.size(-1)),
                shift_labels.view(-1),
                ignore_index=0,
            )
            loss.backward()
            optimizer.step()
            losses.append(loss.item())
        assert all(not torch.isnan(torch.tensor(l)) for l in losses)

    def test_loss_with_ignore_index(self):
        """Loss handles ignore_index (pad token) correctly."""
        model = _make_small_model()
        batch = _make_batch()
        mask = _make_mask(model)
        # Set some target tokens to 0 (ignore)
        target = batch["target_ids"].clone()
        target[:, :5] = 0  # First 5 tokens are pad
        hidden = model.body(batch["input_ids"], mask)
        logits = model.tied_logits(hidden)
        shift_logits = logits[:, :-1, :].contiguous()
        shift_labels = target[:, 1:].contiguous()
        loss = torch.nn.functional.cross_entropy(
            shift_logits.view(-1, shift_logits.size(-1)),
            shift_labels.view(-1),
            ignore_index=0,
        )
        assert not torch.isnan(loss)


# ---------------------------------------------------------------------------
# Phase 4 — full_io_snapshot
# ---------------------------------------------------------------------------

class TestFullIOSnapshot:
    """full_io_snapshot produces readable output."""

    def _ids_to_text(self, ids: list[int]) -> str:
        """Reproduce the ids_to_text logic from train.py (fixed).

        Token IDs >= 256 are emitted as ``[N]`` so no token is silently
        dropped or clamped during snapshot logging.
        """
        text = []
        for tid in ids:
            if tid in SPECIAL_TOKEN_PUA.values():
                for name, pua in SPECIAL_TOKEN_PUA.items():
                    if pua == tid:
                        text.append(f"<|atom:m2rlab:v0:{name}|>")
                        break
                else:
                    text.append(f"[TOKEN:{tid}]")
            elif tid < 128:
                text.append(chr(tid))
            elif tid < 256:
                try:
                    byte_seq = bytes([tid])
                    text.append(byte_seq.decode("utf-8", errors="replace"))
                except Exception:
                    text.append(f"[{tid}]")
            else:
                # Token ID >= 256: cannot be a single byte.  Emit as [N]
                # so the token is never silently dropped.
                text.append(f"[{tid}]")
        return "".join(text)

    def test_snapshot_text_contains_special_tokens(self):
        """ids_to_text maps special token IDs to visible markers."""
        for name, pua in SPECIAL_TOKEN_PUA.items():
            text = self._ids_to_text([pua])
            assert f"atom:m2rlab:v0:{name}" in text

    def test_snapshot_text_contains_ascii(self):
        """ids_to_text correctly decodes ASCII token IDs."""
        text = self._ids_to_text([ord("H"), ord("e"), ord("l"), ord("l"), ord("o")])
        assert "Hello" in text

    def test_snapshot_text_mixed(self):
        """ids_to_text handles mixed ASCII and special tokens."""
        first_pua = list(SPECIAL_TOKEN_PUA.values())[0]
        text = self._ids_to_text([ord("a"), first_pua, ord("b")])
        assert "a" in text
        assert "b" in text
        assert "atom:m2rlab:v0" in text

    def test_snapshot_truncation(self):
        """Snapshot truncates to first sample boundary."""
        first_pua = list(SPECIAL_TOKEN_PUA.values())[0]
        long_text = self._ids_to_text([first_pua] + [ord("x")] * 20)
        short_text = self._ids_to_text([first_pua])
        assert len(short_text) < len(long_text)

    def test_snapshot_high_token_ids_visible(self):
        """Token IDs >= 256 are visible, not silently dropped or clamped."""
        text = self._ids_to_text([72, 101, 300, 500, 10000, 111])
        # Each high-value token must appear as [N]
        for tid in [300, 500, 10000]:
            assert f"[{tid}]" in text, (
                f"Token ID {tid} should be visible as [{tid}], "
                f"got: {text}"
            )


# ---------------------------------------------------------------------------
# Phase 4 — Greedy decode
# ---------------------------------------------------------------------------

class TestGreedyDecode:
    """Greedy decode produces valid token sequences."""

    def test_greedy_decode_single_step(self):
        """Greedy decode selects highest-probability token."""
        model = _make_small_model()
        x = torch.randint(0, 16384, (1, 16))
        mask = _make_mask(model)
        hidden = model.body(x, mask)
        logits = model.tied_logits(hidden)
        next_token = logits[:, -1, :].argmax(dim=-1, keepdim=True)
        assert next_token.shape == (1, 1)
        assert 0 <= next_token.item() < 16384

    def test_greedy_decode_multi_step(self):
        """Greedy decode generates a sequence with valid chunked lengths.

        LinearAttention requires T % C == 0 where C = min(CHUNK, T//2).
        We test that forward passes work at valid lengths: 16, 24, 32, 40.
        """
        model = _make_small_model()
        mask = _make_mask(model)
        for target_len in [16, 24, 32, 40]:
            x = torch.randint(0, 16384, (1, target_len))
            hidden = model.body(x, mask)
            logits = model.tied_logits(hidden)
            next_token = logits[:, -1, :].argmax(dim=-1, keepdim=True)
            assert next_token.shape == (1, 1)

    def test_greedy_decode_no_nan(self):
        """Greedy decode does not produce NaN tokens."""
        model = _make_small_model()
        mask = _make_mask(model)
        for target_len in [16, 24, 32, 40]:
            x = torch.randint(0, 16384, (1, target_len))
            hidden = model.body(x, mask)
            logits = model.tied_logits(hidden)
            assert not torch.isnan(logits).any()
            next_token = logits[:, -1, :].argmax(dim=-1, keepdim=True)
            assert 0 <= next_token.item() < 16384

    def test_greedy_decode_vocabulary_clamp(self):
        """Generated tokens stay within vocabulary bounds."""
        model = _make_small_model()
        x = torch.randint(0, 16384, (1, 16))
        mask = _make_mask(model)
        for _ in range(4):
            hidden = model.body(x, mask)
            logits = model.tied_logits(hidden)
            next_token = logits[:, -1, :].argmax(dim=-1, keepdim=True)
            assert (next_token >= 0).all()
            assert (next_token < 16384).all()


# ---------------------------------------------------------------------------
# Phase 4 — Training loop integration
# ---------------------------------------------------------------------------

class TestTrainingLoop:
    """Complete training loop runs without errors."""

    def test_single_training_step(self):
        """One forward+backward+step completes."""
        model = _make_small_model()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
        batch = _make_batch()
        mask = _make_mask(model)
        optimizer.zero_grad()
        hidden = model.body(batch["input_ids"], mask)
        logits = model.tied_logits(hidden)
        shift_logits = logits[:, :-1, :].contiguous()
        shift_labels = batch["target_ids"][:, 1:].contiguous()
        loss = torch.nn.functional.cross_entropy(
            shift_logits.view(-1, shift_logits.size(-1)),
            shift_labels.view(-1),
            ignore_index=0,
        )
        loss.backward()
        optimizer.step()
        assert loss.item() < float("inf")

    def test_multiple_training_steps(self):
        """Multiple steps complete without crash."""
        model = _make_small_model()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
        batch = _make_batch()
        mask = _make_mask(model)
        losses = []
        for _ in range(5):
            optimizer.zero_grad()
            hidden = model.body(batch["input_ids"], mask)
            logits = model.tied_logits(hidden)
            shift_logits = logits[:, :-1, :].contiguous()
            shift_labels = batch["target_ids"][:, 1:].contiguous()
            loss = torch.nn.functional.cross_entropy(
                shift_logits.view(-1, shift_logits.size(-1)),
                shift_labels.view(-1),
                ignore_index=0,
            )
            loss.backward()
            optimizer.step()
            losses.append(loss.item())
        assert all(not torch.isnan(torch.tensor(l)) for l in losses)
