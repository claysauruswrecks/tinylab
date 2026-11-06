#!/usr/bin/env python3
"""FastSimCoT V11 — Unicode tokenizer with banned tokens (all tokens > 255).

Hypothesis: The collapse is caused by the UnicodeTokenizer producing rare
Unicode codepoints (4535, 3863, 7123, etc.) that the model never trains
on, so they win argmax during generation.

Fix: Ban all token IDs >= 256 (outside valid UTF-8 byte range). The model
is forced to generate from the actual byte range, which should prevent
collapse to rare Unicode codepoints.

This is a quick, low-cost test — same architecture as V5/V8, just with
banned tokens.
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )


import subprocess
import sys

# Build the command
CMD = [
    sys.executable, "-m", "tinylab.train",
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
    "--wandb-project", "m2r-train-fastsimcot-v11-banned",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "256-16383",
]

print(f"Running: {' '.join(CMD)}")
print("=" * 80)
result = subprocess.run(CMD)
print("=" * 80)
print(f"Exit code: {result.returncode}")
