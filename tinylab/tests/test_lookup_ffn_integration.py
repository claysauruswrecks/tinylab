"""LookupFFN integration tests for CompositionModel.

Tests that LookupFFN can be enabled, used in Block, and produces
correct forward/backward with gradient flow.
"""

import pytest
import torch

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


@pytest.fixture
def config():
    return ModelConfig(
        d_model=64,
        n_layers=3,
        q_heads=4,
        d_head=16,
        kv_heads=4,
        window=128,
        d_ff=128,
        vocab_size=1000,
        rms_eps=1e-5,
    )


class TestLookupFFNIntegration:
    """LookupFFN integration with CompositionModel."""

    def test_lookup_ffn_block_creation(self, config):
        """Block creates LookupFFN when lookup_ffn=True."""
        from tinylab.model.core import Block
        block = Block(config, "swa", lookup_ffn=True, lookup_hash_bits=6, lookup_n_hashes=2)
        assert block.mlp is not None
        assert type(block.mlp).__name__ == "LookupFFN"

    def test_lookup_ffn_disabled_falls_back_to_glu(self, config):
        """Block uses FusedGLUMLP when lookup_ffn=False and spark_density=1.0."""
        from tinylab.model.core import Block
        from tinylab.model.fused_glu_mlp import FusedGLUMLP
        block = Block(config, "swa", lookup_ffn=False)
        assert block.mlp is None
        assert block.g is not None
        assert isinstance(block.g, FusedGLUMLP)
        # FusedGLUMLP encapsulates gate/up/down in w_gu and w3
        assert block.g.w_gu is not None
        assert block.g.w3 is not None
        # u and d are None aliases for compat with old API
        assert block.u is None
        assert block.d is None

    def test_lookup_ffn_composition_model_forward(self, config):
        """CompositionModel works with lookup_ffn=True."""
        model = CompositionModel(
            config,
            n_rounds=2,
            n_experts=2,
            lookup_ffn=True,
            lookup_hash_bits=6,
            lookup_n_hashes=2,
        )
        idx = torch.randint(0, config.vocab_size, (2, 64))
        mask = torch.tril(torch.ones(1, 64, 64)).expand(2, 64, 64)
        out = model.body(idx, mask)
        assert out.shape == (2, 64, config.d_model)
        assert not torch.isnan(out).any()

    def test_lookup_ffn_composition_model_backward(self, config):
        """LookupFFN in CompositionModel supports backward."""
        model = CompositionModel(
            config,
            n_rounds=2,
            n_experts=2,
            lookup_ffn=True,
            lookup_hash_bits=6,
            lookup_n_hashes=2,
        )
        idx = torch.randint(0, config.vocab_size, (2, 64))
        mask = torch.tril(torch.ones(1, 64, 64)).expand(2, 64, 64)
        out = model.body(idx, mask)
        loss = out.sum()
        loss.backward()
        # Check that trainable params have gradients
        for name, p in model.named_parameters():
            if "lookup" in name.lower() or "lookup" in name:
                if p.requires_grad:
                    assert p.grad is not None, f"{name} has no grad"
                    assert not torch.isnan(p.grad).any()

    def test_lookup_ffn_full_loss(self, config):
        """CompositionModel full_loss works with lookup_ffn=True."""
        model = CompositionModel(
            config,
            n_rounds=2,
            n_experts=2,
            lookup_ffn=True,
            lookup_hash_bits=6,
            lookup_n_hashes=2,
        )
        idx = torch.randint(0, config.vocab_size, (2, 64))
        tgt = torch.randint(0, config.vocab_size, (2, 64))
        mask = torch.tril(torch.ones(1, 64, 64)).expand(2, 64, 64)
        loss = model.full_loss(idx, tgt, mask)
        assert loss.dim() == 0
        assert not torch.isnan(loss)
        loss.backward()

    def test_lookup_ffn_param_count(self, config):
        """LookupFFN has finite parameter count in CompositionModel."""
        model_lk = CompositionModel(
            config, n_rounds=2, n_experts=2, lookup_ffn=True,
            lookup_hash_bits=6, lookup_n_hashes=2,
        )
        params = model_lk.stored_params()
        assert params > 0
        assert not torch.isnan(next(iter(model_lk.parameters()))).any()

    def test_lookup_ffn_no_spark_override(self, config):
        """LookupFFN takes priority over SparkTransformer."""
        from tinylab.model.core import Block
        block = Block(
            config, "swa",
            lookup_ffn=True, lookup_hash_bits=6, lookup_n_hashes=2,
            spark_density=0.1,  # Spark enabled but lookup should win
        )
        assert type(block.mlp).__name__ == "LookupFFN"
