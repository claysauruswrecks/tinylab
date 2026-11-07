"""Shared pytest fixtures for tinylab tests."""

from __future__ import annotations

import glob
import os

import torch

import pytest

from tinylab.config import ModelConfig
from tinylab.model.swa import swa_mask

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
