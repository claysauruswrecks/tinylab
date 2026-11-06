#!/usr/bin/env python3
"""Train FastSimCoT with full-sequence loss — collapse fix experiment.

FastSimCoT-v5: sequence loss mode.
- Full-sequence loss over all positions (not just last position)
- Prevents last-position-only collapse by training on every token
- Uses per-position readout via seq_readout layer
- Same stable config: fp32, low LR, no grad clip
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

DATA_PATH = "/Users/couchetard/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"

CMD = [
    sys.executable, "-m", "tinylab.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", DATA_PATH,
    "--d-model", "256",
    "--n-layers", "6",
    "--window", "128",
    "--act", "gelu",
    "--lr", "1e-05",
    "--warmup", "2000",
    "--grad-clip", "0.0",
    "--dtype", "fp32",
    "--seq-len", "4096",
    "--seq-len-cap", "1024",
    "--total-tokens", "194969600",
    "--eval-every", "500",
    "--wandb-offline",
    "--wandb-project", "m2r-train-fastsimcot-v5-seq-loss",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
    "--sequence-loss",
]

if __name__ == "__main__":
    print(f"Running: {' '.join(CMD)}")
    subprocess.run(CMD)
