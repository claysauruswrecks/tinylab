#!/usr/bin/env python3
"""FastSimCoT V14 — Mixed training (teacher-forced + autoregressive loss) + ASCII-only.

FastSimCoT-v14: d_model=256, 6 layers, Unicode tokenizer, banned tokens 128-16383,
mixed training mode (50% teacher-forced, 50% autoregressive).

Hypothesis: Mixing teacher-forced and autoregressive training will help the model
learn both the data distribution and the autoregressive generation policy.

Expected: 5-axis score > 4500 (vs V12's 4096)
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
    "--wandb-project", "m2r-train-fastsimcot-v14-mixed-training",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "128-16383",
    "--autoregressive-loss",
]

print("Starting V14 (Mixed training + ASCII-only)...")
print(f"Command: {' '.join(CMD)}")
subprocess.run(CMD)
