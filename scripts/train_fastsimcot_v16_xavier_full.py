#!/usr/bin/env python3
"""FastSimCoT V16 — Xavier initialization + ASCII-only + 11,900 steps.

Continues V15 with full training to completion (194M tokens, ~11,900 steps).
V15 was killed at step 10,300. This run will complete the full training.

Configuration:
- Xavier initialization
- ASCII-only tokens (ban 128-16383)
- d_model=256, 6 layers, window=128
- Target: 194,969,600 tokens (~11,900 steps)
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )


import subprocess
import sys

CMD = [
    sys.executable, "-u", "-m", "tinylab.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet",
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
    "--wandb-project", "m2r-train-fastsimcot-v16-xavier-init-full",
    "--wandb-dir", "wandb-data",
    "--max-iter", "12000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "128-16383",
    "--init-scheme", "xavier",
]

print("Starting V16 (Xavier initialization + ASCII-only, full training)...")
print(f"Command: {' '.join(CMD)}")
subprocess.run(CMD)
