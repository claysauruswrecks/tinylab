"""Suite 4: Model Architecture + Variants Benchmark.

Tests 16 model families with forward/backward training AND
component-level metrics (throughput, loss, L3, TPS/LPS) at multiple
sequence lengths.

Usage:
    uv run python -m tinylab.bench.suites.model_architecture --dry-run
    uv run python -m tinylab.bench.suites.model_architecture --seq-lens 256 512 1024
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import torch

from .suite_results import ModelArchitectureResult


name: str = "model_architecture"
description: str = "Model architecture comparison: 16 families x forward/backward + 4-axis component metrics"
catalog_components: tuple[str, ...] = ()  # Full-family suite, not a component timer


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run model architecture comparison + variants benchmark and return results dict keyed by model name."""
    if config is None:
        config = {}

    from tinylab.config import ModelConfig
    from tinylab.model.swa import swa_mask
    from tinylab.catalog import ARCH_BUILDERS, BENCH_TRAIN_ROWS
    from tinylab.bench.utils.model_factory import _make_model, _v0_cfg
    from tinylab.training.next_token import align_next_token, scores_last_position
    from .bench_all_families import build_model, _estimate_l3_mb

    model_names = config.get("model_names", [key for key, _family in ARCH_BUILDERS])
    seq_lens = config.get("seq_lens", [256, 512])
    d_model = config.get("d_model", 64)
    n_layers = config.get("n_layers", 2)
    batch_size = 1
    vocab_size = 256
    dry_run = config.get("dry_run", True)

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

    models_to_run = model_names[:4] if dry_run else model_names

    results: dict[str, Any] = {}

    for mname in models_to_run:
        family_results: dict[str, Any] = {}

        # --- Part A: Forward/Backward training (Suite 4 core) ---
        try:
            model = _make_model(mname)
            model.train()
            cfg = getattr(model, "config", None)
            mask = _build_mask(cfg) if cfg else _build_mask(_v0_cfg())

            losses: list[float] = []
            num_steps = 2
            for step in range(num_steps):
                input_ids = torch.randint(0, 64, (32, 32), device="cpu")
                try:
                    body_out = model.body(input_ids, mask)
                    logits = model.tied_logits(body_out)
                    idx, tgt, graded = align_next_token(
                        input_ids, input_ids, None,
                        last_position_only=scores_last_position(model),
                    )
                    if mname == "v1":
                        loss = model.loss(idx, tgt, mask, loss_mask=graded)
                    elif mname == "sandwich":
                        pool = torch.randint(0, 64, (8,), device="cpu")
                        loss = model.sampled_loss(idx, tgt, mask, pool, loss_mask=graded).mean()
                    else:
                        loss = model.full_loss(idx, tgt, mask, loss_mask=graded)
                    loss.backward()
                    losses.append(loss.item())
                except Exception as e:
                    family_results["status"] = "fail"
                    family_results["error"] = f"step {step}: {e}"
                    family_results["components"] = _COMPONENTS.get(mname, [])
                    family_results["composed_from"] = _SUPERSET.get(mname, "")
                    results[mname] = family_results
                    break
            else:
                family_results["status"] = "pass"
                family_results["avg_loss"] = sum(losses) / len(losses) if losses else None
                family_results["losses"] = losses
        except Exception as e:
            family_results["status"] = "fail"
            family_results["error"] = str(e)
            family_results["components"] = _COMPONENTS.get(mname, [])
            family_results["composed_from"] = _SUPERSET.get(mname, "")
            results[mname] = family_results
            continue

        # --- Part B: Component-level metrics (merged from Suite 20) ---
        try:
            overrides = {"fp_thresh": 0.01, "max_iter": 10} if mname in ("fprm", "v0-fprm") else {}
            model2, mask2 = build_model(
                mname,
                d_model=d_model,
                n_layers=n_layers,
                cfg_overrides=overrides,
            )

            seq_data: dict[str, dict[str, float]] = {}
            for seq_len in seq_lens:
                idx = torch.randint(0, vocab_size, (batch_size, seq_len))

                # Axis 1: Forward throughput
                t0 = time.perf_counter()
                steps = 20
                out = None
                for _ in range(steps):
                    if mask2 is not None:
                        out = model2.body(idx, mask2)
                    else:
                        out = model2.body(idx, None)
                elapsed_ms = (time.perf_counter() - t0) / steps * 1000
                fwd_ms = round(elapsed_ms, 3)
                tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1) if fwd_ms > 0 else 0

                # Axis 2: Loss per step
                out_tensor = out
                if out_tensor is not None and out_tensor.numel() > 0:
                    out_mean = out_tensor.float().mean()
                    if out_mean.is_floating_point():
                        device = out_tensor.device
                        target = torch.zeros((), device=device)
                        loss = torch.nn.functional.mse_loss(out_mean, target).item()
                    else:
                        loss = 0.0
                else:
                    loss = 0.0
                lps = round(loss, 6)

                # Axis 3: L3 cache MB
                l3_mb = round(_estimate_l3_mb(model2), 2)

                # Axis 4: TPS/LPS ratio
                tps_lps = round(tok_s / lps, 2) if lps > 0 else 0

                seq_data[f"seq_{seq_len}"] = {
                    "forward_ms": fwd_ms,
                    "tok_s": tok_s,
                    "loss_step": lps,
                    "l3_cache_mb": l3_mb,
                    "tps_lps_ratio": tps_lps,
                    "seq_len": seq_len,
                }

            family_results["seq_results"] = seq_data
            family_results["components"] = _COMPONENTS.get(mname, [])
            family_results["composed_from"] = _SUPERSET.get(mname, "")

        except Exception as e:
            family_results["status"] = "fail"
            family_results["error"] = str(e)
            family_results["components"] = _COMPONENTS.get(mname, [])
            family_results["composed_from"] = _SUPERSET.get(mname, "")

        results[mname] = family_results

    return results


def _build_mask(cfg, device="cpu"):
    """Build attention mask from config."""
    from tinylab.config import ModelConfig
    from tinylab.model.swa import swa_mask
    layer_types = cfg.layer_types if hasattr(cfg, "layer_types") and cfg.layer_types else ("swa",)
    try:
        tmp = ModelConfig(
            d_model=cfg.d_model,
            n_layers=cfg.n_layers,
            layer_types=layer_types,
            vocab_size=cfg.vocab_size,
        )
    except (TypeError, Exception):
        # Pydantic frozen model or other construction issue — use smallest viable config
        tmp = ModelConfig(
            d_model=max(cfg.d_model, 64),
            n_layers=max(cfg.n_layers, 2),
            layer_types=tuple(layer_types),
            vocab_size=cfg.vocab_size,
        )
    return swa_mask(tmp, dtype=torch.float32, device=device)
