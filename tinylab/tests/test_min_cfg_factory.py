"""Tests for tinylab.bench.utils.min_cfg_factory — minimal config factory.

Validates that _min_cfg and _min_cfg_with_kwargs return correct configs
for every supported model type, and that those configs can instantiate
their corresponding models.
"""

import pytest
import torch
from tinylab.config import ModelConfig
from tinylab.model.v1.config import V1Config
from tinylab.bench.utils.min_cfg_factory import _min_cfg, _min_cfg_with_kwargs


class TestMinCfgBase:
    """Test _min_cfg returns valid configs."""

    def test_min_cfg_model_returns_modelconfig(self):
        """_min_cfg('model') returns a ModelConfig."""
        cfg = _min_cfg("model")
        assert isinstance(cfg, ModelConfig)
        assert cfg.d_model == 32
        assert cfg.n_layers == 2
        assert cfg.vocab_size == 64

    def test_min_cfg_v1_returns_v1config(self):
        """_min_cfg('V1Model') returns a V1Config."""
        cfg = _min_cfg("V1Model")
        assert isinstance(cfg, V1Config)
        assert cfg.d_model == 256
        assert cfg.n_layers == 6
        assert cfg.d_head == 32
        assert cfg.latent_dim == 128

    def test_min_cfg_unknown_raises(self):
        """_min_cfg raises ValueError for unknown model type."""
        with pytest.raises(ValueError, match="Unknown model type"):
            _min_cfg("nonexistent")

    def test_min_cfg_coconut(self):
        """_min_cfg('CoconutModel') returns config with coconut overrides."""
        cfg = _min_cfg("CoconutModel")
        assert isinstance(cfg, ModelConfig)
        assert cfg.n_layers == 1
        assert cfg.layer_types == ("swa",)

    def test_min_cfg_simcot(self):
        """_min_cfg('SimCoTModel') returns config with simcot overrides."""
        cfg = _min_cfg("SimCoTModel")
        assert isinstance(cfg, ModelConfig)
        assert cfg.n_layers == 1
        assert cfg.layer_types == ("swa",)

    def test_min_cfg_bestblock(self):
        """_min_cfg('BestBlockModel') returns config with MoE overrides."""
        cfg = _min_cfg("BestBlockModel")
        assert isinstance(cfg, ModelConfig)
        assert cfg.n_experts == 8
        assert cfg.k_experts == 4
        assert cfg.moe_layers == (0, 1)

    def test_min_cfg_ultra(self):
        """_min_cfg('UltraModel') returns config with MoE overrides."""
        cfg = _min_cfg("UltraModel")
        assert isinstance(cfg, ModelConfig)
        assert cfg.n_experts == 16
        assert cfg.k_experts == 4
        assert cfg.moe_layers == (0, 1)

    def test_min_cfg_all_supported_types(self):
        """_min_cfg works for all supported model types."""
        supported = [
            "model",
            "V1Model",
            "CoconutModel",
            "CodiModel",
            "SimCoTModel",
            "CompositionModel",
            "RLTModel",
            "FPRMModel",
            "SandwichModel",
            "ChainPoolModel",
            "LotusModel",
            "SpecRouterModel",
            "BestBlockModel",
            "UltraModel",
        ]
        for name in supported:
            cfg = _min_cfg(name)
            assert cfg is not None
            assert cfg.d_model > 0
            assert cfg.n_layers > 0
            assert cfg.vocab_size > 0

    def test_min_cfg_codi(self):
        """_min_cfg('CodiModel') returns a standard ModelConfig."""
        cfg = _min_cfg("CodiModel")
        assert isinstance(cfg, ModelConfig)
        assert cfg.d_model == 32
        assert cfg.n_layers == 2

    def test_min_cfg_fprm(self):
        """_min_cfg('FPRMModel') returns a standard ModelConfig."""
        cfg = _min_cfg("FPRMModel")
        assert isinstance(cfg, ModelConfig)
        assert cfg.d_model == 32
        assert cfg.n_layers == 2

    def test_min_cfg_sandwich(self):
        """_min_cfg('SandwichModel') returns a standard ModelConfig."""
        cfg = _min_cfg("SandwichModel")
        assert isinstance(cfg, ModelConfig)
        assert cfg.d_model == 32
        assert cfg.n_layers == 2

    def test_min_cfg_lotus(self):
        """_min_cfg('LotusModel') returns a standard ModelConfig."""
        cfg = _min_cfg("LotusModel")
        assert isinstance(cfg, ModelConfig)
        assert cfg.d_model == 32
        assert cfg.n_layers == 2


class TestMinCfgWithKwargs:
    """Test _min_cfg_with_kwargs returns config + model kwargs."""

    def test_min_cfg_with_kwargs_model(self):
        """_min_cfg_with_kwargs('model') returns empty model_kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("model")
        assert "d_model" in cfg_dict
        assert cfg_dict["d_model"] == 32
        assert model_kwargs == {}

    def test_min_cfg_with_kwargs_coconut(self):
        """_min_cfg_with_kwargs('CoconutModel') returns model kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("CoconutModel")
        assert model_kwargs["n_layers"] == 1
        assert model_kwargs["latent_tokens"] == 1

    def test_min_cfg_with_kwargs_simcot(self):
        """_min_cfg_with_kwargs('SimCoTModel') returns model kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("SimCoTModel")
        assert model_kwargs["n_layers"] == 1
        assert model_kwargs["d_mem"] == 16

    def test_min_cfg_with_kwargs_composition(self):
        """_min_cfg_with_kwargs('CompositionModel') returns model kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("CompositionModel")
        assert model_kwargs["n_rounds"] == 2
        assert model_kwargs["n_experts"] == 2
        assert "n_blocks" not in model_kwargs  # n_blocks removed from CompositionModel

    def test_min_cfg_with_kwargs_rlt(self):
        """_min_cfg_with_kwargs('RLTModel') returns model kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("RLTModel")
        assert model_kwargs["encoder_layers"] == 1
        assert model_kwargs["decoder_layers"] == 1
        assert model_kwargs["sliding_window"] == 32

    def test_min_cfg_with_kwargs_chainpool(self):
        """_min_cfg_with_kwargs('ChainPoolModel') returns model kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("ChainPoolModel")
        assert model_kwargs["pool_stride"] == 4

    def test_min_cfg_with_kwargs_specrouter(self):
        """_min_cfg_with_kwargs('SpecRouterModel') returns model kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("SpecRouterModel")
        assert model_kwargs["n_experts"] == 4
        assert model_kwargs["temperature"] == 0.1

    def test_min_cfg_with_kwargs_bestblock(self):
        """_min_cfg_with_kwargs('BestBlockModel') returns model kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("BestBlockModel")
        assert model_kwargs["eps"] == 1e-8

    def test_min_cfg_with_kwargs_ultra(self):
        """_min_cfg_with_kwargs('UltraModel') returns model kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("UltraModel")
        assert model_kwargs["eps"] == 1e-8

    def test_min_cfg_with_kwargs_v1model(self):
        """_min_cfg_with_kwargs('V1Model') returns empty model_kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("V1Model")
        assert model_kwargs == {}
        assert cfg_dict["d_model"] == 256

    def test_min_cfg_with_kwargs_unknown_raises(self):
        """_min_cfg_with_kwargs raises for unknown model type."""
        with pytest.raises(ValueError, match="Unknown model type"):
            _min_cfg_with_kwargs("nonexistent")

    def test_min_cfg_with_kwargs_codi(self):
        """_min_cfg_with_kwargs('CodiModel') returns empty model_kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("CodiModel")
        assert model_kwargs == {}

    def test_min_cfg_with_kwargs_fprm(self):
        """_min_cfg_with_kwargs('FPRMModel') returns empty model_kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("FPRMModel")
        assert model_kwargs == {}

    def test_min_cfg_with_kwargs_lotus(self):
        """_min_cfg_with_kwargs('LotusModel') returns empty model_kwargs."""
        cfg_dict, model_kwargs = _min_cfg_with_kwargs("LotusModel")
        assert model_kwargs == {}


class TestConfigValidity:
    """Test that returned configs can actually instantiate models."""

    def test_min_cfg_model_instantiates(self):
        """ModelConfig from _min_cfg('model') creates a Model."""
        from tinylab.model.core import Model

        cfg = _min_cfg("model")
        model = Model(cfg)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, 32)

    def test_min_cfg_v1_instantiates(self):
        """V1Config from _min_cfg('V1Model') creates a V1Model."""
        from tinylab.model.v1.core import V1Model

        cfg = _min_cfg("V1Model")
        model = V1Model(cfg)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, 256)

    def test_min_cfg_coconut_instantiates(self):
        """CoconutModel config from _min_cfg instantiates."""
        from tinylab.model.coconut_model import CoconutModel

        cfg = _min_cfg("CoconutModel")
        kwargs = {"n_layers": 1, "latent_tokens": 1}
        model = CoconutModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 32)

    def test_min_cfg_simcot_instantiates(self):
        """SimCoTModel config from _min_cfg instantiates."""
        from tinylab.model.simcot_model import SimCoTModel

        cfg = _min_cfg("SimCoTModel")
        kwargs = {"n_layers": 1, "d_mem": 16}
        model = SimCoTModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 32)

    def test_min_cfg_bestblock_instantiates(self):
        """BestBlockModel config from _min_cfg instantiates."""
        from tinylab.model.best_block_model import BestBlockModel

        cfg = _min_cfg("BestBlockModel")
        kwargs = {"n_layers": 1, "n_experts": 2, "spectral_eps": 1e-8}
        model = BestBlockModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, 32)

    def test_min_cfg_ultra_instantiates(self):
        """UltraModel config from _min_cfg instantiates."""
        from tinylab.model.ultra_model import UltraModel

        cfg = _min_cfg("UltraModel")
        kwargs = {
            "n_layers": 1,
            "n_experts": 2,
            "spectral_norm": True,
            "spectral_eps": 1e-8,
        }
        model = UltraModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, 32)

    def test_min_cfg_rlt_instantiates(self):
        """RLTModel config from _min_cfg instantiates."""
        from tinylab.model.rlt_model import RLTModel

        cfg = _min_cfg("RLTModel")
        kwargs = {"encoder_layers": 1, "decoder_layers": 1, "sliding_window": 32}
        model = RLTModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 32)

    def test_min_cfg_composition_instantiates(self):
        """CompositionModel config from _min_cfg instantiates."""
        from tinylab.model.composition_model import CompositionModel

        cfg = _min_cfg("CompositionModel")
        kwargs = {"n_rounds": 2, "n_experts": 2, "n_shared": 1}
        model = CompositionModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, 32)

    def test_min_cfg_chainpool_instantiates(self):
        """ChainPoolModel config from _min_cfg instantiates."""
        from tinylab.model.chain_pool_model import ChainPoolModel

        cfg = _min_cfg("ChainPoolModel")
        kwargs = {"pool_stride": 4}
        model = ChainPoolModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        # pool_stride=4 with T=8 → 4 pooled tokens (not 2)
        assert hidden.shape == (1, 4, 32)

    def test_min_cfg_specrouter_instantiates(self):
        """SpecRouterModel config from _min_cfg instantiates."""
        from tinylab.model.spec_router_model import SpecRouterModel

        cfg = _min_cfg("SpecRouterModel")
        kwargs = {"n_layers": 1, "n_experts": 2, "router_temperature": 0.1}
        model = SpecRouterModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, 32)

    def test_min_cfg_codi_instantiates(self):
        """CodiModel config from _min_cfg instantiates."""
        from tinylab.model.codi_model import CodiModel

        cfg = _min_cfg("CodiModel")
        kwargs = {"n_layers": 1, "latent_tokens": 1}
        model = CodiModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 32)

    def test_min_cfg_fprm_instantiates(self):
        """FPRMModel config from _min_cfg instantiates."""
        from tinylab.model.fprm_model import FPRMModel

        cfg = _min_cfg("FPRMModel")
        model = FPRMModel(cfg)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, 32)

    def test_min_cfg_sandwich_instantiates(self):
        """SandwichModel config from _min_cfg instantiates."""
        from tinylab.model.sandwich_model import SandwichModel

        cfg = _min_cfg("SandwichModel")
        model = SandwichModel(cfg)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, 32)

    def test_min_cfg_lotus_instantiates(self):
        """LotusModel config from _min_cfg instantiates."""
        from tinylab.model.lotus_model import LotusModel

        cfg = _min_cfg("LotusModel")
        kwargs = {"n_layers": 1, "n_chains": 2}
        model = LotusModel(cfg, **kwargs)
        assert model is not None
        x = torch.randint(0, 64, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 32)

    def test_min_cfg_dict_keys(self):
        """_min_cfg_with_kwargs returns all expected dict keys."""
        cfg_dict, _ = _min_cfg_with_kwargs("model")
        expected_keys = {
            "d_model",
            "n_layers",
            "layer_types",
            "q_heads",
            "d_head",
            "kv_heads",
            "rms_eps",
            "vocab_size",
            "n_experts",
            "k_experts",
            "moe_layers",
        }
        assert set(cfg_dict.keys()) == expected_keys

    def test_min_cfg_with_kwargs_moe_dict(self):
        """_min_cfg_with_kwargs includes MoE fields for BestBlockModel."""
        cfg_dict, _ = _min_cfg_with_kwargs("BestBlockModel")
        assert cfg_dict["n_experts"] == 8
        assert cfg_dict["k_experts"] == 4
        assert cfg_dict["moe_layers"] == (0, 1)

    def test_min_cfg_with_kwargs_ultra_moe_dict(self):
        """_min_cfg_with_kwargs includes MoE fields for UltraModel."""
        cfg_dict, _ = _min_cfg_with_kwargs("UltraModel")
        assert cfg_dict["n_experts"] == 16
        assert cfg_dict["k_experts"] == 4
        assert cfg_dict["moe_layers"] == (0, 1)
