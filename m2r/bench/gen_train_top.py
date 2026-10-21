"""Generate train-top YAML from fastest10.yaml.

Reads the #1 experiment from bench/output/fastest10.yaml (top composite score
from train-fast), then writes bench/output/train_top.yaml with 5 epochs
(1,629,040,640 tokens).

Usage::

    PYTHONPATH=.. uv run -m m2r.bench.gen_train_top

"""

from __future__ import annotations

import datetime
import os
import sys
from pathlib import Path

import yaml


DEFAULT_DATA_FILE = (
    os.path.expanduser(
        "~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/"
        "snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
    )
)

# 79,543 sequences x 4,096 tokens x 5 epochs
TOTAL_TOKENS_5EPOCHS = 1_629_040_640


def main() -> None:
    fastest_path = Path("bench/output/fastest10.yaml")
    if not fastest_path.exists():
        print(f"ERROR: {fastest_path} not found. Run `make train-fast` first.")
        sys.exit(1)

    with open(fastest_path) as f:
        config = yaml.safe_load(f)

    experiments = config.get("experiments", [])
    if not experiments:
        print("ERROR: No experiments in fastest10.yaml.")
        sys.exit(1)

    best = experiments[0]
    print(f"Best model: {best['name']}")
    for k, v in best.items():
        if k not in ("wandb_project", "data_source"):
            print(f"  {k}: {v}")

    top_config = {
        "wandb_project": "m2r-train-top",
        "data_source": best.get("data_source", "local"),
        "data_file": best.get("data_file") or DEFAULT_DATA_FILE,
        "experiments": [
            {
                "name": f"top-5epoch-{best['name']}",
                **{k: v for k, v in best.items() if k not in (
                    "wandb_project", "data_source", "data_file", "name", "total_tokens",
                )},
                "total_tokens": TOTAL_TOKENS_5EPOCHS,
                "num_epochs": 5,
            }
        ],
    }

    out_path = Path("bench/output/train_top.yaml")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        yaml.dump(top_config, f, default_flow_style=False)

    print(f"\nConfig written to {out_path}")
    print(f"  Tokens: {TOTAL_TOKENS_5EPOCHS:,} (5 epochs)")


if __name__ == "__main__":
    main()
