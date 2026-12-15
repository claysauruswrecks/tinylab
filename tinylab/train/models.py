"""Model type registry and factory functions.

Contains the ``MODEL_REGISTRY`` dict, ``register_model()`` decorator,
``build_model()`` factory, ``count_params()`` utility, layer variants
for ablation studies, and all ``@register_model``-decorated builders
for each model family.
"""

from __future__ import annotations

import warnings
from typing import Any

import torch

from ..config import Config, ModelConfig
from ..model.core import Model, V2Model, HybridModel
from ..model.codi_model import CodiModel
from ..model.composition_model import CompositionModel
from ..model.coconut_model import CoconutModel
from ..model.fprm_model import FPRMModel
from ..model.lotus_model import LotusModel
from ..model.rlt_model import RLTModel
from ..model.sandwich_model import SandwichModel
from ..model.simcot_model import SimCoTModel
from ..model.simv1_model import SimV1Model
from ..model.simcot_allswa_model import SimCoTAllSWAModel
from ..model.codi_allswa_model import CodiAllSWAModel
from ..model.hybrid_v2_model import HybridV2Model
from ..model.hybrid_v3_model import HybridV3Model
from ..model.v1.core import V1Model, V1Config
from ..model.chain_pool_model import ChainPoolModel
from .model_kwargs import make_model_kwargs


LAYER_VARIANTS: dict[str, dict[str, Any]] = {
    "v0-allswa": {"all_swa": True},
    "v0-allswa-4l": {"all_swa": True, "n_layers": 4},
    "v0-allswa-3l": {"all_swa": True, "n_layers": 3},
    "v0-allswa-2l": {"all_swa": True, "n_layers": 2},
    "v0-allswa-2l-d128": {"all_swa": True, "n_layers": 2, "d_model": 128, "d_ff": 512},
    "v0-allswa-2l-f1024": {"all_swa": True, "n_layers": 2, "d_ff": 1024},
    "v0-allswa-2l-w128": {"all_swa": True, "n_layers": 2, "window": 128},
    "v0-d192": {"d_model": 192, "d_ff": 512},
    "v0-allswa-2l-w64": {"all_swa": True, "n_layers": 2, "window": 64},
    "v0-allswa-2l-w128-f1024": {
        "all_swa": True,
        "n_layers": 2,
        "window": 128,
        "d_ff": 1024,
    },
    "v0-allswa-3l-w128": {"all_swa": True, "n_layers": 3, "window": 128},
    "v0-allswa-6l-d192": {"all_swa": True, "n_layers": 6, "d_model": 192, "d_ff": 512},
    "v0-allswa-2l-d192": {"all_swa": True, "n_layers": 2, "d_model": 192},
    "v0-allswa-1l": {"all_swa": True, "n_layers": 1},
}


def _variant_config(base: ModelConfig, spec: dict[str, Any]) -> ModelConfig:
    """Create a ModelConfig with overrides applied at construction time.

    Uses constructor kwargs instead of mutating a frozen instance.
    Handles special ablation keys like ``all_swa`` that override
    layer_types after construction.
    """
    spec = dict(spec)  # copy to avoid mutating LAYER_VARIANTS shared dicts
    kwargs: dict[str, Any] = vars(base).copy()
    all_swa = spec.pop("all_swa", False)
    kwargs.update(spec)
    cfg = ModelConfig(**kwargs)
    if all_swa:
        # Rebuild with all-swa layer_types (model_post_init would have set lin/swa)
        object.__setattr__(cfg, "layer_types", tuple("swa" for _ in range(cfg.n_layers)))
    return cfg


MODEL_REGISTRY: dict[str, Any] = {}


def register_model(name: str):
    """Decorator to register a model factory function in MODEL_REGISTRY."""

    def decorator(fn):
        MODEL_REGISTRY[name] = fn
        return fn

    return decorator


@register_model("v0")
def _build_v0(config: Config, **kwargs) -> torch.nn.Module:
    return Model(config.model)  # type: ignore[no-any-return]


@register_model("v1")
def _build_v1(config: Config, **kwargs) -> torch.nn.Module:
    # V1Config defaults to vocab_size=16384 (Unicode), only override if
    # the config explicitly changed V0's vocab (e.g., for experiments).
    v1_cfg = V1Config(
        d_model=config.model.d_model,
        n_layers=config.model.n_layers,
        layer_types=tuple("banded_swa" if t == "swa" else "vectorized_lin" for t in config.model.layer_types),
        q_heads=config.model.q_heads,
        d_head=config.model.d_head,
        kv_heads=config.model.kv_heads,
        window=config.model.window,
        d_state=config.model.d_state,
        d_ff=config.model.d_ff,
        act=config.model.act,
        vocab_size=config.model.vocab_size,
        readout=config.model.readout,
        logit_bias=config.model.logit_bias,
        rms_eps=config.model.rms_eps,
        rope_base=config.model.rope_base,
    )
    # V1 uses unicode tokenizer (vocab_size=16384), not BPE.
    # Auto-selection in train.py enforces this.
    if v1_cfg.vocab_size == 131072:
        # Check if config.model.vocab_size was explicitly changed from V0 default
        # by comparing against what V0Config() would produce
        default_v0 = ModelConfig()
        if config.model.vocab_size != default_v0.vocab_size:
            # Explicitly set — keep it
            pass
        else:
            # Using default — V1 keeps its own 16k
            v1_cfg.vocab_size = 16384
    return V1Model(v1_cfg)  # type: ignore[no-any-return]


@register_model("v2")
def _build_v2(config: Config, **kwargs) -> torch.nn.Module:
    # V2: all LinearAttentionBlock layers, same config as V0
    return V2Model(config.model)  # type: ignore[no-any-return]


@register_model("hybrid")
def _build_hybrid(config: Config, **kwargs) -> torch.nn.Module:
    # Hybrid: 3 SWA + 3 LinearAttentionBlock, follows V0 interface
    return HybridModel(config.model)  # type: ignore[no-any-return]


@register_model("v0-looped-sandwich")
def _build_v0_looped_sandwich(config: Config, **kwargs) -> torch.nn.Module:
    depth_sampler = kwargs.get("depth_sampler")
    early_exit = kwargs.get("early_exit", False)
    exit_threshold = kwargs.get("exit_threshold", 1e-4)
    exit_patience = kwargs.get("exit_patience", 2)
    max_r = kwargs.get("max_r", 64)
    prelude_layers = int(kwargs.get("prelude_layers", 2))
    core_blocks = int(kwargs.get("core_blocks", 4))
    loop_r = int(kwargs.get("loop_r", 4))
    coda_layers = int(kwargs.get("coda_layers", 2))
    model = SandwichModel(
        config.model,
        prelude_layers=prelude_layers,
        core_blocks=core_blocks,
        R=loop_r,
        coda_layers=coda_layers,
        depth_sampler=depth_sampler,
        early_exit=early_exit,
        exit_threshold=exit_threshold,
        exit_patience=exit_patience,
        max_r=max_r,
    )
    warnings.warn(
        f"SandwichModel: prelude={prelude_layers}, core={core_blocks}, "
        f"R={loop_r}, coda={coda_layers}, params={model.stored_params():,}"
    )
    if depth_sampler is not None:
        warnings.warn(f"  Depth sampler: {depth_sampler}")
    if early_exit:
        warnings.warn(f"  Early exit: threshold={exit_threshold}, patience={exit_patience}")
    return model  # type: ignore[no-any-return]


@register_model("v0-coconut")
def _build_v0_coconut(config: Config, **kwargs) -> torch.nn.Module:
    n_layers = int(kwargs.get("n_layers", 6))
    latent_tokens = int(kwargs.get("latent_tokens", 4))
    model = CoconutModel(config.model, n_layers=n_layers, latent_tokens=latent_tokens)
    warnings.warn(f"CoconutModel: n_layers={n_layers}, latent_tokens={latent_tokens}, params={model.stored_params():,}")
    return model  # type: ignore[no-any-return]


@register_model("v0-fprm")
def _build_v0_fprm(config: Config, **kwargs) -> torch.nn.Module:
    # Filter kwargs to only FPRMModel-accepted fields
    fprm_accept = {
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
    }
    fprm_kwargs = {k: v for k, v in kwargs.items() if k in fprm_accept}
    model = FPRMModel(config.model, **fprm_kwargs)
    warnings.warn(
        f"FPRMModel: max_iter={kwargs.get('max_iter', 64)}, fp_thresh={kwargs.get('fp_thresh', 1e-4)}, "
        f"training_mode={kwargs.get('training_mode', 'det')}, params={model.stored_params():,}"
    )
    return model  # type: ignore[no-any-return]


@register_model("v0-rlt")
def _build_v0_rlt(config: Config, **kwargs) -> torch.nn.Module:
    encoder_layers = int(kwargs.get("encoder_layers", config.model.n_layers // 2))
    decoder_layers = int(kwargs.get("decoder_layers", config.model.n_layers - encoder_layers))
    sliding_window = int(kwargs.get("sliding_window", 32))
    model = RLTModel(
        config.model,
        encoder_layers=encoder_layers,
        decoder_layers=decoder_layers,
        sliding_window=sliding_window,
    )
    warnings.warn(
        f"RLTModel: encoder_layers={encoder_layers}, decoder_layers={decoder_layers}, sliding_window={sliding_window}, params={model.stored_params():,}"
    )
    return model  # type: ignore[no-any-return]


@register_model("lotus")
def _build_lotus(config: Config, **kwargs) -> torch.nn.Module:
    n_chains = int(kwargs.get("n_chains", 4))
    model = LotusModel(config.model, n_layers=int(kwargs.get("n_layers", 6)), n_chains=n_chains)
    warnings.warn("LotusModel: n_chains={}, params={:,}".format(n_chains, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("codi")
def _build_codi(config: Config, **kwargs) -> torch.nn.Module:
    discovery_lambda = float(kwargs.get("discovery_lambda", 0.1))
    model = CodiModel(
        config.model,
        n_layers=int(kwargs.get("n_layers", 6)),
        discovery_lambda=discovery_lambda,
    )
    warnings.warn("CodiModel: discovery_lambda={}, params={:,}".format(discovery_lambda, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("simcot")
def _build_simcot(config: Config, **kwargs) -> torch.nn.Module:
    d_mem = int(kwargs.get("d_mem", config.model.d_model))
    model = SimCoTModel(config.model, n_layers=int(kwargs.get("n_layers", 6)), d_mem=d_mem)
    warnings.warn("SimCoTModel: d_mem={}, params={:,}".format(d_mem, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("composition")
def _build_composition(config: Config, **kwargs) -> torch.nn.Module:
    n_rounds = int(kwargs.get("n_rounds", 3))
    re_inject = bool(kwargs.get("re_inject", True))
    nope_layers = int(kwargs.get("nope_layers", 0))
    sample_softmax = bool(kwargs.get("sample_softmax", False))
    n_negatives = int(kwargs.get("n_negatives", 128))
    unlikelihood_alpha = float(kwargs.get("unlikelihood_alpha", 0.0))
    unlikelihood_level = str(kwargs.get("unlikelihood_level", "token"))
    unlikelihood_window = int(kwargs.get("unlikelihood_window", 128))
    gating_type = str(kwargs.get("gating_type", "softmax"))
    spark_density = float(kwargs.get("spark_density", 1.0))
    hapax = bool(kwargs.get("hapax", False))
    hapax_window = int(kwargs.get("hapax_window", 128))
    lookup_ffn = bool(kwargs.get("lookup_ffn", False))
    lookup_hash_bits = int(kwargs.get("lookup_hash_bits", 8))
    lookup_n_hashes = int(kwargs.get("lookup_n_hashes", 4))
    stochastic_act = bool(kwargs.get("stochastic_act", False))
    stochastic_sparsity = float(kwargs.get("stochastic_sparsity", 0.9))
    venom_sparsity = float(kwargs.get("venom_sparsity", 0.0))
    n_shared = int(kwargs.get("n_shared", 0))
    wasi_rank = int(kwargs.get("wasi_rank", 0))
    mol_enabled = bool(kwargs.get("mol_enabled", False))
    mol_d_thin = int(kwargs.get("mol_d_thin", 256))
    mol_n_blocks = int(kwargs.get("mol_n_blocks", 4))
    mol_k_active = int(kwargs.get("mol_k_active", 1))
    mol_d_ff = int(kwargs.get("mol_d_ff", 512))
    mol_n_shared = int(kwargs.get("mol_n_shared", 1))
    mol_load_balancing_coef = float(kwargs.get("mol_load_balancing_coef", 0.01))
    mol_layers = tuple(kwargs.get("mol_layers", ()))
    logo = bool(kwargs.get("logo", False))
    logo_pool_ratio = int(kwargs.get("logo_pool_ratio", 4))
    logo_local_mode = str(kwargs.get("logo_local_mode") or "ssd")
    logo_anchor_local_mode = str(kwargs.get("logo_anchor_local_mode") or "ssd")
    logo_looped_local_mode = str(kwargs.get("logo_looped_local_mode") or "ssd")
    logo_gate = bool(kwargs.get("logo_gate", False))
    logo_ctx_norm = bool(kwargs.get("logo_ctx_norm", False))
    logo_hymba = bool(kwargs.get("logo_hymba", False))
    logo_window = kwargs.get("logo_window", None)
    logo_local_window = kwargs.get("logo_local_window", None)
    logo_local_chunk_size = kwargs.get("logo_local_chunk_size", None)
    logo_global_window = kwargs.get("logo_global_window", None)
    logo_global_chunk_size = kwargs.get("logo_global_chunk_size", None)
    logo_n_state = kwargs.get("logo_n_state", None)
    logo_dt_min = kwargs.get("logo_dt_min", 0.001)
    logo_dt_max = kwargs.get("logo_dt_max", 0.1)
    logo_reinject_chunk_size = kwargs.get("logo_reinject_chunk_size", None)
    logo_chunk_size = kwargs.get("logo_chunk_size", 64)
    logo_local_recurrent = bool(kwargs.get("logo_local_recurrent", False))
    logo_global_recurrent = bool(kwargs.get("logo_global_recurrent", False))
    logo_anchor_local_mode = kwargs.get("logo_anchor_local_mode") or "swa"
    logo_looped_local_mode = kwargs.get("logo_looped_local_mode") or "ssd"
    # Override n_layers from kwargs if provided (YAML config may differ)
    if "n_layers" in kwargs:
        n_layers = int(kwargs["n_layers"])
        object.__setattr__(config.model, "n_layers", n_layers)
        object.__setattr__(config.model, "layer_types", tuple("swa" for _ in range(n_layers)))

    model = CompositionModel(
        config.model,
        n_rounds=n_rounds,
        re_inject=re_inject,
        nope_layers=nope_layers,
        sample_softmax=sample_softmax,
        n_negatives=n_negatives,
        gating_type=gating_type,
        spark_density=spark_density,
        hapax=hapax,
        hapax_window=hapax_window,
        lookup_ffn=lookup_ffn,
        lookup_hash_bits=lookup_hash_bits,
        lookup_n_hashes=lookup_n_hashes,
        stochastic_act=stochastic_act,
        stochastic_sparsity=stochastic_sparsity,
        venom_sparsity=venom_sparsity,
        wasi_rank=wasi_rank,
        n_shared=n_shared,
        mol_enabled=mol_enabled,
        mol_d_thin=mol_d_thin,
        mol_n_blocks=mol_n_blocks,
        mol_k_active=mol_k_active,
        mol_d_ff=mol_d_ff,
        mol_n_shared=mol_n_shared,
        mol_load_balancing_coef=mol_load_balancing_coef,
        mol_layers=mol_layers,
        logo=logo,
        logo_pool_ratio=logo_pool_ratio,
        logo_local_mode=logo_local_mode,
        logo_anchor_local_mode=logo_anchor_local_mode,
        logo_looped_local_mode=logo_looped_local_mode,
        logo_gate=logo_gate,
        logo_ctx_norm=logo_ctx_norm,
        logo_hymba=logo_hymba,
        logo_window=logo_window,
        logo_local_window=logo_local_window,
        logo_local_chunk_size=logo_local_chunk_size,
        logo_global_window=logo_global_window,
        logo_global_chunk_size=logo_global_chunk_size,
        logo_n_state=logo_n_state,
        logo_dt_min=logo_dt_min,
        logo_dt_max=logo_dt_max,
        logo_reinject_chunk_size=logo_reinject_chunk_size,
        logo_chunk_size=logo_chunk_size,
        logo_local_recurrent=logo_local_recurrent,
        logo_global_recurrent=logo_global_recurrent,
        logo_anchor_local_mode=logo_anchor_local_mode,
        logo_looped_local_mode=logo_looped_local_mode,
    )
    warnings.warn(
        "CompositionModel: layers={}, rounds={}, "
        "re_inject={}, unrolled_depth={}, alpha={:.2f}, reinject_gate={:.3f}, "
        "sample_softmax={}, n_negatives={}, unlikelihood_alpha={:.2f}, unlikelihood_level={}, "
        "gating_type={}, spark_density={}, hapax={}, hapax_window={}, lookup_ffn={}, lookup_hash_bits={}, lookup_n_hashes={}, "
        "stochastic_act={}, stochastic_sparsity={}, venom_sparsity={}, wasi_rank={}, "
        "n_shared={}, mol_enabled={}, mol_d_thin={}, mol_n_blocks={}, mol_k_active={}, "
        "params={:,}".format(
            config.model.n_layers, n_rounds,
            re_inject, model.N, model.alpha, (model.reinject_gate.detach().item() if model.re_inject else 0.0),
            sample_softmax, n_negatives, unlikelihood_alpha, unlikelihood_level,
            gating_type, spark_density, hapax, hapax_window, lookup_ffn, lookup_hash_bits, lookup_n_hashes,
            stochastic_act, stochastic_sparsity, venom_sparsity, wasi_rank,
            n_shared, mol_enabled, mol_d_thin, mol_n_blocks, mol_k_active,
            model.stored_params(),
        )
    )
    return model  # type: ignore[no-any-return]


@register_model("simv1")
def _build_simv1(config: Config, **kwargs) -> torch.nn.Module:
    n_layers = int(kwargs.get("n_layers", 6))
    model = SimV1Model(config.model, n_layers=n_layers)
    warnings.warn("SimV1Model: n_layers={}, params={:,}".format(n_layers, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("hybridv2")
def _build_hybridv2(config: Config, **kwargs) -> torch.nn.Module:
    n_layers = int(kwargs.get("n_layers", 6))
    d_mem = int(kwargs.get("d_mem", 64))
    model = HybridV2Model(config.model, n_layers=n_layers, d_mem=d_mem)
    warnings.warn("HybridV2Model: n_layers={}, d_mem={}, params={:,}".format(n_layers, d_mem, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("hybridv3")
def _build_hybridv3(config: Config, **kwargs) -> torch.nn.Module:
    n_layers = int(kwargs.get("n_layers", 6))
    d_mem = int(kwargs.get("d_mem", 64))
    model = HybridV3Model(config.model, n_layers=n_layers, d_mem=d_mem)
    warnings.warn("HybridV3Model: n_layers={}, d_mem={}, params={:,}".format(n_layers, d_mem, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("chain-pool")
def _build_chain_pool(config: Config, **kwargs) -> torch.nn.Module:
    n_layers = int(kwargs.get("n_layers", 6))
    model = ChainPoolModel(config.model)
    warnings.warn("ChainPoolModel: n_layers={}, params={:,}".format(n_layers, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("codi-allswa")
def _build_codi_allswa(config: Config, **kwargs) -> torch.nn.Module:
    discovery_lambda = float(kwargs.get("discovery_lambda", 0.1))
    n_layers = int(kwargs.get("n_layers", 6))
    model = CodiAllSWAModel(
        config.model,
        n_layers=n_layers,
        discovery_lambda=discovery_lambda,
    )
    warnings.warn("CodiAllSWAModel: discovery_lambda={}, n_layers={}, params={:,}".format(discovery_lambda, n_layers, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("simcot-allswa")
def _build_simcot_allswa(config: Config, **kwargs) -> torch.nn.Module:
    d_mem = int(kwargs.get("d_mem", config.model.d_model))
    n_layers = int(kwargs.get("n_layers", 6))
    model = SimCoTAllSWAModel(config.model, n_layers=n_layers, d_mem=d_mem)
    warnings.warn("SimCoTAllSWAModel: d_mem={}, n_layers={}, params={:,}".format(d_mem, n_layers, model.stored_params()))
    return model  # type: ignore[no-any-return]


def build_model(config: Config, model_type: str, **kwargs) -> torch.nn.Module:
    """Instantiate the requested model (v0 or v1)."""
    # Validate all model-specific kwargs — catches typos like "sliding_windw"
    _ = make_model_kwargs(**kwargs)
    if model_type in MODEL_REGISTRY:
        return MODEL_REGISTRY[model_type](config, **kwargs)  # type: ignore[no-any-return]
    if model_type in LAYER_VARIANTS:
        cfg = _variant_config(config.model, LAYER_VARIANTS[model_type])
        warnings.warn(
            f"{model_type}: layer_types={cfg.layer_types}, n_layers={cfg.n_layers}, "
            f"d_model={cfg.d_model}, d_ff={cfg.d_ff}, window={cfg.window}"
        )
        return Model(cfg)  # type: ignore[no-any-return]
    raise ValueError(f"Unknown model type: {model_type}")


def count_params(model: torch.nn.Module) -> tuple[int, int]:
    """Return (stored_params, trainable_params)."""
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable
