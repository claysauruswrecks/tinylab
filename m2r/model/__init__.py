"""Model architecture for M2R — tiny causal LM with hybrid linear/SWA attention."""

from m2r.model.core import Model
from m2r.model.core import swa_mask
from m2r.config import ModelConfig

__all__ = ["Model", "swa_mask", "ModelConfig"]
