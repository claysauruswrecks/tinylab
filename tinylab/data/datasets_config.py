"""Declarative dataset configuration loader.

Loads tinylab/data/datasets.yaml at import time and provides
get_dataset_config(key) for looking up parsing rules.

Each dataset entry maps to a dataset key used in training configs.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

# Absolute path to the YAML config — loaded once at import time.
_CONFIG_PATH = Path(__file__).parent / "datasets.yaml"
_DATASETS: dict[str, dict[str, Any]] | None = None


def _load_datasets() -> dict[str, dict[str, Any]]:
    """Load and return the datasets YAML as a dict."""
    with open(_CONFIG_PATH, "r") as f:
        data = yaml.safe_load(f)
    return data.get("datasets", {})


def get_dataset_config(key: str) -> dict[str, Any] | None:
    """Return the config for *key*, or None if not found.

    The key is the short name used in training configs (e.g.
    ``"nemotron-sft-math-v4"``), not the full HF dataset name.

    Returns a dict with keys: source, column, format, reasoning (optional).
    """
    global _DATASETS
    if _DATASETS is None:
        _DATASETS = _load_datasets()
    return _DATASETS.get(key)


def resolve_dataset_key(dataset_name: str) -> str | None:
    """Map a dataset name (HF alias or key) to a YAML config key.

    Known HF dataset names map to their config key. If the name
    matches a YAML key directly, return it. Otherwise return None.

    For pretrain datasets with the same source but different
    dataset_config, the full name is used (e.g.
    "nvidia/Nemotron-Pretraining-Specialized-v1.1/Nemotron-Pretraining-Formal-Logic").

    Args:
        dataset_name: HF dataset name (e.g. "nvidia/Nemotron-SFT-Math-v4")
                      or config key (e.g. "nemotron-sft-math-v4").

    Returns:
        Config key string, or None if no mapping found.
    """
    global _DATASETS
    if _DATASETS is None:
        _DATASETS = _load_datasets()

    # Direct key match
    if dataset_name in _DATASETS:
        return dataset_name

    # Build reverse map: HF name -> config key
    # For datasets with the same source but different configs,
    # use the full composite name to avoid collisions.
    _reverse: dict[str, str] = {}
    # Also store source-only mappings for convenience lookups.
    _source_only: dict[str, str] = {}
    for cfg_key, cfg in _DATASETS.items():
        source = cfg.get("source", "")
        dc = cfg.get("dataset_config", "")
        if source:
            _source_only[source] = cfg_key
        if source and dc:
            _reverse[f"{source}/{dc}"] = cfg_key
        elif source:
            _reverse[source] = cfg_key

    # Try composite name first (source/dataset_config)
    if dataset_name in _reverse:
        return _reverse[dataset_name]

    # Try source-only match
    if dataset_name in _source_only:
        return _source_only[dataset_name]

    return None


def format_type(key: str) -> str | None:
    """Return the format type for a dataset key, or None."""
    cfg = get_dataset_config(key)
    return cfg.get("format") if cfg else None


def reasoning_mode(key: str) -> str:
    """Return the reasoning content mode for a dataset key.

    Modes (matching NVIDIA Model-Optimizer):
    - "native": pass reasoning_content through (default)
    - "inline": wrap in ````thinking```` tags and prepend to content
    - "strip": discard reasoning_content entirely
    - "parse": if reasoning_content missing, parse embedded delimiters

    Args:
        key: Dataset config key (e.g. "nemotron-sft-math-v4").

    Returns:
        Reasoning mode string, defaults to "native".
    """
    cfg = get_dataset_config(key)
    if cfg:
        mode = cfg.get("reasoning_mode", "native")
        valid = {"native", "inline", "strip", "parse"}
        if mode in valid:
            return mode
    return "native"


def reasoning_delimiters(key: str) -> list[dict[str, str]] | None:
    """Return the delimiter list for a dataset key, or None.

    Used when reasoning_mode is "parse" to try embedded delimiters
    in assistant content.

    Args:
        key: Dataset config key.

    Returns:
        List of {start, end} dicts, or None.
    """
    cfg = get_dataset_config(key)
    if cfg and cfg.get("reasoning_mode") == "parse":
        return cfg.get("reasoning", {}).get("delimiters")
    return None
