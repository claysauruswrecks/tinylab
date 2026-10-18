"""The checked-in grid must match the catalog generator."""

from __future__ import annotations

from pathlib import Path

import yaml

from m2r.bench.runners.launch import grid_config, smoke_config
from m2r.catalog import AXES, tokenizer_for, trainable_names


GRID = Path(__file__).resolve().parents[1] / "bench" / "experiments_grid_all.yaml"
SMOKE = Path(__file__).resolve().parents[1] / "bench" / "experiments_smoke.yaml"


def _load(path: Path) -> dict:
    text = path.read_text()
    # Drop the generated-file comment. It is not part of the config.
    lines = [line for line in text.splitlines() if not line.startswith("#")]
    return yaml.safe_load("\n".join(lines))


def test_grid_file_matches_generator():
    assert _load(GRID) == grid_config()


def test_smoke_file_matches_generator():
    data = _load(SMOKE)
    assert data == smoke_config()
    assert {row["model"] for row in data["experiments"]} == set(trainable_names())
    assert all(row["total_tokens"] == 1_000_000 for row in data["experiments"])


def test_tokenizer_follows_catalog():
    data = _load(GRID)
    for row in data["experiments"]:
        assert row["tokenizer_type"] == tokenizer_for(row["model"])


def test_old_axis_values_still_present():
    data = _load(GRID)
    seen = set()
    for row in data["experiments"]:
        for key, value in row.items():
            seen.add((key, value))
    assert 0.0005 in AXES["lr"]
    assert ("lr", 0.0001) in seen
    assert ("lr", 0.0005) in seen
    assert ("lr", 0.001) in seen
    assert ("seq_len", 512) in seen
    assert ("seq_len", 1024) in seen
    assert ("seq_len", 4096) in seen
    assert ("n_layers", 12) in seen
    assert ("latent_tokens", 8) in seen
    assert ("loop_r", 24) in seen
    assert ("readout", "factorized") in seen
    assert "wandb_offline" not in GRID.read_text()
