#!/usr/bin/env python3
"""Train FastSimCoT on math reasoning data.

FastSimCoT is an optimized version of SimCoT with:
- Single-path architecture (no encoder/decoder split)
- Shared GRU projections (fewer params)
- Efficient readout mechanism

Usage:
    python scripts/train_fastsimcot_math.py

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
        d_model=256,
        n_layers=6,
        seq_len=4096,
        lr=3e-5,
        warmup=2000,
        extra_flags=["--weight-decay", "0.1", "--grad-clip", "1.0",
                     "--total-tokens", "3145728000", "--dtype", "fp32",
                     "--label-smoothing", "0.05", "--wandb-offline",
                     "--max-iter", "3000"],
    )
"""

import subprocess, sys

data_file = "/Users/couchetard/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
cmd = [
    sys.executable, "-m", "m2r.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", data_file,
    "--d-model", "256",
    "--n-layers", "6",
    "--seq-len", "4096",
    "--lr", "3e-05",
    "--warmup", "2000",
    "--weight-decay", "0.1",
    "--grad-clip", "1.0",
    "--tokenizer-type", "unicode",
    "--total-tokens", "3145728000",
    "--dtype", "fp32",  # Use fp32 for stable CPU training
    "--seq-len-cap", "4096",
    "--wandb-offline",
    "--label-smoothing", "0.05",
    "--wandb-project", "m2r-train-fastsimcot-math",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
]

result = subprocess.run(cmd, cwd="/Users/couchetard/openagent-workspace/private/littlemachines", timeout=3600)
sys.exit(result.returncode)
