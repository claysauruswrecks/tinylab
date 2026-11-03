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
    "yarn_rope",
    "nope_attention",
    "glu_mlp",
    "moe_mlp",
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


@dataclass(frozen=True)
class SuiteSpec:
    key: str
    label: str
    module: str
    kind: str  # "runner" or "cli"
    measures: str


# One list. The runner and discover_suites() read this. Do not copy it.
# kind="runner" is the unified pass. kind="cli" is a script with a measurement
# the runner does not replace. Do not delete a cli entry.
SUITES: tuple[SuiteSpec, ...] = (
    SuiteSpec(
        "grid",
        "Suite 1 (Grid):",
        "grid_bench",
        "runner",
        "v0 vs v1 seq_len x batch_size throughput",
    ),
    SuiteSpec(
        "certification",
        "Suite 2 (Certification):",
        "certification",
        "runner",
        "tokenizer training on the analysis set",
    ),
    SuiteSpec(
        "bpe",
        "Suite 3 (BPE):",
        "bpe_vulnerability",
        "runner",
        "BPE boundary split, collision, inflation",
    ),
    SuiteSpec(
        "model_architecture",
        "Suite 4 (Model Arch):",
        "model_architecture",
        "runner",
        "forward and backward for each model class",
    ),
    SuiteSpec(
        "training_methods",
        "Suite 5 (Training):",
        "training_methods",
        "runner",
        "STaR, TPT, Quiet-STaR, GRPO, CriticFreeRL",
    ),
    SuiteSpec(
        "optimization_features",
        "Suite 6 (Optimization):",
        "optimization_features",
        "runner",
        "checkpointing, rope loop, bf16, depth sampling",
    ),
    SuiteSpec(
        "loss_functions",
        "Suite 7 (Loss):",
        "loss_functions",
        "runner",
        "cross-entropy vs adaptive softmax",
    ),
    SuiteSpec(
        "elicitation",
        "Suite 8 (Elicitation):",
        "elicitation",
        "runner",
        "trace generation, filter, retrain",
    ),
    SuiteSpec(
        "moe_routing",
        "Suite 9 (MoE Routing):",
        "moe_routing",
        "runner",
        "MoEMLP and MoRRouter load balance",
    ),
    SuiteSpec(
        "loop_block",
        "Suite 10 (LoopBlock):",
        "loop_block",
        "runner",
        "LoopBlock depth sweep",
    ),
    SuiteSpec(
        "v2_model",
        "Suite 11 (V2+Hybrid):",
        "v2_hybrid",
        "runner",
        "V2Model and HybridModel training",
    ),
    SuiteSpec(
        "precision_scan",
        "Suite 12 (Precision):",
        "precision_scan",
        "runner",
        "fp32, bf16, fp16 loss",
    ),
    SuiteSpec(
        "speed_benchmark",
        "Suite 13 (Speed):",
        "speed_benchmark",
        "runner",
        "V1Model forward and backward by layer count",
    ),
    SuiteSpec(
        "component_benchmarks",
        "Suite 14 (Components):",
        "component_benchmarks",
        "runner",
        "v0 block forward time",
    ),
    SuiteSpec(
        "data_pipeline",
        "Suite 15 (Data Pipeline):",
        "data_pipeline",
        "runner",
        "byte tokenizer, closed vocab, window cache",
    ),
    SuiteSpec(
        "four_axis_component",
        "Suite 16 (4-Axis):",
        "four_axis_component",
        "runner",
        "throughput, loss, cache, TPS/LPS",
    ),
    SuiteSpec(
        "composed_models",
        "Suite 17 (Composed):",
        "composed_models",
        "runner",
        "BestBlock, ChainPool, SpecRouter, Ultra",
    ),
    SuiteSpec(
        "training_grid",
        "Suite 18 (Training Grid):",
        "training_grid",
        "runner",
        "short train of base and composed models",
    ),
    SuiteSpec(
        "model_variants_bench",
        "Suite 20 (Model Variants):",
        "model_variants_bench",
        "runner",
        "15 model families x 4 axes",
    ),
    SuiteSpec(
        "moe_routing_quality",
        "Suite 21 (MoE Routing):",
        "moe_routing_quality",
        "runner",
        "MoE routing quality: balance, entropy, latency",
    ),
    SuiteSpec(
        "loop_block_scaling",
        "Suite 22 (LoopBlock Scaling):",
        "loop_block_scaling",
        "runner",
        "LoopBlock scaling: depth, throughput, memory",
    ),
    SuiteSpec(
        "speed_scaling",
        "Suite 23 (Speed Scaling):",
        "speed_scaling",
        "runner",
        "Speed scaling across model sizes",
    ),
    SuiteSpec("bench_layers", "CLI layers:", "bench_layers", "cli", "v0 component latency"),
    SuiteSpec(
        "component_bench_all",
        "Suite 24 (All Components):",
        "component_bench_all",
        "runner",
        "All v0/v1/architecture/context-extension component latencies",
    ),
    SuiteSpec(
        "bench_speed",
        "CLI speed:",
        "bench_speed",
        "cli",
        "v0 vs v1 training-step timing",
    ),
    SuiteSpec(
        "bench_v1",
        "CLI v1:",
        "bench_v1",
        "cli",
        "v1 component latency and v0 float match",
    ),
    SuiteSpec(
        "bench_v1_model",
        "CLI v1 model:",
        "bench_v1_model",
        "cli",
        "V1Model vs v0 full forward and backward",
    ),
    SuiteSpec(
        "bench_v1_tokenizers",
        "CLI tokenizers:",
        "bench_v1_tokenizers",
        "cli",
        "checkpoint compare of BPE and unicode runs",
    ),
    SuiteSpec(
        "model_bench",
        "CLI model bench:",
        "model_bench",
        "cli",
        "composed model end-to-end pass",
    ),
    SuiteSpec(
        "model_variants",
        "CLI variants:",
        "model_variants",
        "cli",
        "serial CPU compare of v0 and v1 blocks",
    ),
)

# Analysis tokenizers. The train grid does not use this tuple.
# amx_bpe stays here so the paper tokenizer is not dropped from analysis.
ANALYSIS_TOKENIZERS: tuple[str, ...] = (
    "unicode",
    "amx_bpe",
    "byte_only",
    "closed_vocab",
)

# Builder key, catalog family name. Copied from suite 4. Do not drop a class.
ARCH_BUILDERS: tuple[tuple[str, str], ...] = (
    ("v0", "v0"),
    ("v1", "v1"),
    ("v2", "v2"),
    ("hybrid", "hybrid"),
    ("sandwich", "v0-looped-sandwich"),
    ("composition", "composition"),
    ("rlt", "v0-rlt"),
    ("coconut", "v0-coconut"),
    ("lotus", "lotus"),
    ("codi", "codi"),
    ("simcot", "simcot"),
    ("fprm", "v0-fprm"),
    ("best_block", "best-block"),
    ("chain_pool", "chain-pool"),
    ("spec_router", "spec-router"),
    ("ultra", "ultra"),
)

# Copied from suite 18. model is the builder key the suite already switches on.
# catalog_family is the catalog name. Dry-run still uses 1024 tokens.
BENCH_TRAIN_ROWS: tuple[dict, ...] = (
    {
        "name": "v0-small",
        "model": "v0",
        "catalog_family": "v0",
        "d_model": 32,
        "n_layers": 2,
        "seq_len": 128,
        "batch_size": 32,
    },
    {
        "name": "v1-small",
        "model": "v1",
        "catalog_family": "v1",
        "d_model": 32,
        "n_layers": 2,
        "seq_len": 128,
        "batch_size": 32,
    },
    {
        "name": "v1-medium",
        "model": "v1",
        "catalog_family": "v1",
        "d_model": 64,
        "n_layers": 4,
        "seq_len": 128,
        "batch_size": 16,
    },
    {
        "name": "ultra-small",
        "model": "ultra",
        "catalog_family": "ultra",
        "d_model": 32,
        "n_layers": 2,
        "seq_len": 128,
        "batch_size": 32,
    },
    {
        "name": "best_block-small",
        "model": "best_block",
        "catalog_family": "best-block",
        "d_model": 32,
        "n_layers": 2,
        "seq_len": 128,
        "batch_size": 32,
    },
    {
        "name": "composition-small",
        "model": "composition",
        "catalog_family": "composition",
        "d_model": 32,
        "n_layers": 2,
        "seq_len": 128,
        "batch_size": 32,
    },
)


def runner_suites() -> tuple[SuiteSpec, ...]:
    return tuple(spec for spec in SUITES if spec.kind == "runner")


def cli_suites() -> tuple[SuiteSpec, ...]:
    return tuple(spec for spec in SUITES if spec.kind == "cli")
