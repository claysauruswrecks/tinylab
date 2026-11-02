"""Tests for bench_window_sweep.py — window size sweep benchmark.

Covers: _build_v0_model, _bench_window, run.
Tests that the model builds correctly and timing functions return proper structure.
"""

import csv
import tempfile
from pathlib import Path

import pytest

from m2r.config import ModelConfig
from m2r.bench.suites.bench_window_sweep import (
    WINDOWS,
    SEQ_LENS as WINDOW_SEQ_LENS,
    DEPTHS,
    _build_v0_model,
    _bench_window,
    run,
)


@pytest.fixture
def config():
    """Config sized to match model params."""
    return ModelConfig(
        d_model=64,
        d_ff=128,
        n_layers=2,
        window=64,
    )


class TestBuildV0Model:
    """Tests for _build_v0_model()."""

    def test_returns_module(self, config):
        model = _build_v0_model(config)
        assert model is not None

    def test_has_config(self, config):
        model = _build_v0_model(config)
        assert hasattr(model, 'c')
        assert model.c.d_model == 64

    def test_window_applied(self, config):
        cfg = ModelConfig(d_model=64, d_ff=128, n_layers=2, window=128)
        model = _build_v0_model(cfg)
        assert model.c.window == 128


class TestBenchWindow:
    """Tests for _bench_window() — tests with v0 model."""

    def test_output_keys(self, config):
        model = _build_v0_model(config)
        result = _bench_window(model, seq_len=64, n_iter=5)
        assert "mean_fwd_ms" in result
        assert "min_fwd_ms" in result
        assert "max_fwd_ms" in result
        assert "p95_fwd_ms" in result
        assert "tok_s_fwd" in result
        assert "mean_bwd_ms" in result
        assert "tok_s_bwd" in result

    def test_times_positive(self, config):
        model = _build_v0_model(config)
        result = _bench_window(model, seq_len=64, n_iter=5)
        assert result["mean_fwd_ms"] > 0
        assert result["tok_s_fwd"] > 0
        assert result["mean_bwd_ms"] > 0
        assert result["tok_s_bwd"] > 0

    def test_min_leq_mean(self, config):
        model = _build_v0_model(config)
        result = _bench_window(model, seq_len=64, n_iter=10)
        assert result["min_fwd_ms"] <= result["mean_fwd_ms"]
        assert result["mean_fwd_ms"] <= result["max_fwd_ms"]

    def test_backward_timing_present(self, config):
        """Verify backward timing is measured."""
        model = _build_v0_model(config)
        result = _bench_window(model, seq_len=64, n_iter=5)
        keys = set(result.keys())
        has_fwd = any("fwd" in k for k in keys)
        has_bwd = any("bwd" in k for k in keys)
        assert has_fwd, "Should have forward timing keys"
        assert has_bwd, "Should have backward timing keys"


class TestRunWindowSweep:
    """Tests for run() function."""

    def test_dry_run_returns_pass(self):
        result = run({"dry_run": True, "n_iter": 5})
        assert result["status"] == "pass"
        assert "n_results" in result
        assert "n_errors" in result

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
            assert "depth" in header
            assert "window" in header
            assert "seq_len" in header

    def test_csv_has_rows(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            assert len(rows) > 0

    def test_all_depths_tested(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                depths = {row["depth"] for row in reader}
            for depth in [str(d) for d in DEPTHS]:
                assert depth in depths, f"Missing depth {depth} in results"

    def test_all_windows_tested(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                windows = {row["window"] for row in reader}
            for w in WINDOWS:
                assert str(w) in windows, f"Missing window {w} in results"

    def test_all_seq_lens_tested(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                seq_lens = {row["seq_len"] for row in reader}
            for sl in WINDOW_SEQ_LENS:
                assert str(sl) in seq_lens, f"Missing seq_len {sl} in results"
