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
# YAML key for d_ff is "dff". The generator maps that name.
AXES: dict[str, tuple] = {
    "n_layers": (1, 2, 3, 4, 6, 12),
    "d_model": (128, 192, 256, 512),
    "window": (64, 128, 256),
    "d_ff": (512, 1024),
    "latent_tokens": (2, 4, 8),
    "lr": (0.0003, 0.0001, 0.0005, 0.001),
    "readout": ("tied", "factorized"),
    "encoder_layers": (1, 2),
    "decoder_layers": (1, 2),
    "seq_len": (4096, 512, 1024),
    "prelude_layers": (2, 4),
    "core_blocks": (2, 4),
    "loop_r": (2, 4, 8, 12, 24),
    "coda_layers": (2, 4),
    "sliding_window": (32,),
    "moe_routing": (True,),
    "reasoning_mode": (True,),
}

# Which axes a generated grid may cross for that family.
# One row per axis value. Other axes stay at the first value.
# The smoke profile ignores this table and emits one row per trainable family.
FAMILY_AXES: dict[str, tuple[str, ...]] = {
    "v0": ("n_layers", "d_model", "window", "lr", "seq_len", "reasoning_mode"),
    "v1": ("n_layers", "d_model", "window", "d_ff", "lr", "seq_len", "reasoning_mode"),
    "v2": ("n_layers", "d_model", "d_ff", "window", "lr", "seq_len"),
    "hybrid": ("n_layers", "d_model", "window", "d_ff", "lr", "seq_len"),
    "v0-coconut": ("n_layers", "d_model", "latent_tokens", "lr", "seq_len"),
    "v0-looped-sandwich": (
        "n_layers",
        "d_model",
        "seq_len",
        "lr",
        "prelude_layers",
        "core_blocks",
        "loop_r",
        "coda_layers",
        "moe_routing",
    ),
    "v0-rlt": ("readout", "encoder_layers", "decoder_layers", "sliding_window"),
    "lotus": ("n_layers", "window"),
    "codi": ("n_layers", "window"),
    "simcot": ("n_layers", "window"),
    "composition": ("n_layers", "window"),
}

# Fields that must ride with a flag. Copied from old grids. Not new sweeps.
FLAG_FIELDS: dict[str, dict] = {
    "reasoning_mode": {
        "thought_min_length": 4,
        "thought_max_length": 16,
        "reinforcement_weight": 0.01,
    },
}

# Dataset paths already used by the old grids. Do not add a new path here.
DATA_FILES: tuple[str, ...] = (
    "~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet",
    "m2r/data/synthetic_worked.jsonl",
)

# Flags the trainer already reads. Values are copied from the old grids.
MODEL_FIELDS: dict[str, dict] = {
    "v0-coconut": {"coconut": True},
    "v0-fprm": {
        "fprm": True,
        "d_model": 128,
        "n_layers": 2,
        "fp_thresh": 0.0001,
        "max_iter": 64,
        "training_mode": "det",
        "stepsize": 0.01,
        "stepsize_decay": 0.99,
        "decay_patience": 3,
        "init_std": 0.02,
    },
    "v0-rlt": {"d_model": 128, "n_layers": 2},
}

# Paired rows copied from experiments.yaml. One-factor sweeps do not build these pairs.
COMBOS: tuple[dict, ...] = (
    {
        "name": "allswa-6l",
        "model": "v0-allswa",
        "dtype": "bf16",
        "seq_len_cap": 4096,
        "tokens_per_step": 16384,
        "lr": 0.0005,
        "warmup": 200,
    },
    {
        "name": "looped-2-4-2-r12",
        "model": "v0-looped-sandwich",
        "prelude_layers": 2,
        "core_blocks": 4,
        "loop_r": 12,
        "coda_layers": 2,
        "dtype": "bf16",
        "seq_len_cap": 4096,
        "tokens_per_step": 16384,
        "lr": 0.0005,
        "warmup": 200,
    },
    {
        "name": "looped-2-2-2-r24",
        "model": "v0-looped-sandwich",
        "prelude_layers": 2,
        "core_blocks": 2,
        "loop_r": 24,
        "coda_layers": 2,
        "dtype": "bf16",
        "seq_len_cap": 4096,
        "tokens_per_step": 16384,
        "lr": 0.0005,
        "warmup": 200,
    },
)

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
GRID_TOKENS = 20_000_000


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
