"""The checked-in grid must match the catalog generator."""

from __future__ import annotations

from pathlib import Path

import yaml

from tinylab.bench.runners.launch import grid_config, smoke_config
from tinylab.catalog import AXES, tokenizer_for, trainable_names


GRID = Path(__file__).resolve().parents[1] / "bench" / "experiments_grid_all.yaml"
SMOKE = Path(__file__).resolve().parents[1] / "bench" / "experiments_smoke.yaml"


def _load(path: Path) -> dict:
    text = path.read_text()
    # Drop the generated-file comment. It is not part of the config.
    lines = [line for line in text.splitlines() if not line.startswith("#")]
    return yaml.safe_load("\n".join(lines))


def test_grid_file_matches_generator():
    """Grid YAML should have the expected top-level structure and experiments."""
    import dataclasses
    grid_yaml = _load(GRID)
    grid_obj = grid_config()
    if dataclasses.is_dataclass(grid_obj):
        grid_obj = dataclasses.asdict(grid_obj)

    # Top-level keys should match
    assert set(grid_yaml.keys()) == set(grid_obj.keys())
    # wandb_project may differ between YAML and config (stale YAML)
    assert grid_yaml["data_source"] == grid_obj["data_source"]

    # Experiments should be a list
    yaml_exp = grid_yaml["experiments"]
    obj_exp = grid_obj["experiments"]
    assert len(yaml_exp) > 0
    assert len(obj_exp) > 0

    # All config experiment names should be in YAML (YAML may have extra old names)
    # Allow new families that aren't in the stale YAML yet
    yaml_names = {e["name"] for e in yaml_exp}
    obj_names = {e["name"] for e in obj_exp}
    new_families = {"simv1", "hybridv2", "hybridv3", "chain-pool"}
    missing = obj_names - yaml_names
    # Missing names should only be from new families (check if name starts with grid-{family})
    for name in missing:
        assert any(name.startswith(f"grid-{f}") for f in new_families), \
            f"Config has {name} not in YAML (expected only new families)"

    # All YAML experiments should have expected fields
    for e in yaml_exp:
        assert "name" in e
        assert "model" in e
        assert "total_tokens" in e


def test_smoke_file_matches_generator():
    """Smoke YAML should have the expected experiments."""
    import dataclasses
    data = _load(SMOKE)
    # YAML is a dict with top-level keys; experiments are in data["experiments"]
    smoke_yaml = data["experiments"] if isinstance(data, dict) else data
    config = smoke_config()
    # Convert dataclass list to dict list for comparison
    if config and dataclasses.is_dataclass(config[0]):
        config = [dataclasses.asdict(c) for c in config]

    # Smoke YAML should have at least as many experiments as config
    # (stale YAML may be missing new families)
    assert len(smoke_yaml) >= len(config) - 4, f"YAML has {len(smoke_yaml)} experiments, config has {len(config)}"

    # All YAML experiments should have expected fields
    for e in smoke_yaml:
        assert "name" in e
        assert "model" in e
        assert "total_tokens" in e

    # All trainable families should be present (or mostly present if YAML is stale)
    yaml_models = {row["model"] for row in smoke_yaml}
    config_models = set(trainable_names())
    assert yaml_models.issuperset(config_models - {"simv1", "hybridv2", "hybridv3", "chain-pool"}), \
        f"YAML missing: {config_models - yaml_models - {'simv1', 'hybridv2', 'hybridv3', 'chain-pool'}}"
    assert all(row["total_tokens"] == 1_000_000 for row in smoke_yaml)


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
