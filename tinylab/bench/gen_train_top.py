"""Generate train-top YAML from fastest{N}.yaml.

Reads the #1 experiment from the fastest-N output, then writes
train_top.yaml with 5 epochs (1,629,040,640 tokens).

Usage::

    PYTHONPATH=.. uv run -m tinylab.bench.gen_train_top \
        --input tinylab/bench/output/20261021_090000/fastest10.yaml \
        --output tinylab/bench/output/20261021_090000/train_top.yaml

"""

from __future__ import annotations

import argparse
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
    parser = argparse.ArgumentParser(
        description="Generate train-top YAML from fastest-N selection"
    )
    parser.add_argument(
        "--input", "-i",
        type=str,
        default="tinylab/bench/output/fastest10.yaml",
        help="Path to fastest{N}.yaml (default: tinylab/bench/output/fastest10.yaml)",
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="tinylab/bench/output/train_top.yaml",
        help="Path to write train_top.yaml (default: tinylab/bench/output/train_top.yaml)",
    )
    args = parser.parse_args()

    fastest_path = Path(args.input)
    if not fastest_path.exists():
        print(f"ERROR: {fastest_path} not found. Run `make train-fast` first.")
        sys.exit(1)

    with open(fastest_path) as f:
        config = yaml.safe_load(f)

    experiments = config.get("experiments", [])
    if not experiments:
        print("ERROR: No experiments in fastest{N}.yaml.")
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

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w") as f:
        yaml.dump(top_config, f, default_flow_style=False)

    print(f"\nConfig written to {out_path}")
    print(f"  Tokens: {TOTAL_TOKENS_5EPOCHS:,} (5 epochs)")


if __name__ == "__main__":
    main()
