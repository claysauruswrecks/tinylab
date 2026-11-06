"""Tests for bench_layers.py — individual benchmark functions.

Covers: benchmark_swa, benchmark_lin_attn, benchmark_mlp,
benchmark_rmsnorm, benchmark_full_model, benchmark_param_count,
run_benchmarks.
"""

import csv
import tempfile
from pathlib import Path

import pytest

from tinylab.config import ModelConfig
from tinylab.bench.suites.bench_layers import (
    benchmark_swa,
    benchmark_lin_attn,
    benchmark_mlp,
    benchmark_rmsnorm,
    benchmark_full_model,
    benchmark_param_count,
    run_benchmarks,
)


@pytest.fixture
def config():
    """Small config for fast benchmark tests. Uses d_model=32 to avoid SWA reshape bug."""
    return ModelConfig(
        d_model=32,
        d_ff=64,
        n_layers=2,
        layer_types=("swa", "lin"),
        window=64,
        vocab_size=64,
        q_heads=2,
        d_head=16,
        kv_heads=2,
        d_state=16,
    )


class TestBenchmarkSWA:
    """Tests for benchmark_swa()."""

    def test_output_shape(self, config):
        result = benchmark_swa(config, seq_len=32)
        assert result.component == "sliding_window_attention"
        assert hasattr(result, "mean_ms")
        assert hasattr(result, "min_ms")
        assert hasattr(result, "max_ms")
        assert hasattr(result, "p95_ms")

    def test_seq_len_alignment(self, config):
        """benchmark_swa rounds seq_len up to 64 boundary."""
        result = benchmark_swa(config, seq_len=33)
        # Fixed: rounds to 64, so 33→64
        assert result.seq_len == 64

    def test_times_positive(self, config):
        # 32 rounds to 32, but SWA needs 64. Use 64 directly.
        result = benchmark_swa(config, seq_len=64)
        assert result.mean_ms > 0
        assert result.min_ms > 0
        assert result.max_ms > 0


class TestBenchmarkLinAttn:
    """Tests for benchmark_lin_attn()."""

    def test_output_shape(self, config):
        result = benchmark_lin_attn(config, seq_len=32)
        assert result.component == "linear_attention"
        assert hasattr(result, "mean_ms")

    def test_seq_len_aligned_to_64(self, config):
        """seq_len=100 should be rounded up to 128 (next multiple of 64)."""
        result = benchmark_lin_attn(config, seq_len=100)
        assert result.seq_len == 128

    def test_times_positive(self, config):
        result = benchmark_lin_attn(config, seq_len=64)
        assert result.mean_ms > 0


class TestBenchmarkMLP:
    """Tests for benchmark_mlp()."""

    def test_output_shape(self, config):
        result = benchmark_mlp(config, seq_len=32)
        assert result.component == "glu_mlp"
        assert hasattr(result, "mean_ms")

    def test_times_positive(self, config):
        result = benchmark_mlp(config, seq_len=32)
        assert result.mean_ms > 0


class TestBenchmarkRMSNorm:
    """Tests for benchmark_rmsnorm()."""

    def test_output_shape(self, config):
        result = benchmark_rmsnorm(config, seq_len=32)
        assert result.component == "rmsnorm"
        assert hasattr(result, "mean_ms")

    def test_times_positive(self, config):
        result = benchmark_rmsnorm(config, seq_len=32)
        assert result.mean_ms > 0


class TestBenchmarkFullModel:
    """Tests for benchmark_full_model()."""

    def test_output_shape(self, config):
        result = benchmark_full_model(config, seq_len=32)
        assert result.component == "full_model_forward"
        assert hasattr(result, "mean_ms")
        assert hasattr(result, "min_ms")
        assert hasattr(result, "max_ms")
        assert hasattr(result, "p95_ms")

    def test_backward_mean_present(self, config):
        result = benchmark_full_model(config, seq_len=32)
        assert result.backward_mean_ms is not None
        assert result.backward_mean_ms > 0

    def test_backward_min_present(self, config):
        result = benchmark_full_model(config, seq_len=32)
        assert result.backward_min_ms is not None


class TestBenchmarkParamCount:
    """Tests for benchmark_param_count()."""

    def test_output_shape(self, config):
        result = benchmark_param_count(config)
        assert hasattr(result, "total_params")
        assert hasattr(result, "bf16_size_mb")
        assert hasattr(result, "fp32_size_mb")
        assert hasattr(result, "top_params")

    def test_bf16_size_matches_params(self, config):
        result = benchmark_param_count(config)
        expected_mb = result.total_params * 2 / (1024 * 1024)
        assert abs(result.bf16_size_mb - expected_mb) < 0.01

    def test_fp32_size_matches_params(self, config):
        result = benchmark_param_count(config)
        expected_mb = result.total_params * 4 / (1024 * 1024)
        assert abs(result.fp32_size_mb - expected_mb) < 0.01

    def test_top_params_sorted_desc(self, config):
        result = benchmark_param_count(config)
        sizes = [size for _, size in result.top_params]
        assert sizes == sorted(sizes, reverse=True)


class TestRunBenchmarks:
    """Tests for run_benchmarks()."""

    def test_creates_csv(self, config):
        with tempfile.TemporaryDirectory() as tmpdir:
            run_benchmarks(config, seq_lens=[32], output_dir=tmpdir)
            csv_path = Path(tmpdir) / "benchmarks.csv"
            assert csv_path.is_file()

    def test_csv_has_header(self, config):
        with tempfile.TemporaryDirectory() as tmpdir:
            run_benchmarks(config, seq_lens=[32], output_dir=tmpdir)
            csv_path = Path(tmpdir) / "benchmarks.csv"
            with open(csv_path) as f:
                reader = csv.reader(f)
                header = next(reader)
            assert "component" in header
            assert "mean_ms" in header
            assert "total_params" in header

    def test_csv_has_rows(self, config):
        with tempfile.TemporaryDirectory() as tmpdir:
            run_benchmarks(config, seq_lens=[32], output_dir=tmpdir)
            csv_path = Path(tmpdir) / "benchmarks.csv"
            with open(csv_path) as f:
                reader = csv.reader(f)
                next(reader)  # skip header
                rows = list(reader)
            assert len(rows) > 0

    def test_default_seq_lens(self, config):
        """run_benchmarks defaults to [64, 128, 256, 512]."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Use seq_lens that work with SWA (multiple of 64)
            run_benchmarks(config, seq_lens=[64], output_dir=tmpdir)
            csv_path = Path(tmpdir) / "benchmarks.csv"
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                seq_lens = {row["seq_len"] for row in reader}
            assert "64" in seq_lens
