"""Suite 4: Model Architecture Comparison.

Tests 16 model variants (v0, v1, v2, hybrid, sandwich, composition,
rlt, coconut, lotus, codi, simcot, fprm, best_block, chain_pool,
spec_router, ultra) with minimal training to verify forward/backward.
"""

from __future__ import annotations

from typing import Any


name: str = "model_architecture"
description: str = "Model architecture comparison: 16 model variants tested with minimal training"


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run model architecture comparison and return results dict keyed by model name."""
    if config is None:
        config = {}

    import torch
    from m2r.config import ModelConfig
    from m2r.model.core import Model, V2Model, HybridModel
    from m2r.model.v1.core import V1Model
    from m2r.model.v1.config import V1Config
    from m2r.model.sandwich_model import SandwichModel
    from m2r.model.composition_model import CompositionModel
    from m2r.model.rlt_model import RLTModel
    from m2r.model.coconut_model import CoconutModel
    from m2r.model.lotus_model import LotusModel
    from m2r.model.codi_model import CodiModel
    from m2r.model.simcot_model import SimCoTModel
    from m2r.model.fprm_model import FPRMModel
    from m2r.model.best_block_model import BestBlockModel
    from m2r.model.chain_pool_model import ChainPoolModel
    from m2r.model.spec_router_model import SpecRouterModel
    from m2r.model.ultra_model import UltraModel
    from m2r.model.swa import swa_mask
    from m2r.catalog import ARCH_BUILDERS
    from m2r.bench.utils.min_cfg_factory import _min_cfg
    from m2r.training.next_token import align_next_token, scores_last_position

    # --- Config factories ---
    def _v0_cfg():
        return _min_cfg("model")

    def _v1_cfg():
        return _min_cfg("V1Model")

    # --- Model builders ---
    def _make_model(name):
        if name == "v0":
            return Model(_v0_cfg())
        elif name == "v1":
            return V1Model(_v1_cfg())
        elif name == "sandwich":
            return SandwichModel(_v0_cfg(), prelude_layers=1, core_blocks=1, R=1, coda_layers=1)
        elif name == "composition":
            return CompositionModel(_v0_cfg(), n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=1)
        elif name == "rlt":
            return RLTModel(_v0_cfg(), encoder_layers=1, decoder_layers=1, sliding_window=32)
        elif name == "coconut":
            return CoconutModel(_v0_cfg(), n_layers=1, latent_tokens=4)
        elif name == "lotus":
            return LotusModel(_v0_cfg(), n_layers=1, n_chains=1)
        elif name == "codi":
            return CodiModel(_v0_cfg(), n_layers=1, latent_tokens=4, discovery_lambda=1.0)
        elif name == "simcot":
            return SimCoTModel(_v0_cfg(), n_layers=1, d_mem=16)
        elif name == "fprm":
            return FPRMModel(_v0_cfg())
        elif name == "v2":
            return V2Model(_v0_cfg())
        elif name == "hybrid":
            h_cfg = _v0_cfg()
            h_cfg.n_layers = 6
            h_cfg.layer_types = ("swa", "swa", "swa", "lin", "lin", "lin")
            return HybridModel(h_cfg)
        elif name == "best_block":
            return BestBlockModel(_v0_cfg(), n_layers=1, n_experts=2)
        elif name == "chain_pool":
            return ChainPoolModel(_v0_cfg(), n_layers=1, latent_tokens=4, sliding_window=32)
        elif name == "spec_router":
            return SpecRouterModel(_v0_cfg(), n_layers=1, n_experts=2)
        elif name == "ultra":
            return UltraModel(_v0_cfg(), n_layers=1, n_experts=2)
        else:
            raise ValueError(f"Unknown model: {name}")

    model_names = config.get("model_names", [key for key, _family in ARCH_BUILDERS])

    # --- Composition metadata ---
    _COMPONENTS = {
        "v0": ["swa_block", "full_attention", "rms_norm", "casted_linear"],
        "v1": ["banded_swa", "vectorized_linear_attn", "casted_linear", "bottleneck_ffn", "qk_norm"],
        "v2": ["linear_attn", "casted_linear"],
        "hybrid": ["swa_block", "linear_attn", "rms_norm", "casted_linear"],
        "sandwich": ["swa_block", "loop_block", "rms_norm"],
        "composition": ["swa_block", "linear_attn", "rms_norm"],
        "rlt": ["swa_block", "linear_attn", "rms_norm"],
        "coconut": ["swa_block", "rms_norm", "pool_attention"],
        "lotus": ["swa_block", "pool_attention", "rms_norm"],
        "codi": ["swa_block", "rms_norm"],
        "simcot": ["swa_block", "rms_norm"],
        "fprm": ["swa_block", "rms_norm"],
        "best_block": ["v0_components", "moe_mlp", "mor_router", "loop_block"],
        "chain_pool": ["swa_block", "pool_attention", "rms_norm"],
        "spec_router": ["swa_block", "moe_mlp", "mor_router", "rms_norm"],
        "ultra": ["v0_components", "moe_mlp", "mor_router", "spectral_normed_linear"],
    }

    _SUPERSET = {
        "best_block": "v0 + moe_mlp + mor_router + loop_block",
        "ultra": "v0 + moe_mlp + mor_router + spectral_normed_linear",
        "hybrid": "v0 + linear_attn layers",
        "spec_router": "v0 + moe_mlp + mor_router",
    }

    dry_run = config.get("dry_run", True)
    if dry_run:
        models_to_run = model_names[:4]
    else:
        models_to_run = model_names

    def _build_mask(cfg, device="cpu"):
        layer_types = cfg.layer_types if hasattr(cfg, "layer_types") and cfg.layer_types else ("swa",)
        tmp = ModelConfig(d_model=cfg.d_model, n_layers=cfg.n_layers,
                          layer_types=layer_types, vocab_size=cfg.vocab_size)
        return swa_mask(tmp, dtype=torch.float32, device=device)

    def _run_minimal_train(model, name, num_steps=2, seq_len=32, vocab_size=64, device="cpu"):
        model.train()
        losses = []
        cfg = getattr(model, "config", None)
        mask = _build_mask(cfg, device) if cfg else _build_mask(_v0_cfg(), device)
        for step in range(num_steps):
            input_ids = torch.randint(0, vocab_size, (seq_len, seq_len), device=device)
            try:
                body_out = model.body(input_ids, mask)
                logits = model.tied_logits(body_out)
                idx, tgt, graded = align_next_token(
                    input_ids,
                    input_ids,
                    None,
                    last_position_only=scores_last_position(model),
                )
                if name == "v1":
                    loss = model.loss(idx, tgt, mask, loss_mask=graded)
                elif name == "sandwich":
                    pool = torch.randint(0, vocab_size, (8,), device=device)
                    loss = model.sampled_loss(
                        idx, tgt, mask, pool, loss_mask=graded,
                    ).mean()
                else:
                    loss = model.full_loss(idx, tgt, mask, loss_mask=graded)
                loss.backward()
                losses.append(loss.item())
            except Exception as e:
                return {"losses": losses, "error": f"step {step}: {e}"}
        return {"losses": losses, "avg_loss": sum(losses) / len(losses) if losses else None}

    suite4_results = {}
    for mname in models_to_run:
        try:
            model = _make_model(mname)
            result = _run_minimal_train(model, mname, num_steps=2, seq_len=32, vocab_size=64, device="cpu")
            suite4_results[mname] = result
        except Exception as e:
            suite4_results[mname] = {"error": str(e)}

    return suite4_results
