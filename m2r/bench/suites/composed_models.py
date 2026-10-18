"""Suite 17: Composed Models (BestBlock, ChainPool, SpecRouter, Ultra, etc.).

Tests 16 composed model variants with forward pass, backward pass,
parameter counting, and loss computation.
"""

from __future__ import annotations

import time

from typing import Any

from m2r.bench.suites.suite_results import ComposedModelResult


name: str = "composed_models"
description: str = "Composed models: 16 variants including BestBlock, ChainPool, SpecRouter, Ultra"


def run(config: dict[str, Any] | None = None) -> dict[str, ComposedModelResult]:
    """Run composed models benchmark and return results dict."""
    if config is None:
        config = {}

    import torch
    from m2r.config import ModelConfig
    from m2r.model.best_block_model import BestBlockModel
    from m2r.model.chain_pool_model import ChainPoolModel
    from m2r.model.spec_router_model import SpecRouterModel
    from m2r.model.ultra_model import UltraModel
    from m2r.model.composition_model import CompositionModel
    from m2r.model.sandwich_model import SandwichModel
    from m2r.model.rlt_model import RLTModel
    from m2r.model.coconut_model import CoconutModel
    from m2r.model.lotus_model import LotusModel
    from m2r.model.codi_model import CodiModel
    from m2r.model.simcot_model import SimCoTModel
    from m2r.model.fprm_model import FPRMModel
    from m2r.model.v1.core import V1Model
    from m2r.model.v1.config import V1Config
    from m2r.model.core import Model, V2Model, HybridModel

    suite17_results: dict[str, Any] = {}
    suite17_results["models"] = {}

    composed_specs = [
        ("v0", {"n_layers": 2}, {}),
        ("v1", {"n_layers": 2}, {}),
        ("v2", {"n_layers": 2}, {}),
        ("hybrid", {"n_layers": 2}, {}),
        ("sandwich", {"n_layers": 2}, {}),
        ("composition", {"n_layers": 2}, {}),
        ("rlt", {"n_layers": 2}, {}),
        ("coconut", {"n_layers": 2}, {}),
        ("lotus", {"n_layers": 2}, {}),
        ("codi", {"n_layers": 2}, {}),
        ("simcot", {"n_layers": 2}, {}),
        ("fprm", {"n_layers": 2}, {}),
        ("best_block", {"n_layers": 2, "n_experts": 2}, {}),
        (
            "chain_pool",
            {"n_layers": 2},
            {"window_size": 16, "pool_stride": 4, "n_stages": 3},
        ),
        ("spec_router", {"n_layers": 2, "n_experts": 2}, {}),
        ("ultra", {"n_layers": 2, "n_experts": 2}, {}),
    ]

    for model_name, extra_kwargs, chain_kwargs in composed_specs:
        model_key = f"composed_{model_name}"
        try:
            base_cfg = ModelConfig(
                d_model=64,
                n_layers=extra_kwargs["n_layers"],
                layer_types=("swa",) * extra_kwargs["n_layers"],
                vocab_size=128,
            )

            if model_name == "v0":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = Model(cfg)
            elif model_name == "v1":
                v1_cfg = V1Config(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("banded_swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                    latent_dim=64 // 4,
                )
                comp_model = V1Model(v1_cfg)
            elif model_name == "v2":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = V2Model(cfg)
            elif model_name == "hybrid":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = HybridModel(cfg)
            elif model_name == "sandwich":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = SandwichModel(cfg, prelude_layers=1, core_blocks=1, R=1, coda_layers=1)
            elif model_name == "composition":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = CompositionModel(cfg, n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=1)
            elif model_name == "rlt":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = RLTModel(cfg, encoder_layers=1, decoder_layers=1, sliding_window=32)
            elif model_name == "coconut":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = CoconutModel(cfg, n_layers=1, latent_tokens=4)
            elif model_name == "lotus":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = LotusModel(cfg, n_layers=1, n_chains=1)
            elif model_name == "codi":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = CodiModel(cfg, n_layers=1, latent_tokens=4, discovery_lambda=1.0)
            elif model_name == "simcot":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = SimCoTModel(cfg, n_layers=1, d_mem=16)
            elif model_name == "fprm":
                cfg = ModelConfig(
                    d_model=64,
                    n_layers=extra_kwargs["n_layers"],
                    layer_types=("swa",) * extra_kwargs["n_layers"],
                    vocab_size=128,
                )
                comp_model = FPRMModel(cfg)
            elif model_name == "best_block":
                comp_model = BestBlockModel(
                    base_cfg,
                    n_layers=extra_kwargs["n_layers"],
                    n_experts=extra_kwargs["n_experts"],
                )
            elif model_name == "chain_pool":
                comp_model = ChainPoolModel(
                    base_cfg,
                    window_size=chain_kwargs.get("window_size", 16),
                    pool_stride=chain_kwargs.get("pool_stride", 4),
                    n_stages=chain_kwargs.get("n_stages", 3),
                )
            elif model_name == "spec_router":
                comp_model = SpecRouterModel(
                    base_cfg,
                    n_layers=extra_kwargs["n_layers"],
                    n_experts=extra_kwargs["n_experts"],
                )
            elif model_name == "ultra":
                comp_model = UltraModel(
                    base_cfg,
                    n_layers=extra_kwargs["n_layers"],
                    n_experts=extra_kwargs["n_experts"],
                )
            else:
                continue

            n_params = sum(p.numel() for p in comp_model.parameters())

            dummy_input = torch.randint(0, 128, (1, 32), device="cpu")
            t0 = time.perf_counter()
            output = comp_model(dummy_input)
            fwd_ms = (time.perf_counter() - t0) * 1000

            vocab_sz = base_cfg.vocab_size
            loss_fn = torch.nn.CrossEntropyLoss()
            target = torch.randint(0, vocab_sz, (1, 32), device="cpu")
            output_flat = output.view(-1, vocab_sz)
            loss = loss_fn(output_flat, target)
            loss.backward()
            bwd_ms = (time.perf_counter() - t0) * 1000

            model_info = ComposedModelResult(
                status="pass",
                n_params=n_params,
                forward_ms=fwd_ms,
                backward_ms=bwd_ms,
                loss=loss.item(),
            )
            suite17_results["models"][model_key] = model_info

        except Exception as e:
            suite17_results["models"][model_key] = ComposedModelResult(
                status="fail",
                error=str(e),
            )

    suite17_results["status"] = "pass"
    return suite17_results["models"]
