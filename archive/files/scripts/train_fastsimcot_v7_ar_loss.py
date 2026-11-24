#!/usr/bin/env python3
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: 61 historical training scripts (v3–v43, codi, simcot, hybrid, nemotron, v0/v1) that predate the unified ``tinylab.train`` package. They use hardcoded paths, ad-hoc subprocess calls, and are superseded by YAML configs in experiments/ plus the composition model pipeline.
#
# Future integration plan: The experiment knowledge is preserved in scripts/consolidated_experiments.py (reference only). If any training technique (e.g., gru-sequence-loss, autoregressive-loss, specific init schemes) is still needed, it should be wired through the modern config system (tinylab/train/config.py) and tested in the composition ramp pipeline, not via standalone scripts.
# ============================================================================
#
"""Train FastSimCoT with autoregressive loss — Experiment 4.

FastSimCoT-v7: Autoregressive loss mode (Hypothesis 4).

Key difference from teacher-forced training (H0):
- Teacher-forced: feed ground-truth tokens, predict next token at each position
- Autoregressive: feed ground-truth tokens, but encode each PREFIX separately
  and train the GRU step-by-step, matching the inference procedure exactly

H4 hypothesis: The collapse is caused by training-task mismatch.
During teacher-forced training, the model sees the full sequence at once.
During inference, it generates tokens one at a time.
This mismatch causes the GRU to learn a different pattern than it needs.

By training with autoregressive loss (one prefix at a time), we align
the training distribution with the inference distribution.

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
    "--wandb-project", "m2r-train-fastsimcot-v7-ar",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
    "--autoregressive-loss",
]

if __name__ == "__main__":
    print(f"Running: {' '.join(CMD)}")
    subprocess.run(CMD)
