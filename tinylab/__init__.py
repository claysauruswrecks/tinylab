"""TinyLab — Tiny causal LM built for single-core AMX training.

v0 architecture recreated from vendor/amx-reasoning-v1-instruct/tinylab/
Source: https://huggingface.co/amx-reasoning-v1-instruct

Architecture (v0):
- d_model=256, n_layers=6
- layer_types = [swa, lin, swa, lin, swa, lin]
- Sliding-window attention (256-token chunks) + gated linear attention
- Tied embeddings, 131k vocab, GLU MLP
- ~3.3M active params, 15 MB bf16

Usage:
    from tinylab.config import ModelConfig
    from tinylab.model.core import Model

    cfg = ModelConfig()          # v0 defaults
    model = Model(cfg)           # build
"""

from __future__ import annotations

__version__ = "0.1.0"
