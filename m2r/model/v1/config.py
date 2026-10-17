#!/usr/bin/env python3
"""V1 model configuration overrides.

Extends ModelConfig with v1-specific defaults for the v1 improvements:
- Banded sliding window attention (banded_swa)
- Vectorized linear attention (vectorized_lin)
- Bottleneck FFN with latent swap
- QK normalization
- CastedLinear
- Spectral norm

Layer type validation is extended to include the v1 layer types.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Tuple

from ...config import ModelConfig


@dataclass(init=False)
class V1Config(ModelConfig):
    """V1 model configuration with improvements.

    Inherits from ModelConfig and adds v1-specific parameters.
    Layer types include v1-specific entries: "banded_swa" and "vectorized_lin".

    Default layer configuration alternates banded_swa and vectorized_lin:
        (banded_swa, vectorized_lin, banded_swa, vectorized_lin,
         banded_swa, vectorized_lin)
    """
    # Layer types: banded_swa instead of swa, vectorized_lin instead of lin
    layer_types: Tuple[str, ...] = field(default_factory=lambda: (
        "banded_swa", "vectorized_lin",
        "banded_swa", "vectorized_lin",
        "banded_swa", "vectorized_lin",
    ))

    # V1 was designed for Unicode tokenizer with 16k vocab
    # (Overrides ModelConfig default of 131072 which is for BPE/AMX)
    vocab_size: int = 16384

    # QK normalization: enabled for both attention types
    qk_norm: bool = True

    # Bottleneck FFN: enabled
    bottleneck_ffn: bool = True
    latent_dim: int = 128  # Half of d_model=256

    # CastedLinear: enabled for all Linear layers
    casted_linear: bool = True

    # Spectral norm: enabled for all Linear layers
    spectral_norm: bool = True

    # QK normalization epsilon
    qk_norm_eps: float = 1e-6

    # Spectral norm max_val
    spectral_max_val: float = 1.0

    def model_post_init(self, __context) -> None:
        """Validate v1-specific parameters, including extended layer types."""
        # Manual equivalent of super().__post_init__() that accepts v1 layer types
        object.__setattr__(self, 'layer_types', tuple(self.layer_types))
        object.__setattr__(self, 'moe_layers', tuple(self.moe_layers))

        # Auto-regenerate layer_types to match n_layers when they disagree.
        # This lets the catalog sweep n_layers independently without
        # requiring layer_types to be set explicitly.
        # Pattern: alternate banded_swa and vectorized_lin, starting with banded_swa.
        if len(self.layer_types) != self.n_layers:
            object.__setattr__(
                self, 'layer_types',
                tuple(
                    ("banded_swa", "vectorized_lin")[(i % 2)] for i in range(self.n_layers)
                ),
            )

        # Validate layer count (now guaranteed to match)
        if len(self.layer_types) != self.n_layers:
            raise ValueError(
                f"{len(self.layer_types)} layer_types for n_layers={self.n_layers}"
            )

        # Validate layer types — accept both v0 and v1 types
        valid_types = {"swa", "lin", "banded_swa", "vectorized_lin"}
        if set(self.layer_types) - valid_types:
            raise ValueError(f"unknown layer type in {self.layer_types}")

        # Validate readout
        if self.readout not in ("factorized", "tied"):
            raise ValueError(
                f"unknown readout {self.readout!r}, expected 'factorized' or 'tied'"
            )

        # Validate logit_bias
        if self.logit_bias not in ("none", "unigram"):
            raise ValueError(
                f"unknown logit_bias {self.logit_bias!r}, expected 'none' or 'unigram'"
            )

        if self.logit_bias != "none" and self.readout != "tied":
            raise ValueError(
                "logit_bias applies to the flat tied readout; set readout: tied"
            )

        # MoE validation (unchanged from parent)
        if not self.n_experts:
            object.__setattr__(self, 'moe_layers', ())
        if self.n_experts:
            if not self.d_ff_e:
                if self.d_ff % self.k_experts:
                    raise ValueError(
                        f"d_ff {self.d_ff} is not divisible by k_experts "
                        f"{self.k_experts}; set d_ff_e explicitly"
                    )
                object.__setattr__(self, 'd_ff_e', self.d_ff // self.k_experts)
            if self.k_experts * self.d_ff_e != self.d_ff:
                raise ValueError(
                    f"k_experts * d_ff_e = {self.k_experts * self.d_ff_e} but "
                    f"d_ff is {self.d_ff}"
                )
            if self.act not in ("relu2", "silu"):
                raise ValueError(f"unknown act {self.act!r}")

        # V1-specific validations
        if self.qk_norm and self.d_head % 32 != 0:
            raise ValueError(
                f"QK norm requires d_head divisible by 32, got {self.d_head}"
            )
        if self.bottleneck_ffn and self.latent_dim >= self.d_model:
            # Auto-adjust latent_dim to fit within d_model
            orig_latent = self.latent_dim
            object.__setattr__(self, 'latent_dim', self.d_model // 2)
            if self.latent_dim < 32:
                raise ValueError(
                    f"V1 bottleneck requires d_model >= 64 (got {self.d_model})"
                )
            print(f"V1 latent_dim auto-adjusted: {orig_latent} -> {self.latent_dim}")
        if self.casted_linear and self.spectral_norm:
            # Can't use both casted_linear and spectral_norm on the same layer
            # Spectral norm wraps the Linear, casted_linear replaces it
            object.__setattr__(self, 'spectral_norm', False)
