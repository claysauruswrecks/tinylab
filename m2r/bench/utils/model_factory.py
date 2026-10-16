"""Shared model factory for benchmark suites.

Extracted from ``suite4_smoke.py`` and ``model_architecture.py`` to eliminate
duplication of ``_make_model()``, ``_v0_cfg()``, and ``_v1_cfg()``.
"""

from __future__ import annotations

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
