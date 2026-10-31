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
from ..model.core import Model, V2Model
from ..model.hybrid_model import HybridModel as HybridModelNew
from ..model.hybrid_v2_model import HybridV2Model
from ..model.hybrid_v3_model import HybridV3Model
from ..model.codi_model import CodiModel
from ..model.composition_model import CompositionModel
from ..model.coconut_model import CoconutModel
from ..model.fprm_model import FPRMModel
from ..model.lotus_model import LotusModel
from ..model.rlt_model import RLTModel
from ..model.sandwich_model import SandwichModel
from ..model.codi_allswa_model import CodiAllSWAModel
from ..model.codi_model import CodiModel
from ..model.fast_simcot_model import FastSimCoTModel
from ..model.simcot_allswa_model import SimCoTAllSWAModel
from ..model.simcot_model import SimCoTModel
from ..model.simv1_model import SimV1Model
from ..model.v1.core import V1Model, V1Config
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
    # V1 uses unicode tokenizer by default (vocab_size=16384).
    # For AMX BPE, the tokenizer also has 16384 vocab but different token
    # semantics (whole words vs bytes). Keep config vocab_size as-is.
    # For HuggingFace BPE (131072 vocab), clamp to model's vocab_size.
    if v1_cfg.vocab_size > 16384:
        v1_cfg.vocab_size = config.model.vocab_size
    return V1Model(v1_cfg)  # type: ignore[no-any-return]


@register_model("v2")
def _build_v2(config: Config, **kwargs) -> torch.nn.Module:
    # V2: all LinearAttentionBlock layers, same config as V0
    return V2Model(config.model)  # type: ignore[no-any-return]


@register_model("hybrid")
def _build_hybrid(config: Config, **kwargs) -> torch.nn.Module:
    # Hybrid: GRU memory + Linear Attention + Sliding Window
    n_gru = int(kwargs.get("n_gru", 2))
    n_lin = int(kwargs.get("n_lin", 2))
    n_swa = int(kwargs.get("n_swa", 2))
    d_mem = int(kwargs.get("d_mem", 64))
    model = HybridModelNew(
        config.model,
        n_gru=n_gru,
        n_lin=n_lin,
        n_swa=n_swa,
        d_mem=d_mem,
    )
    warnings.warn(
        "HybridModel: n_gru={}, n_lin={}, n_swa={}, d_mem={}, params={:,}".format(
            n_gru, n_lin, n_swa, d_mem, model.stored_params()
        )
    )
    return model  # type: ignore[no-any-return]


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
        moe_routing=bool(kwargs.get("moe_routing", False)),
        moe_routes=int(kwargs.get("moe_routes", 4)),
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


@register_model("hybridv2")
def _build_hybridv2(config: Config, **kwargs) -> torch.nn.Module:
    # HybridV2: 1 GRU + (n_layers-1) LinearAttn — GRU for intelligence,
    # LinearAttn for O(T) speed.
    n_layers = int(kwargs.get("n_layers", 6))
    d_mem = int(kwargs.get("d_mem", 64))
    model = HybridV2Model(config.model, n_layers=n_layers, d_mem=d_mem)
    warnings.warn("HybridV2Model: n_layers={}, d_mem={}, params={:,}".format(n_layers, d_mem, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("hybridv3")
def _build_hybridv3(config: Config, **kwargs) -> torch.nn.Module:
    # HybridV3: n_layers LinearAttn + 1 GRU readout — V2 speed + SimCoT intelligence.
    # No GRU at init (avoids sequential bottleneck), GRU only at readout.
    n_layers = int(kwargs.get("n_layers", 6))
    d_mem = int(kwargs.get("d_mem", 64))
    model = HybridV3Model(config.model, n_layers=n_layers, d_mem=d_mem)
    warnings.warn("HybridV3Model: n_layers={}, d_mem={}, params={:,}".format(n_layers, d_mem, model.stored_params()))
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
    # Apply model-specific config (all-SWA, d_state=16, d_ff=512)
    model_cfg = config.model.model("simcot")
    d_mem = int(kwargs.get("d_mem", model_cfg.d_model))
    model = SimCoTModel(model_cfg, n_layers=int(kwargs.get("n_layers", 6)), d_mem=d_mem)
    warnings.warn("SimCoTModel: d_mem={}, params={:,}".format(d_mem, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("simv1")
def _build_simv1(config: Config, **kwargs) -> torch.nn.Module:
    # SimV1: single-path SWA + GRU memory — SimCoT speed with fewer params.
    # No encoder/decoder split (single path), SWA blocks (no pos_emb overhead).
    model_cfg = config.model.model("simv1")
    n_layers = int(kwargs.get("n_layers", 6))
    d_mem = int(kwargs.get("d_mem", 16))
    model = SimV1Model(model_cfg, n_layers=n_layers, d_mem=d_mem)
    warnings.warn("SimV1Model: n_layers={}, d_mem={}, params={:,}".format(n_layers, d_mem, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("simcot-allswa")
def _build_simcot_allswa(config: Config, **kwargs) -> torch.nn.Module:
    """Single-path all-SWA SimCoT with structured memory.

    Merges simcot's encoder/decoder split into a single path of SWA blocks.
    Keeps the GRU memory and attention-projection readout.
    """
    model_cfg = config.model.model("simcot-allswa")
    n_layers = int(kwargs.get("n_layers", 6))
    d_mem = int(kwargs.get("d_mem", 16))
    gru_sequence_loss = bool(kwargs.get("gru_sequence_loss", False))
    scheduled_sampling = bool(kwargs.get("scheduled_sampling", False))
    imitation_loss = bool(kwargs.get("imitation_loss", False))
    imitation_lambda = float(kwargs.get("imitation_lambda", 0.5))
    professor_forcing = bool(kwargs.get("professor_forcing", False))
    noise_scale = float(kwargs.get("noise_scale", 0.3))
    model = SimCoTAllSWAModel(
        model_cfg, n_layers=n_layers, d_mem=d_mem,
        gru_sequence_loss=gru_sequence_loss,
        scheduled_sampling=scheduled_sampling,
        imitation_loss=imitation_loss,
        imitation_lambda=imitation_lambda,
        professor_forcing=professor_forcing,
        noise_scale=noise_scale,
    )
    warnings.warn("SimCoTAllSWAModel: n_layers={}, d_mem={}, gru_seq={}, sched={}, imitation={}, lambda={:.1f}, prof={}, noise={:.2f}, params={:,}".format(
        n_layers, d_mem, gru_sequence_loss, scheduled_sampling, imitation_loss, imitation_lambda, professor_forcing, noise_scale, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("codi-allswa")
def _build_codi_allswa(config: Config, **kwargs) -> torch.nn.Module:
    """Single-path all-SWA Codi with discovery head.

    Merges codi's encoder/decoder split into a single path of SWA blocks.
    Keeps the discovery head mechanism (auxiliary vocab prediction loss).
    """
    discovery_lambda = float(kwargs.get("discovery_lambda", 0.1))
    n_layers = int(kwargs.get("n_layers", 6))
    latent_tokens = int(kwargs.get("latent_tokens", 4))
    model = CodiAllSWAModel(config.model, n_layers=n_layers, latent_tokens=latent_tokens, discovery_lambda=discovery_lambda)
    warnings.warn("CodiAllSWAModel: n_layers={}, latent_tokens={}, discovery_lambda={}, params={:,}".format(n_layers, latent_tokens, discovery_lambda, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("fastsimcot")
def _build_fastsimcot(config: Config, **kwargs) -> torch.nn.Module:
    # FastSimCoT: optimized SimCoT with single-path architecture,
    # shared GRU projections, and efficient readout.
    model_cfg = config.model.model("fastsimcot")
    n_layers = int(kwargs.get("n_layers", 6))
    d_mem = int(kwargs.get("d_mem", model_cfg.d_model))
    sequence_loss = bool(kwargs.get("sequence_loss", False))
    gru_sequence_loss = bool(kwargs.get("gru_sequence_loss", False))
    autoregressive_loss = bool(kwargs.get("autoregressive_loss", False))
    bce_loss = bool(kwargs.get("bce_loss", False))
    scheduled_sampling = bool(kwargs.get("scheduled_sampling", False))
    init_scheme = kwargs.get("init_scheme", "kaiming") or "kaiming"
    banned_tokens = kwargs.get("banned_tokens", None)
    model = FastSimCoTModel(
        model_cfg, n_layers=n_layers, d_mem=d_mem,
        sequence_loss=sequence_loss, gru_sequence_loss=gru_sequence_loss,
        autoregressive_loss=autoregressive_loss, bce_loss=bce_loss,
        scheduled_sampling=scheduled_sampling,
        init_scheme=init_scheme,
        banned_tokens=banned_tokens,
    )
    warnings.warn("FastSimCoTModel: n_layers={}, d_mem={}, seq_loss={}, gru_seq_loss={}, ar_loss={}, bce_loss={}, sched_sampling={}, init_scheme={}, banned={}, params={:,}".format(
        n_layers, d_mem, sequence_loss, gru_sequence_loss, autoregressive_loss, bce_loss, scheduled_sampling, init_scheme or "kaiming", len(banned_tokens) if banned_tokens else 0, model.stored_params()))
    return model  # type: ignore[no-any-return]


@register_model("composition")
def _build_composition(config: Config, **kwargs) -> torch.nn.Module:
    n_rounds = int(kwargs.get("n_rounds", 3))
    n_experts = int(kwargs.get("n_experts", 4))
    depth_scale = float(kwargs.get("depth_scale", 0.1))
    model = CompositionModel(
        config.model,
        n_rounds=n_rounds,
        n_experts=n_experts,
        depth_scale=depth_scale,
    )
    warnings.warn(
        "CompositionModel: rounds={}, experts={}, scale={}, params={:,}".format(
            n_rounds, n_experts, depth_scale, model.stored_params()
        )
    )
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
