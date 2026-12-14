"""Typed struct for experiment definitions loaded from YAML config.

Used by ``bench/runners/launch.py`` to replace bare ``dict[str, Any]``
for experiment definitions.  All fields are optional because YAML
experiments may only define a subset of keys.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ExperimentDef:
    """A single experiment definition from an experiments YAML file.

    All fields are optional (default None/empty) because YAML experiments
    may only define a subset of keys.  Fields that are True/empty-string
    by default are initialized to their falsy value so callers can use
    ``if exp.coconut:`` idiomatically.
    """

    # Required
    name: str = ""
    model: str = ""

    # Training hyperparameters
    lr: float | None = None
    warmup: int | None = None
    weight_decay: float | None = None
    grad_clip: float | None = None
    dtype: str | None = None
    training_mode: str | None = None
    stepsize: float | None = None
    stepsize_decay: float | None = None
    decay_patience: int | None = None
    init_std: float | None = None

    # Architecture
    d_model: int | None = None
    n_layers: int | None = None
    encoder_layers: int | None = None
    decoder_layers: int | None = None
    readout: str | None = None
    dff: int | None = None
    window: int | None = None
    d_state: int | None = None
    act: str | None = None
    layer_types: list[str] | None = None
    sliding_window: int | None = None

    # Data
    total_tokens: int | None = None
    tokens_per_step: int | None = None
    batch_size: int | None = None
    seq_len: int | None = None
    seq_len_cap: int | None = None
    data_source: str | None = None
    data_file: str | None = None
    tokenizer_type: str | None = None

    # Model structure
    prelude_layers: int | None = None
    core_blocks: int | None = None
    loop_r: int | None = None
    coda_layers: int | None = None

    # MoE
    moe_routing: bool = False
    moe_routes: int | None = None

    # Coconut (v0-coconut)
    coconut: bool = False
    latent_tokens: int | None = None

    # FPRM (v0-fprm)
    fprm: bool = False
    fp_thresh: float | None = None
    max_iter: int | None = None

    # Reasoning mode
    reasoning_mode: bool = False
    thought_min_len: int | None = None
    thought_min_length: int | None = None
    thought_max_len: int | None = None
    thought_max_length: int | None = None
    thought_temperature: float | None = None
    thought_temp: float | None = None
    thought_top_p: float | None = None
    top_p: float | None = None
    reinforce_baseline: float | None = None
    reinforce_baseline_alpha: float | None = None
    reinforce_advantage_clip: float | None = None
    reinforce_lambda: float | None = None
    reinforcement_weight: float | None = None

    # Flags
    use_checkpointing: bool = False
    fixed_init: bool = False

    # W&B
    wandb_project: str | None = None
    wandb_offline: bool = False

    # Compile
    compile: bool = False
    compile_mode: str | None = None

    # Epochs (train-top)
    num_epochs: int | None = None

    # Runtime
    disabled: bool = False

    # Throughput sampling (every N steps)
    throughput_sample_every: int | None = None

    # YaRN context extension
    yarn_factor: float | None = None
    yarn_temp: float | None = None
    yarn_mode: str | None = None
    extension_mode: str | None = None

    # Composition model (composition)
    n_rounds: int | None = None
    n_experts: int | None = None
    re_inject: bool = False
    route_stat: str | None = None
    imitation_lambda: float | None = None
    imitation_use_hidden_mse: bool = False
    adaptive_softmax: bool = False
    sample_softmax: bool = False
    n_negatives: int | None = None
    neg_power: float | None = None
    neg_floor: int | None = None
    unlikelihood_alpha: float | None = None
    unlikelihood_level: str | None = None
    unlikelihood_window: int | None = None
    gating_type: str | None = None
    spark_density: float | None = None
    hapax: bool = False
    hapax_window: int | None = None
    lookup_ffn: bool = False
    lookup_hash_bits: int | None = None
    lookup_n_hashes: int | None = None
    stochastic_act: bool = False
    stochastic_sparsity: float | None = None
    venom_sparsity: float | None = None
    wasi_rank: int | None = None
    n_shared: int | None = None
    min_tok_s: float | None = None
    # Mixture of Layers
    mol_enabled: bool = False
    mol_d_thin: int | None = None
    mol_n_blocks: int | None = None
    mol_k_active: int | None = None
    mol_d_ff: int | None = None
    mol_n_shared: int | None = None
    mol_load_balancing_coef: float | None = None
    mol_layers: list[int] | None = None
    # LoGo attention (arXiv:2608.29539)
    logo: bool = False
    logo_pool_ratio: int | None = None
    logo_local_mode: str | None = None
    logo_gate: bool = False
    logo_ctx_norm: bool = False
    logo_hymba: bool = False
    logo_window: int | None = None
    logo_local_window: int | None = None
    logo_local_chunk_size: int | None = None
    logo_global_window: int | None = None
    logo_global_chunk_size: int | None = None
    chunk_size: int | None = None
    logo_local_recurrent: bool = False
    logo_global_recurrent: bool = False
    logo_n_state: int | None = None
    logo_dt_min: float | None = None
    logo_dt_max: float | None = None
    logo_reinject_chunk_size: int | None = None
    logo_anchor_local_mode: str | None = None
    logo_looped_local_mode: str | None = None
    # Composition model extras
    nope_layers: int | None = None
    depth_scale: str | None = None
    # Imitation / unlikelihood / stochastic / venom / wasi / mol / hapax / lookup
    imitation_use_hidden_mse: bool = False

    # Attention config (GQA/MQA)
    d_head: int | None = None
    kv_heads: int | None = None
    q_heads: int | None = None
    vocab_size: int | None = None

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> ExperimentDef:
        """Construct from a YAML-loaded dict."""
        return cls(
            name=d.get("name", ""),
            model=d.get("model", ""),
            lr=d.get("lr"),
            warmup=d.get("warmup"),
            weight_decay=d.get("weight_decay"),
            grad_clip=d.get("grad_clip"),
            dtype=d.get("dtype"),
            training_mode=d.get("training_mode"),
            stepsize=d.get("stepsize"),
            stepsize_decay=d.get("stepsize_decay"),
            decay_patience=d.get("decay_patience"),
            init_std=d.get("init_std"),
            d_model=d.get("d_model"),
            n_layers=d.get("n_layers"),
            encoder_layers=d.get("encoder_layers"),
            decoder_layers=d.get("decoder_layers"),
            readout=d.get("readout"),
            dff=d.get("dff"),
            window=d.get("window"),
            d_state=d.get("d_state"),
            act=d.get("act"),
            layer_types=d.get("layer_types"),
            sliding_window=d.get("sliding_window"),
            total_tokens=d.get("total_tokens"),
            tokens_per_step=d.get("tokens_per_step"),
            batch_size=d.get("batch_size"),
            seq_len=d.get("seq_len"),
            seq_len_cap=d.get("seq_len_cap"),
            data_source=d.get("data_source"),
            data_file=d.get("data_file"),
            tokenizer_type=d.get("tokenizer_type"),
            prelude_layers=d.get("prelude_layers"),
            core_blocks=d.get("core_blocks"),
            loop_r=d.get("loop_r"),
            coda_layers=d.get("coda_layers"),
            moe_routing=bool(d.get("moe_routing", False)),
            moe_routes=d.get("moe_routes"),
            coconut=bool(d.get("coconut", False)),
            latent_tokens=d.get("latent_tokens"),
            fprm=bool(d.get("fprm", False)),
            fp_thresh=d.get("fp_thresh"),
            max_iter=d.get("max_iter"),
            reasoning_mode=bool(d.get("reasoning_mode", False)),
            thought_min_len=d.get("thought_min_len"),
            thought_min_length=d.get("thought_min_length"),
            thought_max_len=d.get("thought_max_len"),
            thought_max_length=d.get("thought_max_length"),
            thought_temperature=d.get("thought_temperature"),
            thought_temp=d.get("thought_temp"),
            thought_top_p=d.get("thought_top_p"),
            top_p=d.get("top_p"),
            reinforce_baseline=d.get("reinforce_baseline"),
            reinforce_baseline_alpha=d.get("reinforce_baseline_alpha"),
            reinforce_advantage_clip=d.get("reinforce_advantage_clip"),
            reinforce_lambda=d.get("reinforce_lambda"),
            reinforcement_weight=d.get("reinforcement_weight"),
            use_checkpointing=bool(d.get("use_checkpointing", False)),
            fixed_init=bool(d.get("fixed_init", False)),
            wandb_project=d.get("wandb_project"),
            wandb_offline=bool(d.get("wandb_offline", False)),
            compile=bool(d.get("compile", False)),
            compile_mode=d.get("compile_mode"),
            num_epochs=d.get("num_epochs"),
            disabled=bool(d.get("disabled", False)),
            throughput_sample_every=d.get("throughput_sample_every"),
            yarn_factor=d.get("yarn_factor"),
            yarn_temp=d.get("yarn_temp"),
            yarn_mode=d.get("yarn_mode"),
            extension_mode=d.get("extension_mode"),
            n_rounds=d.get("n_rounds"),
            n_experts=d.get("n_experts"),
            re_inject=bool(d.get("re_inject", False)),
            route_stat=d.get("route_stat"),
            imitation_lambda=d.get("imitation_lambda"),
            imitation_use_hidden_mse=bool(d.get("imitation_use_hidden_mse", False)),
            adaptive_softmax=bool(d.get("adaptive_softmax", False)),
            sample_softmax=bool(d.get("sample_softmax", False)),
            n_negatives=d.get("n_negatives"),
            neg_power=d.get("neg_power"),
            neg_floor=d.get("neg_floor"),
            unlikelihood_alpha=d.get("unlikelihood_alpha"),
            unlikelihood_level=d.get("unlikelihood_level"),
            unlikelihood_window=d.get("unlikelihood_window"),
            gating_type=d.get("gating_type"),
            spark_density=d.get("spark_density"),
            hapax=bool(d.get("hapax", False)),
            hapax_window=d.get("hapax_window"),
            lookup_ffn=bool(d.get("lookup_ffn", False)),
            lookup_hash_bits=d.get("lookup_hash_bits"),
            lookup_n_hashes=d.get("lookup_n_hashes"),
            stochastic_act=bool(d.get("stochastic_act", False)),
            stochastic_sparsity=d.get("stochastic_sparsity"),
            venom_sparsity=d.get("venom_sparsity"),
            wasi_rank=d.get("wasi_rank"),
            n_shared=d.get("n_shared"),
            min_tok_s=d.get("min_tok_s"),
            mol_enabled=bool(d.get("mol_enabled", False)),
            mol_d_thin=d.get("mol_d_thin"),
            mol_n_blocks=d.get("mol_n_blocks"),
            mol_k_active=d.get("mol_k_active"),
            mol_d_ff=d.get("mol_d_ff"),
            mol_n_shared=d.get("mol_n_shared"),
            mol_load_balancing_coef=d.get("mol_load_balancing_coef"),
            mol_layers=d.get("mol_layers"),
            logo=bool(d.get("logo", False)),
            logo_pool_ratio=d.get("logo_pool_ratio"),
            logo_local_mode=d.get("logo_local_mode"),
            logo_gate=bool(d.get("logo_gate", False)),
            logo_ctx_norm=bool(d.get("logo_ctx_norm", False)),
            logo_hymba=bool(d.get("logo_hymba", False)),
            logo_window=d.get("logo_window"),
            logo_local_window=d.get("logo_local_window"),
            logo_local_chunk_size=d.get("logo_local_chunk_size"),
            logo_global_window=d.get("logo_global_window"),
            logo_global_chunk_size=d.get("logo_global_chunk_size"),
            chunk_size=d.get("chunk_size"),
            logo_local_recurrent=bool(d.get("logo_local_recurrent", False)),
            logo_global_recurrent=bool(d.get("logo_global_recurrent", False)),
            logo_n_state=d.get("logo_n_state"),
            logo_dt_min=d.get("logo_dt_min"),
            logo_dt_max=d.get("logo_dt_max"),
            logo_reinject_chunk_size=d.get("logo_reinject_chunk_size"),
            logo_anchor_local_mode=d.get("logo_anchor_local_mode"),
            logo_looped_local_mode=d.get("logo_looped_local_mode"),
            nope_layers=d.get("nope_layers"),
            depth_scale=d.get("depth_scale"),
            d_head=d.get("d_head"),
            kv_heads=d.get("kv_heads"),
            q_heads=d.get("q_heads"),
            vocab_size=d.get("vocab_size"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert back to plain dict (for YAML export or downstream use).

        All fields are included except ``None`` values.  Empty lists
        (e.g. ``layer_types=[]``) are preserved so downstream overrides
        do not silently drop them.
        """
        import dataclasses
        return {f.name: getattr(self, f.name) for f in dataclasses.fields(self) if getattr(self, f.name) is not None}
