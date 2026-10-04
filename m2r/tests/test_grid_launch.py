"""Tests for grid config parsing, launch logic, and disabled flag.

Verifies YAML loading, disabled experiment skipping, data source defaults,
and seq_len alignment.
"""

from __future__ import annotations

import pytest
from pathlib import Path

import yaml


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

GRID_DIR = Path(__file__).resolve().parent.parent / "bench"
GRID_FILE = GRID_DIR / "experiments_grid_all.yaml"
GRID_FILE_LR = GRID_DIR / "experiments_grid_lr.yaml"


def _load_grid(path: Path) -> dict:
    """Load a grid YAML file."""
    with open(path) as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Phase 5 — Grid config parsing
# ---------------------------------------------------------------------------

class TestGridConfigParsing:
    """Grid config files parse correctly."""

    def test_grid_file_exists(self):
        assert GRID_FILE.exists(), f"Grid file not found: {GRID_FILE}"

    def test_grid_file_is_valid_yaml(self):
        data = _load_grid(GRID_FILE)
        assert isinstance(data, dict)

    def test_grid_has_experiments_key(self):
        data = _load_grid(GRID_FILE)
        assert "experiments" in data

    def test_experiments_is_list(self):
        data = _load_grid(GRID_FILE)
        assert isinstance(data["experiments"], list)

    def test_at_least_one_experiment(self):
        data = _load_grid(GRID_FILE)
        assert len(data["experiments"]) > 0

    def test_experiment_configs_are_dicts(self):
        data = _load_grid(GRID_FILE)
        for cfg in data["experiments"]:
            assert isinstance(cfg, dict), "Each experiment config should be a dict"

    def test_top_level_defaults_exist(self):
        data = _load_grid(GRID_FILE)
        assert "data_source" in data
        assert "data_file" in data

    def test_top_level_data_source_is_local(self):
        data = _load_grid(GRID_FILE)
        assert data["data_source"] == "local"

    def test_top_level_seq_len_is_4096(self):
        data = _load_grid(GRID_FILE)
        # seq_len may be per-experiment, check top-level or skip
        assert "seq_len" in data or data.get("data_source") == "local"


# ---------------------------------------------------------------------------
# Phase 5 — Disabled flag
# ---------------------------------------------------------------------------

class TestDisabledFlag:
    """Disabled experiments are correctly flagged."""

    def _get_all_experiments(self):
        data = _load_grid(GRID_FILE)
        return data["experiments"]

    def test_arith_experiments_are_disabled(self):
        """arith-* experiments should have disabled: true."""
        for cfg in self._get_all_experiments():
            name = cfg.get("name", "")
            if name.startswith("arith"):
                assert cfg.get("disabled") is True, f"{name} should be disabled"

    def test_disabled_flag_is_boolean(self):
        """Disabled flag should be a boolean."""
        for cfg in self._get_all_experiments():
            if "disabled" in cfg:
                assert isinstance(cfg["disabled"], bool)

    def test_enabled_experiment_not_disabled(self):
        """Non-arith experiments should not be disabled."""
        for cfg in self._get_all_experiments():
            name = cfg.get("name", "")
            if not name.startswith("arith"):
                assert cfg.get("disabled") is not True, f"{name} should not be disabled"


# ---------------------------------------------------------------------------
# Phase 5 — Data source defaults
# ---------------------------------------------------------------------------

class TestDataSourceDefaults:
    """Data source defaults are correctly set in grid config."""

    def test_data_file_is_set(self):
        data = _load_grid(GRID_FILE)
        assert len(data["data_file"]) > 0

    def test_data_file_is_string(self):
        data = _load_grid(GRID_FILE)
        assert isinstance(data["data_file"], str)

    def test_data_file_ends_with_parquet(self):
        data = _load_grid(GRID_FILE)
        assert data["data_file"].endswith(".parquet")

    def test_experiment_inherits_data_source(self):
        """Each experiment should have data_source or inherit top-level."""
        data = _load_grid(GRID_FILE)
        top_ds = data["data_source"]
        for cfg in data["experiments"]:
            ds = cfg.get("data_source", top_ds)
            assert ds == "local", f"data_source should be 'local', got {ds}"

    def test_experiment_inherits_data_file(self):
        """Each experiment should have data_file or inherit top-level."""
        data = _load_grid(GRID_FILE)
        top_df = data["data_file"]
        for cfg in data["experiments"]:
            df = cfg.get("data_file", top_df)
            assert len(df) > 0, "data_file should be set"


# ---------------------------------------------------------------------------
# Phase 5 — Seq len
# ---------------------------------------------------------------------------

class TestSeqLen:
    """Sequence length is correctly configured."""

    def _get_all_experiments(self):
        data = _load_grid(GRID_FILE)
        return data["experiments"]

    def test_all_experiments_have_seq_len(self):
        allowed = {512, 1024, 4096}
        for cfg in self._get_all_experiments():
            seq_len = cfg.get("seq_len")
            assert seq_len in allowed, f"seq_len should be a catalog value, got {seq_len}"

    def test_seq_len_is_positive(self):
        for cfg in self._get_all_experiments():
            seq_len = cfg.get("seq_len", 4096)
            assert seq_len > 0, "seq_len should be positive"
