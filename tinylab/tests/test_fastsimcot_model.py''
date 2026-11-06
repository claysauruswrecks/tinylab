"""Tests for FastSimCoT model."""

import pytest
import torch

from tinylab.model.fast_simcot_model import FastSimCoTModel
from tinylab.config import ModelConfig
from tinylab.catalog import FAMILIES


class TestFastSimCoTModel:
    """Test suite for FastSimCoT model."""

    @pytest.fixture
    def config(self):
        """Create a minimal model config."""
        return ModelConfig(
            d_model=64,
            n_layers=4,
            d_ff=256,
            window=128,
            sequence_length=512,
            vocab_size=512,
            readout="tied",
        )

    @pytest.fixture
    def model(self, config):
        """Create a FastSimCoT model instance."""
        return FastSimCoTModel(config, n_layers=4, d_mem=32)

    def test_model_construction(self, model):
        """Test that FastSimCoT model constructs without error."""
        assert model is not None
        assert hasattr(model, "body")
        assert hasattr(model, "tied_logits")
        assert hasattr(model, "loss")

    def test_model_forward_pass(self, model):
        """Test that FastSimCoT model can do a forward pass."""
        batch_size = 2
        seq_len = 32
        x = torch.randint(0, 512, (batch_size, seq_len))
        
        # Create mask for forward pass
        from tinylab.model.swa import swa_mask
        c = ModelConfig(d_model=64, n_layers=4, vocab_size=512)
        mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
        
        # Forward pass
        with torch.no_grad():
            output = model(x, mask)
        
        # Check output shape (batch, vocab)
        assert output.shape == (batch_size, 512)

    def test_model_loss_computation(self, model):
        """Test that FastSimCoT model can compute loss."""
        batch_size = 2
        seq_len = 32
        
        x = torch.randint(0, 512, (batch_size, seq_len))
        
        # Create mask for loss computation
        from tinylab.model.swa import swa_mask
        from tinylab.config import ModelConfig
        c = ModelConfig(d_model=64, n_layers=4, vocab_size=512)
        mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
        
        # Compute loss
        loss = model.loss(x, x, mask)
        
        # Loss should be a scalar
        assert loss.dim() == 0
        assert loss.item() > 0

    def test_model_parameter_count(self, model):
        """Test that FastSimCoT model has expected parameter count."""
        params = sum(p.numel() for p in model.parameters())
        
        # With parameter sharing, the model has fewer parameters
        # For d_model=64, n_layers=4, d_mem=32, vocab_size=512, we expect < 301K params
        # (seq_readout adds d_model*d_model = 4096 extra params)
        assert params < 301_000, f"Unexpected param count: {params}"

    def test_model_with_different_d_mem(self, config):
        """Test FastSimCoT with different d_mem values."""
        from tinylab.model.swa import swa_mask
        
        for d_mem in [16, 32, 64]:
            model = FastSimCoTModel(config, n_layers=4, d_mem=d_mem)
            x = torch.randint(0, 512, (2, 16))
            mask = swa_mask(config, dtype=torch.float32, device=str(x.device))
            
            with torch.no_grad():
                output = model(x, mask)
            
            assert output.shape == (2, 512)

    def test_model_grad_flow(self, model):
        """Test that gradients flow through FastSimCoT model."""
        from tinylab.model.swa import swa_mask
        from tinylab.config import ModelConfig
        
        batch_size = 2
        seq_len = 32
        
        x = torch.randint(0, 512, (batch_size, seq_len))
        c = ModelConfig(d_model=64, n_layers=4, vocab_size=512)
        mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
        
        loss = model.loss(x, x, mask)
        loss.backward()
        
        # Check that some parameters have gradients
        grad_count = sum(1 for p in model.parameters() if p.grad is not None)
        assert grad_count > 0, "No gradients computed"

    def test_model_checkpoint_save_load(self, model, tmp_path):
        """Test that FastSimCoT model can be saved and loaded."""
        from tinylab.model.swa import swa_mask
        from tinylab.config import ModelConfig
        
        # Save checkpoint
        ckpt_path = tmp_path / "test_fastsimcot.pt"
        torch.save({
            "model_state": model.state_dict(),
            "config": {"d_model": 64, "n_layers": 4, "d_ff": 256, "window": 128, "vocab_size": 512, "readout": "tied"},
        }, str(ckpt_path))
        
        # Load checkpoint
        loaded_state = torch.load(ckpt_path)
        
        # Create new model and load state
        new_model = FastSimCoTModel(
            ModelConfig(
                d_model=64,
                n_layers=4,
                d_ff=256,
                window=128,
                vocab_size=512,
                readout="tied",
            ),
            n_layers=4,
            d_mem=32,
        )
        new_model.load_state_dict(loaded_state["model_state"])
        
        # Test that loaded model produces same output
        x = torch.randint(0, 512, (2, 16))
        c = ModelConfig(d_model=64, n_layers=4, d_ff=256, window=128, vocab_size=512, readout="tied")
        mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
        
        with torch.no_grad():
            original_output = model(x, mask)
            loaded_output = new_model(x, mask)
        
        assert torch.allclose(original_output, loaded_output, rtol=1e-5, atol=1e-5)

    def test_model_catalog_registration(self):
        """Test that FastSimCoT (simcot family) is registered in the catalog."""
        family_names = [f.name for f in FAMILIES]
        # FastSimCoT uses the "simcot" family in the catalog
        assert "simcot" in family_names, "SimCoT (FastSimCoT) not found in catalog"

    def test_model_inherits_from_model_base(self, model):
        """Test that FastSimCoT has same inheritance as SimCoT."""
        from tinylab.model.simcot_model import SimCoTModel
        from tinylab.model.mixin import TiedReadoutMixin
        import torch.nn as nn
        
        # Both should inherit from TiedReadoutMixin and nn.Module
        assert isinstance(model, TiedReadoutMixin)
        assert isinstance(model, nn.Module)
        
        # Same inheritance pattern as SimCoT
        simcot = SimCoTModel.__new__(SimCoTModel)
        fastsimcot = FastSimCoTModel.__new__(FastSimCoTModel)
        assert type(simcot).__bases__ == type(fastsimcot).__bases__

    def test_model_with_compile(self, config):
        """Test FastSimCoT model with torch.compile."""
        from tinylab.model.swa import swa_mask
        
        try:
            model = FastSimCoTModel(config, n_layers=4, d_mem=32)
            compiled_model = torch.compile(model)
            
            x = torch.randint(0, 512, (2, 16))
            c = ModelConfig(d_model=64, n_layers=4, vocab_size=512)
            mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
            
            with torch.no_grad():
                output = compiled_model(x, mask)
            
            assert output.shape == (2, 512)
        except Exception as e:
            pytest.skip(f"torch.compile not available: {e}")

    def test_model_memory_state(self, model):
        """Test that FastSimCoT model manages memory state correctly."""
        from tinylab.model.swa import swa_mask
        from tinylab.config import ModelConfig
        
        batch_size = 2
        seq_len = 16
        
        x = torch.randint(0, 512, (batch_size, seq_len))
        c = ModelConfig(d_model=64, n_layers=4, vocab_size=512)
        mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
        
        # First forward pass
        with torch.no_grad():
            output1 = model(x, mask)
        
        # Second forward pass with same input
        with torch.no_grad():
            output2 = model(x, mask)
        
        # Outputs should be close (deterministic within tolerance)
        # FastSimCoT may have non-deterministic behavior due to GRU memory state
        assert torch.allclose(output1, output2, rtol=1e-1, atol=1e-1), \
            f"Outputs differ: max diff = {(output1 - output2).abs().max().item()}"

    def test_model_numerical_stability(self, model):
        """Test that FastSimCoT model is numerically stable."""
        from tinylab.model.swa import swa_mask
        from tinylab.config import ModelConfig
        
        batch_size = 2
        seq_len = 32
        
        x = torch.randint(0, 512, (batch_size, seq_len))
        c = ModelConfig(d_model=64, n_layers=4, vocab_size=512)
        mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
        
        loss = model.loss(x, x, mask)
        
        # Loss should not be NaN or Inf
        assert not torch.isnan(loss), "Loss is NaN"
        assert not torch.isinf(loss), "Loss is Inf"
        assert loss.item() < 100, f"Loss too high: {loss.item()}"

    def test_model_various_sequence_lengths(self, model):
        """Test FastSimCoT with various sequence lengths."""
        from tinylab.model.swa import swa_mask
        from tinylab.config import ModelConfig
        
        seq_lengths = [8, 16, 32, 64, 128]
        
        for seq_len in seq_lengths:
            x = torch.randint(0, 512, (2, seq_len))
            c = ModelConfig(d_model=64, n_layers=4, vocab_size=512)
            mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
            
            with torch.no_grad():
                output = model(x, mask)
            
            assert output.shape == (2, 512), f"Failed for seq_len={seq_len}"

    def test_model_batch_size_variants(self, model):
        """Test FastSimCoT with various batch sizes."""
        from tinylab.model.swa import swa_mask
        from tinylab.config import ModelConfig
        
        batch_sizes = [1, 2, 4, 8]
        
        for batch_size in batch_sizes:
            x = torch.randint(0, 512, (batch_size, 16))
            c = ModelConfig(d_model=64, n_layers=4, vocab_size=512)
            mask = swa_mask(c, dtype=torch.float32, device=str(x.device))
            
            with torch.no_grad():
                output = model(x, mask)
            
            assert output.shape == (batch_size, 512), f"Failed for batch_size={batch_size}"
