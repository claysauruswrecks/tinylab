#!/usr/bin/env python3
"""Train FastSimCoT on math reasoning data — optimized config.

FastSimCoT-v3: tuned hyperparameters for best val_loss.
- Lower LR (2e-05) for stability
- Higher grad-clip (2.0) to reduce oscillation
- No label smoothing for cleaner loss landscape
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )


import subprocess
import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)

DATA_FILE = "/Users/couchetard/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
WANDB_DIR = os.path.join(REPO_DIR, "wandb-data")

CMD = [
    sys.executable, "-m", "tinylab.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", DATA_FILE,
    "--d-model", "256",
    "--n-layers", "6",
    "--seq-len", "4096",
    "--lr", "2e-05",
    "--warmup", "2000",
    "--weight-decay", "0.1",
    "--grad-clip", "2.0",
    "--tokenizer-type", "unicode",
    "--total-tokens", "3145728000",
    "--dtype", "fp32",
    "--seq-len-cap", "4096",
    "--wandb-offline",
    "--wandb-project", "m2r-train-fastsimcot-v3",
    "--wandb-dir", WANDB_DIR,
    "--max-iter", "3000",
]

print("Launching FastSimCoT-v3:")
print(" ".join(CMD))
print()

result = subprocess.run(CMD)
sys.exit(result.returncode)
