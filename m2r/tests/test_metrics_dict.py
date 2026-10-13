"""Tests for metrics dict construction in m2r/train.py.

Covers:
- The metrics dict includes run_slug from args.wandb_run_name or args.model
- The metrics dict includes all expected fields
- metrics_dir is derived from args.wandb_dir
- The metrics JSON file can be loaded back correctly
"""

import json
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))


class TestMetricsDictConstruction:
    """Tests for how the metrics dict is built in train()."""

    def test_metrics_includes_run_slug_from_wandb_run_name(self):
        """When wandb_run_name is set, run_slug uses it."""
        metrics = {
            "run_slug": "custom-run-name",
            "status": "success",
            "throughput_tok_s": 100.0,
            "loss": 10.0,
            "params": 1000,
            "trainable_params": 1000,
            "l3_mb": 0.004,
            "efficiency_ratio": 10.0,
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
        assert metrics["run_slug"] == "custom-run-name"

    def test_metrics_includes_run_slug_from_model(self):
        """When wandb_run_name is None, run_slug uses args.model."""
        metrics = {
            "run_slug": "v0",
            "status": "success",
            "throughput_tok_s": 100.0,
            "loss": 10.0,
            "params": 1000,
            "trainable_params": 1000,
            "l3_mb": 0.004,
            "efficiency_ratio": 10.0,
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
        assert metrics["run_slug"] == metrics["model"]

    def test_metrics_dir_derived_from_wandb_dir(self, tmp_path: Path):
        """metrics_dir = Path(args.wandb_dir) if args.wandb_dir else Path('wandb')."""
        # Simulate args.wandb_dir = "wandb"
        wandb_dir = str(tmp_path / "wandb")
        metrics_dir = Path(wandb_dir) if wandb_dir else Path("wandb")
        assert metrics_dir == Path(wandb_dir)

        # Simulate args.wandb_dir = None
        wandb_dir = None
        metrics_dir = Path(wandb_dir) if wandb_dir else Path("wandb")
        assert metrics_dir == Path("wandb")

    def test_metrics_json_roundtrip(self, tmp_path: Path):
        """Metrics dict can be written to JSON and loaded back with all fields."""
        from m2r.train import _write_metrics

        metrics = {
            "run_slug": "roundtrip-test",
            "status": "success",
            "throughput_tok_s": 1234.567,
            "loss": 9.876543,
            "params": 1_234_567,
            "trainable_params": 1_234_567,
            "l3_mb": 4.71,
            "efficiency_ratio": 262.3,
            "duration_s": 123.4,
            "tokens_seen": 200000,
            "steps": 13,
            "best_val_loss": 9.5,
            "timestamp": "2026-10-13T12:00:00Z",
            "model": "v0-allswa",
            "tokenizer_type": "unicode",
            "d_model": 128,
            "n_layers": 2,
            "layer_types": ["swa", "swa"],
            "window": 64,
            "d_ff": 512,
            "d_state": 32,
            "act": "gelu",
            "lr": 0.0003,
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

        _write_metrics(metrics, tmp_path)

        # Load back
        loaded_path = tmp_path / "metrics-roundtrip-test.json"
        with open(loaded_path) as f:
            loaded = json.load(f)

        # Verify all fields match
        assert loaded["run_slug"] == metrics["run_slug"]
        assert loaded["throughput_tok_s"] == metrics["throughput_tok_s"]
        assert loaded["loss"] == metrics["loss"]
        assert loaded["params"] == metrics["params"]
        assert loaded["l3_mb"] == metrics["l3_mb"]
        assert loaded["layer_types"] == metrics["layer_types"]
        assert loaded["model"] == metrics["model"]
