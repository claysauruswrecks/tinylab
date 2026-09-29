"""M2R — Tiny causal LM built for single-core AMX training.

v0 architecture recreated from vendor/amx-reasoning-v1-instruct/m2r/
Source: https://huggingface.co/amx-reasoning-v1-instruct

Architecture (v0):
- d_model=256, n_layers=6
- layer_types = [swa, lin, swa, lin, swa, lin]
- Sliding-window attention (256-token chunks) + gated linear attention
- Tied embeddings, 131k vocab, GLU MLP
- ~3.3M active params, 15 MB bf16

Usage:
    from m2r.config import ModelConfig
    from m2r.model.core import Model

    cfg = ModelConfig()          # v0 defaults
    model = Model(cfg)           # build
"""

__version__ = "0.0.0"

# Ensure submodules are loadable
from m2r import model  # noqa: F401
