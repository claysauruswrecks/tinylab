"""Tests for CompositionModel component benchmarks in bench_layers.py.

Covers the new benchmarks:
- benchmark_lookup_ffn
- benchmark_spark_mlp
- benchmark_hapax_loss
- benchmark_composition_model
"""

import pytest
import torch

from tinylab.config import ModelConfig
from tinylab.bench.suites.bench_layers import (
    benchmark_lookup_ffn,
    benchmark_spark_mlp,
    benchmark_hapax_loss,
    benchmark_composition_model,
)


@pytest.fixture
def config():
    return ModelConfig()


class TestBenchmarkLookupFFN:
    """Tests for benchmark_lookup_ffn."""

    def test_returns_benchmark_result(self, config):
        result = benchmark_lookup_ffn(config, seq_len=64, iters=5)
        assert hasattr(result, "component")
        assert result.component == "lookup_ffn"
        assert result.seq_len == 64
        assert result.mean_ms > 0
        assert result.min_ms > 0
        assert result.max_ms > 0
        assert result.p95_ms > 0

    def test_times_are_reasonable(self, config):
        """Forward pass should take < 1 second."""
        result = benchmark_lookup_ffn(config, seq_len=256, iters=5)
        assert result.mean_ms < 1000, f"LookupFFN forward too slow: {result.mean_ms}ms"

    def test_different_seq_lens(self, config):
        """Benchmark should work at different sequence lengths."""
        for seq_len in [64, 128, 256]:
            result = benchmark_lookup_ffn(config, seq_len=seq_len, iters=3)
            assert result.seq_len == seq_len
            assert result.mean_ms > 0

    def test_output_shape(self, config):
        """LookupFFN should produce correct output shape."""
        from tinylab.model.lookup_ffn import LookupFFN
        model = LookupFFN(config.d_model, hidden_dim=1024)
        x = torch.randn(1, 64, config.d_model)
        with torch.no_grad():
            out = model(x)
        assert out.shape == (1, 64, config.d_model)


class TestBenchmarkSparkMLP:
    """Tests for benchmark_spark_mlp."""

    def test_returns_benchmark_result(self, config):
        result = benchmark_spark_mlp(config, seq_len=64, iters=5)
        assert result.component == "spark_mlp"
        assert result.seq_len == 64
        assert result.mean_ms > 0

    def test_times_are_reasonable(self, config):
        """Forward pass should take < 1 second."""
        result = benchmark_spark_mlp(config, seq_len=256, iters=5)
        assert result.mean_ms < 1000, f"SparkMLP forward too slow: {result.mean_ms}ms"

    def test_different_seq_lens(self, config):
        for seq_len in [64, 128, 256]:
            result = benchmark_spark_mlp(config, seq_len=seq_len, iters=3)
            assert result.seq_len == seq_len
            assert result.mean_ms > 0

    def test_output_shape(self, config):
        from tinylab.model.spark_mlp import SparkGLUMLP
        model = SparkGLUMLP(config.d_model, config.d_ff, spark_density=0.04)
        x = torch.randn(1, 64, config.d_model)
        with torch.no_grad():
            out = model(x)
        assert out.shape == (1, 64, config.d_model)


class TestBenchmarkHapaxLoss:
    """Tests for benchmark_hapax_loss."""

    def test_returns_benchmark_result(self, config):
        result = benchmark_hapax_loss(config, seq_len=64, iters=5)
        assert result.component == "hapax_loss"
        assert result.seq_len == 64
        assert result.mean_ms > 0

    def test_times_are_reasonable(self, config):
        """Hapax loss computation should take < 1 second."""
        result = benchmark_hapax_loss(config, seq_len=256, iters=5)
        assert result.mean_ms < 1000, f"Hapax loss too slow: {result.mean_ms}ms"

    def test_different_seq_lens(self, config):
        for seq_len in [64, 128, 256]:
            result = benchmark_hapax_loss(config, seq_len=seq_len, iters=3)
            assert result.seq_len == seq_len
            assert result.mean_ms > 0

    def test_gradient_flow(self, config):
        """Hapax loss should support gradient computation."""
        from tinylab.model.hapax import hapax_loss
        vocab = config.vocab_size
        logits = torch.randn(1, 64, vocab, requires_grad=True)
        targets = torch.randint(0, vocab, (1, 64))
        loss = hapax_loss(logits, targets, hapax_window=128)
        loss.backward()
        assert logits.grad is not None
        assert logits.grad.shape == logits.shape


class TestBenchmarkCompositionModel:
    """Tests for benchmark_composition_model."""

    def test_returns_full_model_result(self, config):
        result = benchmark_composition_model(config, seq_len=64, iters=5, n_rounds=3, n_experts=3)
        assert result.component == "composition_model"
        assert result.seq_len == 64
        assert result.mean_ms > 0
        assert result.tok_s_fwd is not None
        assert result.tok_s_fwd > 0

    def test_forward_backward(self, config):
        """Should compute both forward and backward times."""
        result = benchmark_composition_model(config, seq_len=64, iters=5, n_rounds=3, n_experts=3)
        assert result.backward_mean_ms is not None
        assert result.backward_mean_ms > 0
        assert result.tok_s_bwd is not None
        assert result.tok_s_bwd > 0

    def test_different_seq_lens(self, config):
        for seq_len in [32, 64, 128]:
            result = benchmark_composition_model(config, seq_len=seq_len, iters=3, n_rounds=3, n_experts=3)
            assert result.seq_len == seq_len
            assert result.mean_ms > 0

    def test_with_hapax(self, config):
        """CompositionModel with hapax=True should benchmark."""
        result = benchmark_composition_model(
            config, seq_len=64, iters=3, n_rounds=3, n_experts=3, hapax=True
        )
        assert result.component == "composition_model"
        assert result.mean_ms > 0

    def test_with_spark_density(self, config):
        """CompositionModel with spark_density < 1.0 should benchmark."""
        result = benchmark_composition_model(
            config, seq_len=64, iters=3, n_rounds=3, n_experts=3, spark_density=0.04
        )
        assert result.component == "composition_model"
        assert result.mean_ms > 0

    def test_with_lookup_ffn(self, config):
        """CompositionModel with lookup_ffn=True should benchmark."""
        result = benchmark_composition_model(
            config, seq_len=64, iters=3, n_rounds=3, n_experts=3, lookup_ffn=True
        )
        assert result.component == "composition_model"
        assert result.mean_ms > 0

    def test_output_shape(self, config):
        """CompositionModel body should produce correct output shape."""
        from tinylab.model.composition_model import CompositionModel
        model = CompositionModel(config, n_rounds=3, n_experts=3)
        idx = torch.randint(0, config.vocab_size, (1, 64))
        mask = torch.zeros(1, 64, dtype=torch.float32)
        with torch.no_grad():
            out = model.body(idx, mask)
        assert out.shape == (1, 64, config.d_model)

    def test_times_are_reasonable(self, config):
        """Small model forward should take < 5 seconds."""
        result = benchmark_composition_model(config, seq_len=128, iters=3, n_rounds=3, n_experts=3)
        assert result.mean_ms < 5000, f"CompositionModel forward too slow: {result.mean_ms}ms"

    def test_with_stochastic_act(self, config):
        """CompositionModel with stochastic_act=True should benchmark."""
        result = benchmark_composition_model(
            config, seq_len=64, iters=3, n_rounds=3, n_experts=3,
            stochastic_act=True, stochastic_sparsity=0.9,
        )
        assert result.component == "composition_model"
        assert result.mean_ms > 0

    def test_with_venom_sparsity(self, config):
        """CompositionModel with venom_sparsity > 0 should benchmark."""
        result = benchmark_composition_model(
            config, seq_len=64, iters=3, n_rounds=3, n_experts=3,
            venom_sparsity=0.5,
        )
        assert result.component == "composition_model"
        assert result.mean_ms > 0

    def test_with_wasi(self, config):
        """CompositionModel with wasi_rank > 0 should benchmark."""
        result = benchmark_composition_model(
            config, seq_len=64, iters=3, n_rounds=3, n_experts=3,
            wasi_rank=32,
        )
        assert result.component == "composition_model"
        assert result.mean_ms > 0

    def test_with_shared_experts(self, config):
        """CompositionModel with n_shared > 0 should benchmark."""
        result = benchmark_composition_model(
            config, seq_len=64, iters=3, n_rounds=3, n_experts=3,
            n_shared=1,
        )
        assert result.component == "composition_model"
        assert result.mean_ms > 0

    def test_combined_cpu_native(self, config):
        """CompositionModel with all CPU-native flags should benchmark."""
        result = benchmark_composition_model(
            config, seq_len=64, iters=3, n_rounds=3, n_experts=3,
            hapax=True,
            lookup_ffn=True,
            gating_type="sigmoid",
            stochastic_act=True,
            stochastic_sparsity=0.9,
            venom_sparsity=0.5,
            wasi_rank=32,
            n_shared=1,
        )
        assert result.component == "composition_model"
        assert result.mean_ms > 0
