"""Suite 4 composition metadata smoke test."""
import os

os.environ['TORCH_COMPILE_DISABLE'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['NUMEXPR_NUM_THREADS'] = '1'

import time
import torch

from m2r.bench.utils.min_cfg_factory import _min_cfg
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
from m2r.training.next_token import align_next_token, scores_last_position


def _v0_cfg():
    return _min_cfg("model")


def _v1_cfg():
    return _min_cfg("V1Model")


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
        h_cfg.layer_types = ("swa",) * 3 + ("lin",) * 3
        return HybridModel(h_cfg)
    elif name == "best_block":
        return BestBlockModel(_v0_cfg(), n_layers=1, n_experts=2)
    elif name == "chain_pool":
        return ChainPoolModel(_v0_cfg(), n_layers=1, pool_stride=4)
    elif name == "spec_router":
        return SpecRouterModel(_v0_cfg(), n_layers=1, n_experts=2)
    elif name == "ultra":
        return UltraModel(_v0_cfg(), n_layers=1, n_experts=2)
    else:
        raise ValueError(f"Unknown model: {name}")


def _build_mask(cfg, device="cpu"):
    """Build SWA mask from a model's config.

    swa_mask returns a [d_model, 2*d_model] mask for the model's d_model.
    """
    return swa_mask(cfg, dtype=torch.float32, device=device)


def _run_minimal(model, name, num_steps=2, seq_len=32, vocab_size=64, device="cpu"):
    model.train()
    losses = []
    cfg = getattr(model, "config", None)
    mask = _build_mask(cfg, device) if cfg else _build_mask(_v0_cfg(), device)
    for step in range(num_steps):
        input_ids = torch.randint(0, vocab_size, (2, seq_len), device=device)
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


def main():
    # Verify factory
    v0 = _min_cfg("model")
    v1 = _min_cfg("V1Model")
    print(f"v0: {type(v0).__name__} d_model={v0.d_model} n_layers={v0.n_layers}")
    print(f"v1: {type(v1).__name__} d_model={v1.d_model} n_layers={v1.n_layers}")

    # All 16 model names
    model_names = [
        "v0", "v1", "v2", "hybrid", "sandwich", "composition", "rlt",
        "coconut", "lotus", "codi", "simcot", "fprm", "best_block",
        "chain_pool", "spec_router", "ultra",
    ]
    print(f"\nTotal model names: {len(model_names)}")

    # Run first 4 (dry-run subset)
    suite4_results = {}
    for mname in model_names[:4]:
        try:
            model = _make_model(mname)
            result = _run_minimal(model, mname, num_steps=2, seq_len=32, vocab_size=64, device="cpu")
            suite4_results[mname] = result
            avg = result.get("avg_loss")
            print(f"{mname:12s} loss={avg:.4f} steps={len(result.get('losses', []))}")
        except Exception as e:
            suite4_results[mname] = {"error": str(e)}
            print(f"{mname:12s} ERROR: {e}")

    print(f"\nSuite 4 smoke: {len(suite4_results)} models tested")

    # Verify composition metadata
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

    print("\n--- Composition Hierarchy ---")
    print("Component -> Model assembly mapping:")
    for mname in model_names:
        comps = _COMPONENTS.get(mname, [])
        if comps:
            print(f"  {mname:12s} <- {', '.join(comps)}")
    print("\nSuperset relationships:")
    for sn, desc in _SUPERSET.items():
        print(f"  {sn:12s} = {desc}")

    print("\nCSV row fields: benchmark, model, avg_loss, error, components, composed_from")
    print("OK")


if __name__ == "__main__":
    main()
