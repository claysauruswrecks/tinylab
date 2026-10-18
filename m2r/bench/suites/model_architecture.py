"""Suite 4: Model Architecture Comparison.

Tests 16 model variants (v0, v1, v2, hybrid, sandwich, composition,
rlt, coconut, lotus, codi, simcot, fprm, best_block, chain_pool,
spec_router, ultra) with minimal training to verify forward/backward.
"""

from __future__ import annotations

from typing import Any

from m2r.bench.suites.suite_results import ModelArchitectureResult
from m2r.bench.suites.suite4_structs import Suite4Result


name: str = "model_architecture"
description: str = "Model architecture comparison: 16 model variants tested with minimal training"


def run(config: dict[str, Any] | None = None) -> dict[str, ModelArchitectureResult]:
    """Run model architecture comparison and return results dict keyed by model name."""
    if config is None:
        config = {}

    import torch
    from m2r.config import ModelConfig
    from m2r.model.swa import swa_mask
    from m2r.catalog import ARCH_BUILDERS
    from m2r.bench.utils.model_factory import _make_model, _v0_cfg
    from m2r.training.next_token import align_next_token, scores_last_position

    model_names = config.get("model_names", [key for key, _family in ARCH_BUILDERS])

    # --- Composition metadata ---
    _COMPONENTS = {
        "v0": ["swa_block", "full_attention", "rms_norm", "casted_linear"],
        "v1": [
            "banded_swa",
            "vectorized_linear_attn",
            "casted_linear",
            "bottleneck_ffn",
            "qk_norm",
        ],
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
        tmp = ModelConfig(
            d_model=cfg.d_model,
            n_layers=cfg.n_layers,
            layer_types=layer_types,
            vocab_size=cfg.vocab_size,
        )
        return swa_mask(tmp, dtype=torch.float32, device=device)

    def _run_minimal_train(model, name, num_steps=2, seq_len=32, vocab_size=64, device="cpu") -> Suite4Result:
        model.train()
        losses: list[float] = []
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
                        idx,
                        tgt,
                        mask,
                        pool,
                        loss_mask=graded,
                    ).mean()
                else:
                    loss = model.full_loss(idx, tgt, mask, loss_mask=graded)
                loss.backward()
                losses.append(loss.item())
            except Exception as e:
                return Suite4Result(losses=losses, error=f"step {step}: {e}")
        return Suite4Result(losses=losses, avg_loss=sum(losses) / len(losses) if losses else None)

    suite4_results: dict[str, ModelArchitectureResult] = {}
    for mname in models_to_run:
        try:
            model = _make_model(mname)
            result = _run_minimal_train(model, mname, num_steps=2, seq_len=32, vocab_size=64, device="cpu")
            suite4_results[mname] = ModelArchitectureResult(
                status="pass" if not result.error else "fail",
                model=mname,
                losses=result.losses,
                avg_loss=result.avg_loss,
                error=result.error or "",
            )
        except Exception as e:
            suite4_results[mname] = ModelArchitectureResult(
                status="fail",
                model=mname,
                error=str(e),
            )

    return suite4_results
