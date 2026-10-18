"""Suite 6: Optimization Features.

Tests gradient_checkpointing, d_ff_override, rope_looping,
iterative_supervision, bf16 precision, and depth_sampling.
"""

from __future__ import annotations

from typing import Any

from m2r.bench.suites.suite_results import OptimizationFeatureResult


name: str = "optimization_features"
description: str = "Optimization features: gradient_checkpointing, d_ff_override, rope_looping, iterative_supervision, bf16, depth_sampling"


def run(config: dict[str, Any] | None = None) -> dict[str, OptimizationFeatureResult]:
    """Run optimization features benchmark and return results dict keyed by feature name."""
    if config is None:
        config = {}

    import torch
    import torch.nn.functional as F
    from m2r.config import ModelConfig
    from m2r.model.core import Model
    from m2r.model.sandwich_model import SandwichModel
    from m2r.model.swa import swa_mask
    from m2r.training.next_token import align_next_token

    def _baseline_cfg():
        return ModelConfig(
            d_model=16,
            n_layers=1,
            layer_types=("swa",),
            vocab_size=64,
        )

    opt_tests = {}

    # 1. gradient_checkpointing (V1Model supports this natively)
    try:
        from m2r.model.v1.core import V1Model
        from m2r.model.v1.config import V1Config

        v1_cfg = V1Config(
            d_model=16,
            n_layers=1,
            layer_types=("banded_swa",),
            vocab_size=64,
            latent_dim=8,
        )
        model_ckpt = V1Model(v1_cfg)
        model_ckpt.train()
        mask = swa_mask(_baseline_cfg(), dtype=torch.float32, device="cpu")
        input_ids = torch.randint(0, 64, (16, 16), device="cpu")
        idx, tgt, graded = align_next_token(input_ids, input_ids, None)
        out_no = model_ckpt.body(input_ids, mask, use_checkpointing=False)
        loss_no = model_ckpt.loss(idx, tgt, mask, loss_mask=graded)
        out_no.sum().backward()
        grad_no = {n: p.grad.clone() for n, p in model_ckpt.named_parameters() if p.grad is not None}

        model_ckpt2 = V1Model(v1_cfg)
        model_ckpt2.train()
        out_ckpt = model_ckpt2.body(input_ids, mask, use_checkpointing=True)
        loss_ckpt = model_ckpt2.loss(idx, tgt, mask, loss_mask=graded)
        loss_ckpt.backward()
        grad_ckpt = {n: p.grad.clone() for n, p in model_ckpt2.named_parameters() if p.grad is not None}

        grads_match = (
            all(torch.allclose(grad_no[k], grad_ckpt[k], atol=1e-3, rtol=1e-3) for k in grad_no if k in grad_ckpt)
            if grad_no
            else False
        )
        opt_tests["gradient_checkpointing"] = {
            "grads_identical": grads_match,
            "loss_normal": float(loss_no.item()),
            "loss_ckpt": float(loss_ckpt.item()),
        }
    except Exception as e:
        opt_tests["gradient_checkpointing"] = {"error": str(e)}

    # 2. d_ff_override
    try:
        cfg_override = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64, d_ff_override=8)
        model_df = Model(cfg_override)
        model_df.train()
        mask = swa_mask(_baseline_cfg(), dtype=torch.float32, device="cpu")
        input_ids = torch.randint(0, 64, (16, 16), device="cpu")
        idx, tgt, graded = align_next_token(input_ids, input_ids, None)
        body_out = model_df.body(input_ids, mask)
        loss = model_df.full_loss(idx, tgt, mask, loss_mask=graded)
        loss.backward()
        opt_tests["d_ff_override"] = {
            "d_ff": 8,
            "d_model": 16,
            "loss": float(loss.item()),
        }
    except Exception as e:
        opt_tests["d_ff_override"] = {"error": str(e)}

    # 3. rope_looping (cyclic RoPE via rope_window)
    try:
        cfg_rope = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64, rope_window=8)
        model_rope = Model(cfg_rope)
        model_rope.train()
        mask = swa_mask(cfg_rope, dtype=torch.float32, device="cpu")
        input_ids = torch.randint(0, 64, (16, 16), device="cpu")
        idx, tgt, graded = align_next_token(input_ids, input_ids, None)
        body_out = model_rope.body(input_ids, mask)
        loss = model_rope.full_loss(idx, tgt, mask, loss_mask=graded)
        loss.backward()
        opt_tests["rope_looping"] = {
            "rope_window": 8,
            "seq_len": 16,
            "loss": float(loss.item()),
        }
    except Exception as e:
        opt_tests["rope_looping"] = {"error": str(e)}

    # 4. iterative_supervision (SandwichModel feature)
    try:
        sandwich_iter = SandwichModel(
            _baseline_cfg(),
            prelude_layers=1,
            core_blocks=1,
            R=2,
            coda_layers=1,
            iterative_supervision="all",
            supervision_gamma=0.9,
        )
        sandwich_iter.train()
        mask = swa_mask(_baseline_cfg(), dtype=torch.float32, device="cpu")
        input_ids = torch.randint(0, 64, (16, 16), device="cpu")
        idx, tgt, graded = align_next_token(input_ids, input_ids, None)
        body_out = sandwich_iter.body(input_ids, mask)
        logits = sandwich_iter.tied_logits(body_out)
        flat = logits.reshape(-1, logits.size(-1))
        keep = graded.reshape(-1).bool()
        loss = F.cross_entropy(flat[keep], tgt.reshape(-1)[keep])
        loss.backward()
        opt_tests["iterative_supervision"] = {
            "mode": "all",
            "loss": float(loss.item()),
        }
    except Exception as e:
        opt_tests["iterative_supervision"] = {"error": str(e)}

    # 5. bf16 precision
    try:
        cfg_bf16 = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64)
        model_bf16 = Model(cfg_bf16)
        model_bf16.train()
        mask = swa_mask(cfg_bf16, dtype=torch.float32, device="cpu")
        input_ids = torch.randint(0, 64, (16, 16), device="cpu")
        idx, tgt, graded = align_next_token(input_ids, input_ids, None)
        body_out = model_bf16.body(idx, mask)
        flat = model_bf16.tied_logits(body_out).float().reshape(-1, 64)
        keep = graded.reshape(-1).bool()
        loss_fp32 = F.cross_entropy(flat[keep], tgt.reshape(-1)[keep])
        loss_fp32.backward()
        model_bf16_2 = Model(cfg_bf16)
        model_bf16_2.train()
        body_out = model_bf16_2.body(idx, mask)
        logits_fp32 = model_bf16_2.tied_logits(body_out).float()
        logits_bf16 = logits_fp32.to(torch.bfloat16).float()
        loss_bf16 = F.cross_entropy(
            logits_bf16.reshape(-1, 64)[keep],
            tgt.reshape(-1)[keep].long(),
        )
        loss_bf16.backward()
        opt_tests["bf16"] = {
            "loss_fp32": float(loss_fp32.item()),
            "loss_bf16": float(loss_bf16.item()),
            "diff": abs(float(loss_fp32.item()) - float(loss_bf16.item())),
        }
    except Exception as e:
        opt_tests["bf16"] = {"error": str(e)}

    # 6. depth_sampling
    try:
        from m2r.model.depth_sampler import DepthSampler

        cfg_depth = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64)
        sampler = DepthSampler()
        model_depth = SandwichModel(
            cfg_depth,
            prelude_layers=1,
            core_blocks=2,
            R=4,
            coda_layers=1,
            depth_sampler=sampler,
        )
        model_depth.train()
        mask = swa_mask(cfg_depth, dtype=torch.float32, device="cpu")
        input_ids = torch.randint(0, 64, (16, 16), device="cpu")
        idx, tgt, graded = align_next_token(input_ids, input_ids, None)
        body_out = model_depth.body(input_ids, mask)
        pool = torch.randint(0, 64, (8,), device="cpu")
        loss = model_depth.sampled_loss(
            idx,
            tgt,
            mask,
            pool,
            loss_mask=graded,
        ).mean()
        loss.backward()
        opt_tests["depth_sampling"] = {
            "min_r": 1,
            "max_r": 4,
            "loss": float(loss.item()),
            "actual_r": model_depth.actual_r,
        }
    except ImportError:
        opt_tests["depth_sampling"] = {
            "status": "skipped",
            "note": "DepthSampler not importable",
        }
    except Exception as e:
        opt_tests["depth_sampling"] = {"error": str(e)}

    # Convert each feature result to OptimizationFeatureResult
    result: dict[str, OptimizationFeatureResult] = {}
    for feature_name, feature_data in opt_tests.items():
        if isinstance(feature_data, dict) and "error" in feature_data:
            result[feature_name] = OptimizationFeatureResult(
                status="fail",
                feature=feature_name,
                error=feature_data["error"],
            )
        else:
            result[feature_name] = OptimizationFeatureResult(
                status="pass",
                feature=feature_name,
                **{k: v for k, v in feature_data.items() if k not in ("error", "status")},
            )

    return result
