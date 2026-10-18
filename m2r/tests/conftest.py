"""Add m2r/ to sys.path so 'import m2r' works from tests/.

The package lives at m2r/m2r/, so m2r/ must be on sys.path.
"""

from __future__ import annotations
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

"""Shared pytest fixtures for m2r tests."""

import torch

import pytest

from m2r.config import ModelConfig
from m2r.model.swa import swa_mask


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
