"""Shared pytest fixtures for tinylab tests."""

from __future__ import annotations

import glob
import os

import torch

import pytest

from tinylab.config import ModelConfig
from tinylab.model.swa import swa_mask

# ---------------------------------------------------------------------------
# Dummy dataset fixture for neg_prob tests
# ---------------------------------------------------------------------------


class _DummyDataset(torch.utils.data.Dataset):
    """Minimal dataset that yields fixed sequences for create_neg_prob tests."""

    def __init__(self, num_seqs=20, seq_len=64):
        self.num_seqs = num_seqs
        self.seq_len = seq_len

    def __len__(self):
        return self.num_seqs

    def __getitem__(self, idx):
        # Token 0 appears most, token 1 less, rest rare
        if idx < 10:
            return torch.randint(0, 2, (self.seq_len,))
        else:
            return torch.randint(2, 10, (self.seq_len,))


@pytest.fixture
def dummy_dataset():
    """Returns a small dataset for create_neg_prob integration tests."""
    return _DummyDataset(num_seqs=20, seq_len=64)

# ---------------------------------------------------------------------------
# Checkpoint loading helpers for integration/leak tests
# ---------------------------------------------------------------------------

_CHECKPOINT_DIR = os.path.join(os.path.dirname(__file__), '..', 'checkpoints')


def find_checkpoint(pattern: str) -> str | None:
    """Find a checkpoint file matching *pattern* in the checkpoints/ dir.

    Returns the absolute path of the newest match, or None when nothing
    matches.
    """
    search_dir = os.path.join(os.path.dirname(__file__), '..', 'checkpoints')
    matches = sorted(glob.glob(os.path.join(search_dir, pattern)),
                     key=os.path.getmtime, reverse=True)
    return matches[0] if matches else None


def pytest_addoption(parser):
    """Add ``--verify`` flag for assertion-based mode."""
    parser.addoption(
        '--verify',
        action='store_true',
        default=False,
        help='Run assertion-based verification checks (default: leak-test print mode)',
    )


@pytest.fixture
def config():
    """Default ModelConfig for tests."""
    return ModelConfig(
        d_model=256,
        n_layers=6,
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=256,
        d_state=32,
        d_ff=640,
        vocab_size=16384,
    )


@pytest.fixture
def mask(config):
    """Sliding window attention mask for config."""
    return swa_mask(config)


@pytest.fixture
def x():
    """Random tensor [2, 64, 256] for testing forward passes."""
    return torch.randn(2, 64, 256)
