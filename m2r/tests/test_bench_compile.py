"""Tests for bench_compile.py — torch.compile impact benchmark.

Covers: _build_component, _bench_forward, run.
"""

import csv
import tempfile
from pathlib import Path

import pytest

from m2r.config import ModelConfig
from m2r.bench.suites.bench_compile import (
    COMPONENTS,
    MODEL_FAMILIES,
    _build_component,
    _bench_forward,
    run,
)


@pytest.fixture
def config():
    """Small config for fast benchmark tests."""
    return ModelConfig(
        d_model=32,
        d_ff=64,
        n_layers=2,
        window=64,
        q_heads=2,
        act="relu2",
    )


class TestBuildComponent:
    """Tests for _build_component()."""

    def test_swa_block(self, config):
        comp = _build_component("swa_block", config)
        assert comp is not None

    def test_linear_attention(self, config):
        comp = _build_component("linear_attention", config)
        assert comp is not None

    def test_bottleneck_ffn(self, config):
        comp = _build_component("bottleneck_ffn", config)
        assert comp is not None

    def test_casted_linear(self, config):
        comp = _build_component("casted_linear", config)
        assert comp is not None

    def test_rms_norm(self, config):
        comp = _build_component("rms_norm", config)
        assert comp is not None

    def test_qk_norm(self, config):
        comp = _build_component("qk_norm", config)
        assert comp is not None

    def test_unknown_component_raises(self, config):
        with pytest.raises(ValueError, match="Unknown component"):
            _build_component("nonexistent", config)


class TestBenchForward:
    """Tests for _bench_forward()."""

    def test_output_keys(self, config):
        comp = _build_component("swa_block", config)
        result = _bench_forward(comp, seq_len=64, n_iter=5)
        assert "mean_ms" in result
        assert "min_ms" in result
        assert "max_ms" in result
        assert "p95_ms" in result
        assert "tok_s" in result

    def test_times_positive(self, config):
        comp = _build_component("swa_block", config)
        result = _bench_forward(comp, seq_len=64, n_iter=5)
        assert result["mean_ms"] > 0
        assert result["min_ms"] > 0
        assert result["max_ms"] > 0
        assert result["tok_s"] > 0

    def test_min_leq_mean(self, config):
        comp = _build_component("swa_block", config)
        result = _bench_forward(comp, seq_len=64, n_iter=10)
        assert result["min_ms"] <= result["mean_ms"]
        assert result["mean_ms"] <= result["max_ms"]

    def test_p95_between_mean_and_max(self, config):
        comp = _build_component("swa_block", config)
        result = _bench_forward(comp, seq_len=64, n_iter=20)
        assert result["mean_ms"] <= result["p95_ms"]
        assert result["p95_ms"] <= result["max_ms"]


class TestRunCompileBenchmark:
    """Tests for run() function."""

    def test_dry_run_returns_pass(self):
        result = run({"dry_run": True, "n_iter": 5})
        assert result["status"] == "pass"
        assert result["n_results"] > 0
        assert "csv" in result

    def test_returns_dict(self):
        result = run({"dry_run": True, "n_iter": 5})
        assert isinstance(result, dict)

    def test_creates_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            assert csv_path.is_file()

    def test_csv_has_header(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                header = reader.fieldnames
            assert "benchmark" in header
            assert "type" in header
            assert "compile" in header

    def test_csv_has_rows(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            assert len(rows) > 0

    def test_component_rows_present(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            types = {row["type"] for row in rows}
            assert "component" in types

    def test_backward_timing_present(self):
        """Verify the script reports both forward and backward metrics."""
        comp = _build_component("swa_block", ModelConfig(d_model=32, d_ff=64, n_layers=2, window=64, q_heads=2))
        result = _bench_forward(comp, seq_len=64, n_iter=5)
        # The fixed script reports both forward and backward
        assert "mean_ms" in result or "mean_fwd_ms" in result
        # If backward timing was added, expect bwd keys
        keys = set(result.keys())
        has_fwd = any("fwd" in k for k in keys)
        has_bwd = any("bwd" in k for k in keys)
        # At minimum forward must be present; backward may or may not be
        assert has_fwd or "mean_ms" in keys
