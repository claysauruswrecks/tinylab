"""NVIDIA Nemotron dataset constants for training scripts.

This module provides shared constants and helpers for all experiment scripts
that want to use Nemotron HuggingFace datasets. It keeps dataset names,
configs, and paths in one place so every script stays in sync.

Usage in experiment scripts:
    from scripts.nvidia_data import PRETRAIN_DS, SFT_MATH_DS, SFT_CODE_DS

    # Pretrain with Nemotron data
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=PRETRAIN_DS["local"],
    )

    # Stream from HuggingFace
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # streams from HF
    )

This module is imported by train_base.py and can be imported by any
experiment script that needs Nemotron dataset configuration.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Dataset constants — names match HuggingFace repo names exactly
# ---------------------------------------------------------------------------

# Pretrain: Nemotron-Pretraining-Specialized-v1.1 (4 configs)
HF_PRETRAIN_NAME = "nvidia/Nemotron-Pretraining-Specialized-v1.1"
PRETRAIN_CONFIGS = [
    "Nemotron-Pretraining-Formal-Logic",
    "Nemotron-Pretraining-Economics",
    "Nemotron-Pretraining-Multiple-Choice",
    "Nemotron-Pretraining-Unconditional-Algorithmic",
]

# SFT: Math reasoning (messages column)
HF_SFT_MATH_NAME = "nvidia/Nemotron-SFT-Math-v4"

# SFT: Code reasoning (input+output columns)
HF_SFT_CODE_NAME = "nvidia/OpenCodeReasoning"
SFT_CODE_CONFIG = "split_0"

# ---------------------------------------------------------------------------
# Local paths — cached HuggingFace data on disk
# ---------------------------------------------------------------------------

# Common cache locations — try multiple paths
_CACHE_PATHS = [
    Path.home() / ".cache/huggingface/hub",
    Path("/tmp/huggingface-cache"),
]

# Public data path (OpenAgent workspace)
_OPENAGENT_PUBLIC = Path("/Users/couchetard/openagent-workspace/public")
LOCAL_MATH_PARQUET = str(_OPENAGENT_PUBLIC / "littlelearner-chat" / "math.parquet")


def find_dataset_local(dataset_name: str) -> Optional[Path]:
    """Find a cached HuggingFace dataset on disk.

    Searches common cache locations for a dataset snapshot.
    Returns None if not found.

    Args:
        dataset_name: HuggingFace dataset repo name (e.g. "nvidia/Nemotron-Pretraining-Specialized-v1.1")

    Returns:
        Path to the snapshot directory, or None if not cached.
    """
    # Normalize: "nvidia/Nemotron-Pretraining-Specialized-v1.1" -> "datasets--nvidia--Nemotron-Pretraining-Specialized-v1.1"
    cache_name = "datasets--" + dataset_name.replace("/", "--")
    for cache_dir in _CACHE_PATHS:
        snapshot_dir = cache_dir / "datasets" / cache_name / "snapshots"
        if snapshot_dir.exists():
            # Return the first (usually only) snapshot
            snapshots = list(snapshot_dir.iterdir())
            if snapshots:
                return snapshots[0]
    return None


# ---------------------------------------------------------------------------
# Convenience dicts for build_cmd_hf
# ---------------------------------------------------------------------------

# Map of dataset_type -> (hf_name, config_or_none)
HF_DATASET_MAP = {
    "pretrain": (HF_PRETRAIN_NAME, "Nemotron-Pretraining-Formal-Logic"),
    "sft_math": (HF_SFT_MATH_NAME, None),
    "sft_code": (HF_SFT_CODE_NAME, SFT_CODE_CONFIG),
}
