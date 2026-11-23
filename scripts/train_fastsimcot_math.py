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
    sys.executable, "-m", "tinylab.train",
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

result = subprocess.run(cmd, cwd="/Users/couchetard/openagent-workspace/private/tinylab", timeout=3600)
sys.exit(result.returncode)
