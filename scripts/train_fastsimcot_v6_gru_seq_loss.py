#!/usr/bin/env python3
"""Train FastSimCoT with GRU sequence loss — Experiment 1.

FastSimCoT-v6: GRU sequence loss mode (Hypothesis 1).
- Trains the GRU readout with sequence data
- Feeds encoder hidden states to GRU sequentially (like autoregressive gen)
- GRU processes one encoder hidden state at a time, predicts next token
- This matches the training distribution to the inference distribution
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
    "--wandb-project", "m2r-train-fastsimcot-v6-gru-seq",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
    "--gru-sequence-loss",
]

if __name__ == "__main__":
    print(f"Running: {' '.join(CMD)}")
    subprocess.run(CMD)
