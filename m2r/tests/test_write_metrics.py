"""Tests for _write_metrics() in m2r/train.py.

Covers:
- JSON file creation with correct slug-based filename
- Correct directory creation (parents=True, exist_ok=True)
- All expected metric keys are present
- The function does NOT reference caller-scope variables (run_slug, step, etc.)
"""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# Add parent to path so we can import m2r.train
sys.path.insert(0, str(Path(__file__).parents[1]))


def _make_metrics(tmp_path: Path) -> dict:
    """Create a minimal metrics dict matching what train.py produces."""
    return {
        "run_slug": "test-slug",
        "status": "success",
        "throughput_tok_s": 1234.5,
        "loss": 9.876,
        "params": 1_000_000,
        "trainable_params": 1_000_000,
        "l3_mb": 4.0,
        "efficiency_ratio": 125.3,
        "duration_s": 10.0,
        "tokens_seen": 16384,
        "steps": 1,
        "best_val_loss": None,
        "timestamp": "2026-10-13T00:00:00Z",
        "model": "v0",
        "tokenizer_type": "unicode",
        "d_model": 64,
        "n_layers": 1,
        "layer_types": ["swa"],
        "window": 64,
        "d_ff": 256,
        "d_state": 32,
        "act": "gelu",
        "lr": 3e-4,
        "warmup": 2000,
        "weight_decay": 0.1,
        "grad_clip": 1.0,
        "seq_len": 4096,
        "tokens_per_step": 16384,
        "total_tokens": 100000,
        "dtype": None,
        "use_checkpointing": False,
        "compile": False,
        "data_source": "local",
        "data_file": None,
        "dataset_name": None,
    }


class TestWriteMetrics:
    """Tests for _write_metrics() function."""

    def test_writes_json_file(self, tmp_path: Path):
        """_write_metrics creates a JSON file with the slug-based name."""
        from m2r.train import _write_metrics

        metrics = _make_metrics(tmp_path)
        metrics_dir = tmp_path / "wandb"
        _write_metrics(metrics, metrics_dir)

        expected = metrics_dir / "metrics-test-slug.json"
        assert expected.exists()

        with open(expected) as f:
            data = json.load(f)
        assert data["run_slug"] == "test-slug"
        assert data["throughput_tok_s"] == 1234.5

    def test_creates_parent_dirs(self, tmp_path: Path):
        """_write_metrics creates parent directories if they don't exist."""
        from m2r.train import _write_metrics

        metrics = _make_metrics(tmp_path)
        nested = tmp_path / "deeply" / "nested" / "wandb"
        _write_metrics(metrics, nested)

        assert nested.exists()
        assert (nested / "metrics-test-slug.json").exists()

    def test_overwrites_existing_file(self, tmp_path: Path):
        """_write_metrics overwrites an existing metrics file."""
        from m2r.train import _write_metrics

        metrics = _make_metrics(tmp_path)
        metrics_dir = tmp_path / "wandb"
        _write_metrics(metrics, metrics_dir)

        # Modify the file
        existing = metrics_dir / "metrics-test-slug.json"
        with open(existing) as f:
            original = json.load(f)
        assert original["throughput_tok_s"] == 1234.5

        # Write again with different data
        metrics["throughput_tok_s"] = 9999.9
        _write_metrics(metrics, metrics_dir)

        with open(existing) as f:
            data = json.load(f)
        assert data["throughput_tok_s"] == 9999.9

    def test_prints_path_to_stdout(self, tmp_path: Path, capsys):
        """_write_metrics prints the path to stdout."""
        from m2r.train import _write_metrics

        metrics = _make_metrics(tmp_path)
        metrics_dir = tmp_path / "wandb"
        _write_metrics(metrics, metrics_dir)

        captured = capsys.readouterr()
        assert "metrics-test-slug.json" in captured.out

    def test_no_caller_scope_variables(self, tmp_path: Path):
        """_write_metrics should NOT reference run_slug, step, tok_per_sec, etc.

        These variables exist only in the train() function scope. If
        _write_metrics tries to print them, it will raise NameError.
        This was a real bug: the function contained print statements
        referencing train()-scope variables.
        """
        from m2r.train import _write_metrics

        metrics = _make_metrics(tmp_path)
        metrics_dir = tmp_path / "wandb"

        # This should NOT raise NameError
        _write_metrics(metrics, metrics_dir)

        # If we get here, the function completed without referencing
        # caller-scope variables — that's the test passing.

    def test_all_expected_keys_preserved(self, tmp_path: Path):
        """_write_metrics preserves all metric keys in the JSON."""
        from m2r.train import _write_metrics

        metrics = _make_metrics(tmp_path)
        metrics_dir = tmp_path / "wandb"
        _write_metrics(metrics, metrics_dir)

        expected = metrics_dir / "metrics-test-slug.json"
        with open(expected) as f:
            data = json.load(f)

        # Check key fields are preserved
        assert "run_slug" in data
        assert "throughput_tok_s" in data
        assert "loss" in data
        assert "params" in data
        assert "l3_mb" in data
        assert "efficiency_ratio" in data
        assert "model" in data
        assert "d_model" in data
        assert "n_layers" in data
        assert "layer_types" in data
        assert "window" in data
        assert "d_ff" in data
        assert "dtype" in data
        assert "compile" in data
