"""Single name list for models, tokenizers, sweep axes, and components.

Other modules import this file. They do not copy these tuples.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Family:
    name: str
    tokenizer: str  # "amx_bpe" or "unicode"
    trainable: bool = True


# Order is the smoke order and the CLI order.
FAMILIES: tuple[Family, ...] = (
    Family("v0", "amx_bpe"),
    Family("v0-allswa", "amx_bpe"),
    Family("v0-allswa-1l", "amx_bpe"),
    Family("v0-allswa-2l", "amx_bpe"),
    Family("v0-allswa-2l-d128", "amx_bpe"),
    Family("v0-allswa-2l-d192", "amx_bpe"),
    Family("v0-allswa-2l-f1024", "amx_bpe"),
    Family("v0-allswa-2l-w128", "amx_bpe"),
    Family("v0-allswa-2l-w128-f1024", "amx_bpe"),
    Family("v0-allswa-2l-w64", "amx_bpe"),
    Family("v0-allswa-3l", "amx_bpe"),
    Family("v0-allswa-3l-w128", "amx_bpe"),
    Family("v0-allswa-4l", "amx_bpe"),
    Family("v0-allswa-6l-d192", "amx_bpe"),
    Family("v0-d192", "amx_bpe"),
    Family("v0-coconut", "amx_bpe"),
    Family("v0-fprm", "amx_bpe"),
    Family("v0-looped-sandwich", "amx_bpe"),
    Family("v0-rlt", "amx_bpe"),
    Family("v1", "unicode"),
    Family("v2", "unicode"),
    Family("hybrid", "unicode"),
    Family("lotus", "unicode"),
    Family("codi", "unicode"),
    Family("simcot", "unicode"),
    Family("composition", "unicode"),
    Family("best-block", "unicode", trainable=False),
    Family("chain-pool", "unicode", trainable=False),
    Family("spec-router", "unicode", trainable=False),
    Family("ultra", "unicode", trainable=False),
)

# Axes copied from the old grid YAML files. Do not invent new values.
AXES: dict[str, tuple] = {
    "n_layers": (1, 2, 3, 4, 6),
    "d_model": (128, 192, 256, 512),
    "window": (64, 128, 256),
    "d_ff": (512, 1024),
    "latent_tokens": (2, 4, 8),
    "lr": (0.0001, 0.0003, 0.001),
    "readout": ("tied", "factorized"),
    "encoder_layers": (1, 2),
    "decoder_layers": (1, 2),
}

# Which axes a generated grid may cross for that family.
# The smoke profile ignores this table and emits one row per trainable family.
FAMILY_AXES: dict[str, tuple[str, ...]] = {
    "v0": ("n_layers", "d_model", "window", "lr"),
    "v1": ("n_layers", "d_model", "window", "d_ff", "lr"),
    "v2": ("n_layers", "d_model", "d_ff", "lr"),
    "hybrid": ("n_layers", "d_model", "window", "d_ff"),
    "v0-coconut": ("n_layers", "d_model", "latent_tokens"),
    "v0-looped-sandwich": ("n_layers", "d_model"),
    "v0-rlt": ("readout", "encoder_layers", "decoder_layers"),
    "lotus": ("n_layers", "window"),
    "codi": ("n_layers", "window"),
    "simcot": ("n_layers", "window"),
    "composition": ("n_layers", "window"),
}

# Names already present in suite 14 or suite 16. Do not add a timer here.
COMPONENTS: tuple[str, ...] = (
    "swa_block",
    "linear_attention_block",
    "rmsnorm",
    "scalar_rmsnorm",
    "bottleneck_ffn",
    "qk_norm",
    "casted_linear",
    "vectorized_linear_attention",
    "banded_swa",
    "spectral_normed_linear",
    "pool_attention",
    "mor_router",
    "loop_block",
    "adaptive_softmax_head",
)

SMOKE_TOKENS = 1_000_000
SMOKE_SEQ_LEN = 1024


def family_by_name(name: str) -> Family:
    for family in FAMILIES:
        if family.name == name:
            return family
    raise KeyError(name)


def trainable_names() -> tuple[str, ...]:
    return tuple(f.name for f in FAMILIES if f.trainable)


def tokenizer_for(name: str) -> str:
    return family_by_name(name).tokenizer


def uses_bpe(name: str) -> bool:
    return tokenizer_for(name) == "amx_bpe"
