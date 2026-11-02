"""Tests for bench_seq_scaling.py — sequence length scaling benchmark.

Covers: _build_* functions, _bench_seq, run.
"""

import csv
import tempfile
from pathlib import Path

import pytest

from m2r.config import ModelConfig
from m2r.bench.suites.bench_seq_scaling import (
    SEQ_LENS,
    _BUILDER_MAP,
    _bench_seq,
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
        act="relu2",
    )


class TestBuilderMap:
    """Tests for _BUILDER_MAP."""

    def test_all_model_families_have_builders(self):
        for model_name in ["v0", "v1", "composition", "simcot", "coconut", "rlt"]:
            assert model_name in _BUILDER_MAP, f"Missing builder for {model_name}"

    def test_builders_are_callable(self):
        cfg = ModelConfig(d_model=32, d_ff=64, n_layers=2, window=64, act="relu2")
        for name, builder in _BUILDER_MAP.items():
            assert callable(builder), f"{name} builder is not callable"

    def test_v0_builder_returns_module(self, config):
        model = _BUILDER_MAP["v0"](config)
        assert model is not None

    def test_v1_builder_returns_module(self, config):
        model = _BUILDER_MAP["v1"](config)
        assert model is not None

    def test_composition_builder_returns_module(self, config):
        model = _BUILDER_MAP["composition"](config)
        assert model is not None

    def test_swcot_builder_returns_module(self, config):
        model = _BUILDER_MAP["simcot"](config)
        assert model is not None

    def test_coconut_builder_returns_module(self, config):
        model = _BUILDER_MAP["coconut"](config)
        assert model is not None

    def test_rlt_builder_returns_module(self, config):
        model = _BUILDER_MAP["rlt"](config)
        assert model is not None


class TestBenchSeq:
    """Tests for _bench_seq()."""

    def test_output_keys(self, config):
        model = _BUILDER_MAP["v0"](config)
        result = _bench_seq(model, seq_len=64, n_iter=5)
        assert "mean_fwd_ms" in result
        assert "min_fwd_ms" in result
        assert "max_fwd_ms" in result
        assert "p95_fwd_ms" in result
        assert "tok_s_fwd" in result

    def test_times_positive(self, config):
        model = _BUILDER_MAP["v0"](config)
        result = _bench_seq(model, seq_len=64, n_iter=5)
        assert result["mean_fwd_ms"] > 0
        assert result["tok_s_fwd"] > 0

    def test_min_leq_mean(self, config):
        model = _BUILDER_MAP["v0"](config)
        result = _bench_seq(model, seq_len=64, n_iter=10)
        assert result["min_fwd_ms"] <= result["mean_fwd_ms"]
        assert result["mean_fwd_ms"] <= result["max_fwd_ms"]

    def test_backward_timing_present(self, config):
        """Verify backward timing is measured (not just forward)."""
        model = _BUILDER_MAP["v0"](config)
        result = _bench_seq(model, seq_len=64, n_iter=5)
        keys = set(result.keys())
        has_fwd = any("fwd" in k for k in keys)
        has_bwd = any("bwd" in k for k in keys)
        assert has_fwd, "Should have forward timing keys"
        assert has_bwd, "Should have backward timing keys"


class TestRunSeqScaling:
    """Tests for run() function."""

    def test_dry_run_returns_pass(self):
        result = run({"dry_run": True, "n_iter": 5})
        assert result["status"] == "pass"
        assert result["n_results"] > 0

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
            assert "model" in header
            assert "seq_len" in header

    def test_csv_has_rows(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            assert len(rows) > 0

    def test_all_model_families_tested(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                models = {row["model"] for row in reader}
            for model in ["v0", "v1", "composition", "simcot", "coconut", "rlt"]:
                assert model in models, f"Missing model {model} in results"

    def test_seq_lens_incremental(self):
        """Verify seq lengths are monotonically increasing in results."""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run({"dry_run": True, "n_iter": 5})
            csv_path = Path(result["csv"])
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            seq_lens = [int(row["seq_len"]) for row in rows]
            assert seq_lens == sorted(seq_lens), "Seq lengths should be sorted"
