#!/usr/bin/env python3
"""FastSimCoT V13 — Larger capacity (d_model=512) + ASCII-only banned tokens.

FastSimCoT-v13: d_model=512, 6 layers, Unicode tokenizer, banned tokens 128-16383.

Hypothesis: Combining larger capacity (d_model=512) with ASCII-only banning will
achieve the highest 5-axis score by giving the model more capacity to learn
diverse outputs while forcing it to use only ASCII characters.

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

# Command to run the training
CMD = [
    sys.executable, "-u", "-m", "tinylab.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet",
    "--d-model", "512",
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
    "--wandb-project", "m2r-train-fastsimcot-v13-large-capacity-ascii",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "128-16383",
]

print("Starting V13 (Larger capacity + ASCII-only)...")
print(f"Command: {' '.join(CMD)}")
subprocess.run(CMD)
