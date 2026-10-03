"""Factory for minimal model configurations — rapid benchmarking only.

Returns a small, valid config for each model type so that grid bench and
compose bench can instantiate every model in under 10 seconds.

Usage::

    from m2r.bench.utils.min_cfg_factory import _min_cfg

    cfg = _min_cfg("model")          # vanilla ModelConfig
    v1_cfg = _min_cfg("V1Model")     # V1Config
    coco_cfg = _min_cfg("CoconutModel")
    ...
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from ...config import ModelConfig
from ...model.v1.config import V1Config

# ---------------------------------------------------------------------------
# Base configs — validated defaults (passed post_init checks)
# ---------------------------------------------------------------------------

# Vanilla ModelConfig: d_model=32, n_layers=2, layer_types=('swa','swa')
# vocab_size=64 keeps the embedding small.
_MIN_MODEL = ModelConfig(
    d_model=32,
    n_layers=2,
    layer_types=("swa", "swa"),
    q_heads=4,
    d_head=8,
    kv_heads=4,
    rms_eps=1e-5,
    vocab_size=64,
)

# V1Config: d_head must be >= 32 and divisible by 32; latent_dim < d_model.
# Uses defaults for layer_types (6 entries) so n_layers must be 6.
_MIN_V1 = V1Config(
    d_model=256,
    n_layers=6,
    q_heads=4,
    d_head=32,
    kv_heads=4,
    latent_dim=128,
    vocab_size=64,
)

# ---------------------------------------------------------------------------
# Model-specific overrides
# ---------------------------------------------------------------------------

@dataclass
class _CompositionOverride:
    n_rounds: int = 1
    n_experts: int = 2
    n_blocks: int = 1


@dataclass
class _RLTOverride:
    encoder_layers: int = 1
    decoder_layers: int = 1
    sliding_window: int = 32


@dataclass
class _SimCoTOverride:
    n_layers: int = 1
    d_mem: int = 16


@dataclass
class _CoconutOverride:
    n_layers: int = 1
    latent_tokens: int = 1


@dataclass
class _ChainPoolOverride:
    pool_stride: int = 4


@dataclass
class _SpecRouterOverride:
    n_experts: int = 4
    temperature: float = 0.1


@dataclass
class _BestBlockOverride:
    eps: float = 1e-8


@dataclass
class _UltraOverride:
    eps: float = 1e-8


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def _min_cfg(name: str) -> Union[ModelConfig, V1Config]:
    """Return a minimal, valid config for the named model type.

    Args:
        name: Model type key. One of the 16 model names below.

    Returns:
        A ``ModelConfig`` or ``V1Config`` instance that can instantiate
        the named model without any further overrides.

    Raises:
        ValueError: If *name* is not a recognised model type.
    """
    # -- V1Model is the only non-ModelConfig --
    if name == "V1Model":
        return _MIN_V1

    # -- Base ModelConfig copy --
    cfg = ModelConfig(
        d_model=32,
        n_layers=2,
        layer_types=("swa", "swa"),
        q_heads=4,
        d_head=8,
        kv_heads=4,
        rms_eps=1e-5,
        vocab_size=64,
    )

    # -- Model-specific overrides (applied to config fields) --
    overrides = {
        # Standard model — no overrides needed
        "model": {},
        # CoconutModel: n_layers, latent_tokens
        "CoconutModel": {"n_layers": 1, "layer_types": ("swa",)},
        # CodiModel — standard
        "CodiModel": {},
        # SimCoTModel: n_layers, d_mem (d_mem handled separately)
        "SimCoTModel": {"n_layers": 1, "layer_types": ("swa",)},
        # CompositionModel: n_rounds, n_experts, n_blocks (handled at
        # model instantiation time, not config)
        "CompositionModel": {},
        # RLTModel: encoder_layers, decoder_layers (handled at model
        # instantiation time)
        "RLTModel": {},
        # FPRMModel — standard
        "FPRMModel": {},
        # SandwichModel — standard
        "SandwichModel": {},
        # ChainPoolModel: pool_stride (handled at model instantiation)
        "ChainPoolModel": {},
        # LotusModel — standard
        "LotusModel": {},
        # SpecRouterModel: n_experts (handled at model instantiation)
        "SpecRouterModel": {},
        # BestBlockModel: MoE
        "BestBlockModel": {
            "n_experts": 8,
            "k_experts": 4,
            "moe_layers": (0, 1),
        },
        # UltraModel: MoE
        "UltraModel": {
            "n_experts": 16,
            "k_experts": 4,
            "moe_layers": (0, 1),
        },
    }

    model_overrides = overrides.get(name)
    if model_overrides is None:
        raise ValueError(
            f"Unknown model type {name!r}. "
            f"Supported: {list(overrides.keys())}"
        )

    # Apply overrides via the config's model() method where available,
    # or direct field assignment for simple cases.
    for key, val in model_overrides.items():
        setattr(cfg, key, val)

    return cfg


def _min_cfg_with_kwargs(
    name: str,
) -> Union[ModelConfig, V1Config, dict]:
    """Return config **and** model-level keyword overrides.

    Some models have parameters that live on the model (e.g.
    CompositionModel.n_rounds, RLTModel.encoder_layers) and cannot be
    expressed on ModelConfig.  This function returns a tuple
    ``(config, model_kwargs)`` for use in bench code.

    Returns:
        ``(config_dict, model_kwargs)`` — both are dicts ready to unpack.
    """
    cfg = _min_cfg(name)

    model_kwargs: dict = {}

    if name == "CoconutModel":
        model_kwargs["n_layers"] = 1
        model_kwargs["latent_tokens"] = 1
    elif name == "SimCoTModel":
        model_kwargs["n_layers"] = 1
        model_kwargs["d_mem"] = 16
    elif name == "CompositionModel":
        model_kwargs["n_rounds"] = 1
        model_kwargs["n_experts"] = 2
        model_kwargs["n_blocks"] = 1
    elif name == "RLTModel":
        model_kwargs["encoder_layers"] = 1
        model_kwargs["decoder_layers"] = 1
        model_kwargs["sliding_window"] = 32
    elif name == "ChainPoolModel":
        model_kwargs["pool_stride"] = 4
    elif name == "SpecRouterModel":
        model_kwargs["n_experts"] = 4
        model_kwargs["temperature"] = 0.1
    elif name == "BestBlockModel":
        model_kwargs["eps"] = 1e-8
    elif name == "UltraModel":
        model_kwargs["eps"] = 1e-8
    # All other models take no extra kwargs.

    cfg_dict = {
        "d_model": cfg.d_model,
        "n_layers": cfg.n_layers,
        "layer_types": cfg.layer_types,
        "q_heads": cfg.q_heads,
        "d_head": cfg.d_head,
        "kv_heads": cfg.kv_heads,
        "rms_eps": cfg.rms_eps,
        "vocab_size": cfg.vocab_size,
        "n_experts": getattr(cfg, "n_experts", 0),
        "k_experts": getattr(cfg, "k_experts", 0),
        "moe_layers": tuple(getattr(cfg, "moe_layers", ())),
    }

    return cfg_dict, model_kwargs
