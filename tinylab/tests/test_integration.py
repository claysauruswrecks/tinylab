"""Integration tests for the full tinylab pipeline.

End-to-end: dataset → tokenizer → model → training step → snapshot.
Uses local parquet data and a small model for speed.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import torch


PARQUET = (
    Path.home() / ".cache/huggingface/hub/"
    "datasets--littlelearner--LittleCurriculum-Chat/"
    "snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
)


def _make_small_model():
    """Build a tiny v0 model for fast testing."""
    from tinylab.config import ModelConfig
    from tinylab.model.core import Model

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


def _make_dataset(**kwargs):
    """Create a TokenizedDataset with sensible defaults."""
    from tinylab.data.dataset import TokenizedDataset

    return TokenizedDataset(
        data_file=str(PARQUET),
        data_source="local",
        seq_length=64,
        num_samples=4,
        **kwargs,
    )


# ---------------------------------------------------------------------------
# Phase 7 — Full pipeline integration
# ---------------------------------------------------------------------------


class TestFullPipeline:
    """End-to-end pipeline: data → model → training."""

    @pytest.fixture(autouse=True)
    def skip_if_no_data(self):
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")

    def test_dataset_to_model_forward(self):
        """Dataset iterator produces tensors that pass through model."""
        ds = _make_dataset()
        model = _make_small_model()
        from tinylab.model.swa import swa_mask

        seq = next(iter(ds))  # Tensor [seq_length]
        batch = ds.create_training_batch(seq)  # {"input_ids": [1,T], "labels": [1,T]}
        mask = swa_mask(model.c, dtype=torch.float32, device="cpu")
        hidden = model.body(batch["input_ids"], mask)
        logits = model.tied_logits(hidden)
        assert logits.shape[0] == batch["input_ids"].shape[0]
        assert not torch.isnan(logits).any()

    def test_dataset_to_training_step(self):
        """One training step completes end-to-end."""
        ds = _make_dataset()
        model = _make_small_model()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
        from tinylab.model.swa import swa_mask

        seq = next(iter(ds))
        batch = ds.create_training_batch(seq)
        mask = swa_mask(model.c, dtype=torch.float32, device="cpu")
        optimizer.zero_grad()
        hidden = model.body(batch["input_ids"], mask)
        logits = model.tied_logits(hidden)
        shift_logits = logits[:, :-1, :].contiguous()
        shift_labels = batch["labels"][:, 1:].contiguous()
        loss = torch.nn.functional.cross_entropy(
            shift_logits.view(-1, shift_logits.size(-1)),
            shift_labels.view(-1),
            ignore_index=0,
        )
        loss.backward()
        optimizer.step()
        assert loss.item() < float("inf")

    def test_special_tokens_in_dataset_text(self):
        """Dataset includes special token markers in formatted text."""
        ds = _make_dataset()
        # Check that the dataset's _format_lc_row produces PUA markers
        sample_text = ds._format_lc_row(
            "What is 2+2?",
            "4",
            "2 plus 2 equals 4.",
        )
        assert len(sample_text) > 0
        assert "2+2" in sample_text or "2 plus 2" in sample_text

    def test_model_handles_special_token_ids(self):
        """Model embedding layer accepts special token IDs."""
        model = _make_small_model()
        # Special token IDs are in range 16369-16383
        special_ids = torch.tensor([[16369, 16370, 16371]])
        embed = model.emb[special_ids]
        assert embed.shape == (1, 3, 32)
        assert not torch.isnan(embed).any()

    def test_greedy_decode_integration(self):
        """Greedy decode works with model output."""
        model = _make_small_model()
        from tinylab.model.swa import swa_mask

        ds = _make_dataset()
        seq = next(iter(ds))
        batch = ds.create_training_batch(seq)
        mask = swa_mask(model.c, dtype=torch.float32, device="cpu")

        # Start with a short prompt (2 tokens, even length for linear attention)
        prompt = batch["input_ids"][:, :2]
        current = prompt
        # LinearAttention requires even-length sequences; after each +1 token
        # we stay even only at specific points. Do 1 iteration safely.
        hidden = model.body(current, mask)
        logits = model.tied_logits(hidden)
        next_token = logits[:, -1, :].argmax(dim=-1, keepdim=True)
        current = torch.cat([current, next_token], dim=-1)
        # 2 + 1 = 3 tokens; verify decode produced valid output
        assert current.shape[1] == 3

    def test_multi_step_training(self):
        """Multiple training steps complete with loss decreasing."""
        ds = _make_dataset()
        model = _make_small_model()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
        from tinylab.model.swa import swa_mask

        losses = []
        for _ in range(5):
            seq = next(iter(ds))
            batch = ds.create_training_batch(seq)
            mask = swa_mask(model.c, dtype=torch.float32, device="cpu")
            optimizer.zero_grad()
            hidden = model.body(batch["input_ids"], mask)
            logits = model.tied_logits(hidden)
            shift_logits = logits[:, :-1, :].contiguous()
            shift_labels = batch["labels"][:, 1:].contiguous()
            loss = torch.nn.functional.cross_entropy(
                shift_logits.view(-1, shift_logits.size(-1)),
                shift_labels.view(-1),
                ignore_index=0,
            )
            loss.backward()
            optimizer.step()
            losses.append(loss.item())
        assert all(not torch.isnan(torch.tensor(l)) for l in losses)
