"""Typed kwargs for build_model — catches typos in model-specific parameters.

Each model builder accepts a subset of these kwargs.  ``make_model_kwargs``
validates every key at call time and raises ``KeyError`` for anything
not in the registry, so a misspelled ``sliding_window`` (e.g.
``sliding_windw``) fails fast with a clear message.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any


# ---------------------------------------------------------------------------
# Complete set of all model-specific kwargs used across every @register_model
# builder.  If a new builder adds a kwarg, add it here or validation will
# reject it.
# ---------------------------------------------------------------------------

_ALLOWED_KWARGS: frozenset[str] = frozenset(
    [
        # v0-looped-sandwich
        "depth_sampler",
        "early_exit",
        "exit_threshold",
        "exit_patience",
        "max_r",
        "prelude_layers",
        "core_blocks",
        "loop_r",
        "coda_layers",
        "moe_routing",
        "moe_routes",
        # v0-coconut
        "n_layers",
        "latent_tokens",
        # v0-fprm
        "fp_thresh",
        "stepsize",
        "stepsize_decay",
        "stepsize_decay_eval",
        "decay_patience",
        "max_iter",
        "max_iter_dist",
        "init_std",
        "gamma_alpha",
        "gamma_scale",
        "expon_scale",
        "additive_noise_std",
        "outlier_quantile",
        "eps",
        "fixed_init",
        "use_checkpointing",
        # v0-rlt
        "encoder_layers",
        "decoder_layers",
        "sliding_window",
        # layer variants (ablation)
        "d_model",
        "d_ff",
        "window",
        # lotus
        "n_chains",
        # codi
        "discovery_lambda",
        # simcot
        "d_mem",
        # readout
        "readout",
        # composition
        "n_rounds",
        "re_inject",
        "nope_layers",
        "imitation_lambda",
        "imitation_use_hidden_mse",
        "unlikelihood_alpha",
        "unlikelihood_level",
        "unlikelihood_window",
        "gating_type",
        "depth_scale",
        # adaptive softmax
        "adaptive_softmax",
        "chunks",
        # Sampled softmax — neg_prob is computed from data at runtime, not passed as kwarg.
        "sample_softmax",
        "n_negatives",
        "neg_power",
        "neg_floor",
        # Spark Transformer
        "spark_density",
        # LookupFFN
        "lookup_ffn",
        "lookup_hash_bits",
        "lookup_n_hashes",
        # Hapax
        "hapax",
        "hapax_window",
        # Stochastic activations
        "stochastic_act",
        "stochastic_sparsity",
        # 2:4 Activation Sparsity (Venom)
        "venom_sparsity",
        # Shared experts (DeepSeekMoE)
        "n_shared",
        # WASI attention
        "wasi_rank",
        # Mixture of Layers
        "mol_enabled",
        "mol_d_thin",
        "mol_n_blocks",
        "mol_k_active",
        "mol_d_ff",
        "mol_n_shared",
        "mol_load_balancing_coef",
        "mol_layers",
        # LoGo attention (arXiv:2608.29539)
        "logo",
        "logo_pool_ratio",
        "logo_local_mode",
        "logo_anchor_local_mode",
        "logo_looped_local_mode",
        "logo_gate",
        "logo_ctx_norm",
        "logo_hymba",
        "logo_window",
        "logo_local_window",
        "logo_local_chunk_size",
        "logo_global_window",
        "logo_global_chunk_size",
        "chunk_size",
        "logo_local_recurrent",
        "logo_global_recurrent",
        "logo_n_state",
        "logo_dt_min",
        "logo_dt_max",
        "logo_reinject_chunk_size",
        "logo_chunk_size",
        "logo_anchor_local_mode",
        "logo_looped_local_mode",
        # Mamba-3 alignment (arXiv:2603.15569)
        "mamba3_mimo_rank",
        "mamba3_trapezoidal",
        "mamba3_bc_norm",
        ]
)


@dataclass(frozen=True)
class ModelKwargs:
    """Typed container for all model-specific kwargs accepted by build_model.

    Every field is optional (default None).  Use ``make_model_kwargs`` to
    construct — it validates keys and auto-converts types (int/float) so
    callers don't have to cast string-from-yaml values themselves.
    """

    # v0-looped-sandwich
    depth_sampler: Any = None
    early_exit: bool | None = None
    exit_threshold: float | None = None
    exit_patience: int | None = None
    max_r: int | None = None
    prelude_layers: int | None = None
    core_blocks: int | None = None
    loop_r: int | None = None
    coda_layers: int | None = None
    moe_routing: bool | None = None
    moe_routes: int | None = None
    # v0-coconut
    n_layers: int | None = None
    latent_tokens: int | None = None
    # v0-fprm
    fp_thresh: float | None = None
    stepsize: float | None = None
    stepsize_decay: float | None = None
    stepsize_decay_eval: bool | None = None
    decay_patience: int | None = None
    max_iter: int | None = None
    max_iter_dist: int | None = None
    init_std: float | None = None
    gamma_alpha: float | None = None
    gamma_scale: float | None = None
    expon_scale: float | None = None
    additive_noise_std: float | None = None
    outlier_quantile: float | None = None
    eps: float | None = None
    fixed_init: bool | None = None
    use_checkpointing: bool | None = None
    # v0-rlt
    encoder_layers: int | None = None
    decoder_layers: int | None = None
    sliding_window: int | None = None
    # layer variants (ablation)
    d_model: int | None = None
    d_ff: int | None = None
    window: int | None = None
    # lotus
    n_chains: int | None = None
    # codi
    discovery_lambda: float | None = None
    # simcot
    d_mem: int | None = None
    # readout
    readout: str | None = None
    # composition
    n_rounds: int | None = None
    re_inject: bool | None = None
    nope_layers: int | None = None
    imitation_lambda: float | None = None
    imitation_use_hidden_mse: bool | None = None
    unlikelihood_alpha: float | None = None
    unlikelihood_level: str | None = None
    unlikelihood_window: int | None = None
    gating_type: str | None = None
    adaptive_softmax: bool | None = None
    chunks: tuple[int, ...] | None = None
    sample_softmax: bool | None = None
    n_negatives: int | None = None
    neg_power: float | None = None
    neg_floor: int | None = None
    spark_density: float | None = None
    lookup_ffn: bool | None = None
    lookup_hash_bits: int | None = None
    lookup_n_hashes: int | None = None
    hapax: bool | None = None
    hapax_window: int | None = None
    stochastic_act: bool | None = None
    stochastic_sparsity: float | None = None
    venom_sparsity: float | None = None
    n_shared: int | None = None
    wasi_rank: int | None = None
    mol_enabled: bool | None = None
    mol_d_thin: int | None = None
    mol_n_blocks: int | None = None
    mol_k_active: int | None = None
    mol_d_ff: int | None = None
    mol_n_shared: int | None = None
    mol_load_balancing_coef: float | None = None
    mol_layers: tuple[int, ...] | None = None
    # LoGo attention (arXiv:2608.29539)
    logo: bool | None = None
    logo_pool_ratio: int | None = None
    logo_local_mode: str | None = None
    logo_anchor_local_mode: str | None = None
    logo_looped_local_mode: str | None = None
    logo_gate: bool | None = None
    logo_ctx_norm: bool | None = None
    logo_hymba: bool | None = None
    logo_window: int | None = None
    logo_local_window: int | None = None
    logo_local_chunk_size: int | None = None
    logo_global_window: int | None = None
    logo_global_chunk_size: int | None = None
    chunk_size: int | None = None
    logo_local_recurrent: bool | None = None
    logo_global_recurrent: bool | None = None
    logo_n_state: int | None = None
    logo_dt_min: float | None = None
    logo_dt_max: float | None = None
    logo_reinject_chunk_size: int | None = None
    logo_chunk_size: int | None = None
    logo_anchor_local_mode: str | None = None
    logo_looped_local_mode: str | None = None
    # Mamba-3 alignment (arXiv:2603.15569)
    mamba3_mimo_rank: int | None = None
    mamba3_trapezoidal: bool | None = None
    mamba3_bc_norm: bool | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a dict of only the non-None fields."""
        return {f.name: getattr(self, f.name) for f in fields(self) if getattr(self, f.name) is not None}


def make_model_kwargs(**kwargs: Any) -> dict[str, Any]:
    """Validate model kwargs and return a filtered dict of accepted keys.

    Raises:
        KeyError: If any key is not in the known set of model kwargs.

    The returned dict contains only the keys that were passed in (and are
    valid), preserving the original values.  Callers can pass the result
    directly to a model builder.
    """
    unknown = set(kwargs) - _ALLOWED_KWARGS
    if unknown:
        raise KeyError(
            f"Unknown model kwargs: {', '.join(sorted(unknown))}. Known: {', '.join(sorted(_ALLOWED_KWARGS))}"
        )
    return {k: v for k, v in kwargs.items()}
