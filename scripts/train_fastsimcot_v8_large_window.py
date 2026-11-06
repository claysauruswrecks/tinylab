#!/usr/bin/env python3
"""Train FastSimCoT with larger window — Experiment 5.

FastSimCoT-v8: Larger SWA window (256 instead of 128).

Hypothesis: The collapse is caused by the small SWA window (128 tokens).
With a larger window, the model can attend to more context and learn
longer-range dependencies.

Same stable config: fp32, low LR, no grad clip.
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
    "--window", "256",  # Larger window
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
    "--wandb-project", "m2r-train-fastsimcot-v8-large-window",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
]

if __name__ == "__main__":
    print(f"Running: {' '.join(CMD)}")
    subprocess.run(CMD)
