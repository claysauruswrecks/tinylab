"""Tests for bench_compile.py — torch.compile impact benchmark.

Covers: _build_component, _bench_forward, run.
"""

import csv
import tempfile
from pathlib import Path

import torch
import pytest

from tinylab.config import ModelConfig
from tinylab.bench.suites.bench_compile import (
    COMPONENTS,
    MODEL_FAMILIES,
    _build_component,
    _bench_forward,
    _make_mask,
    run,
)


@pytest.fixture
def config():
    """Config sized to match SWA block params (d_model=64, d_ff=128)."""
    return ModelConfig(
        d_model=64,
        d_ff=128,
        n_layers=2,
        window=64,
        q_heads=4,
        act="relu2",
    )


class TestMakeMask:
    """Tests for _make_mask()."""

    def test_shape(self):
        mask = _make_mask(64, torch.device('cpu'))
        assert mask.shape == (1, 1, 64, 64)

    def test_causal(self):
        mask = _make_mask(4, torch.device('cpu'))
        # Upper triangle should be zeros
        for i in range(4):
            for j in range(i + 1, 4):
                assert mask[0, 0, i, j] == 0.0
        # Lower triangle should be ones
        for i in range(4):
            for j in range(i + 1):
                assert mask[0, 0, i, j] == 1.0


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

    def test_all_components_buildable(self, config):
        for name in COMPONENTS:
            comp = _build_component(name, config)
            assert comp is not None, f"Failed to build component: {name}"


class TestBenchForward:
    """Tests for _bench_forward()."""

    def test_output_keys(self, config):
        comp = _build_component("swa_block", config)
        result = _bench_forward(comp, seq_len=64, n_iter=5)
        assert "mean_fwd_ms" in result
        assert "min_fwd_ms" in result
        assert "max_fwd_ms" in result
        assert "p95_fwd_ms" in result
        assert "tok_s_fwd" in result
        assert "mean_bwd_ms" in result
        assert "tok_s_bwd" in result

    def test_times_positive(self, config):
        comp = _build_component("swa_block", config)
        result = _bench_forward(comp, seq_len=64, n_iter=5)
        assert result["mean_fwd_ms"] > 0
        assert result["mean_bwd_ms"] > 0
        assert result["tok_s_fwd"] > 0
        assert result["tok_s_bwd"] > 0

    def test_min_leq_mean(self, config):
        comp = _build_component("swa_block", config)
        result = _bench_forward(comp, seq_len=64, n_iter=10)
        assert result["min_fwd_ms"] <= result["mean_fwd_ms"]
        assert result["mean_fwd_ms"] <= result["max_fwd_ms"]

    def test_p95_between_mean_and_max(self, config):
        comp = _build_component("swa_block", config)
        result = _bench_forward(comp, seq_len=64, n_iter=20)
        assert result["mean_fwd_ms"] <= result["p95_fwd_ms"]
        assert result["p95_fwd_ms"] <= result["max_fwd_ms"]


class TestRunCompileBenchmark:
    """Tests for run() function."""

    def test_dry_run_returns_pass(self):
        result = run({"dry_run": True, "n_iter": 5})
        assert result["status"] == "pass"
        assert "n_results" in result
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
        comp = _build_component("swa_block", ModelConfig(d_model=64, d_ff=128, n_layers=2, window=64, q_heads=4))
        result = _bench_forward(comp, seq_len=64, n_iter=5)
        assert "mean_fwd_ms" in result
        assert "mean_bwd_ms" in result
        assert "tok_s_fwd" in result
        assert "tok_s_bwd" in result
