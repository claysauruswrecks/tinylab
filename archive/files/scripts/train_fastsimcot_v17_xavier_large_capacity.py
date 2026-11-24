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
"""FastSimCoT V17 — Xavier initialization + ASCII-only + larger capacity (d_model=512).

Combines V13 (larger capacity d_model=512 + ASCII-only) with V16 (Xavier init + ASCII-only).

Hypothesis: Larger capacity + Xavier init + ASCII-only will achieve:
- Better val loss than V16 (~0.7490)
- Higher 5-axis score than V16 (~4120)
- Non-zero ICL accuracy (like V13)

Expected: 5-axis score > 4500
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
    "--wandb-project", "m2r-train-fastsimcot-v17-xavier-large-capacity",
    "--wandb-dir", "wandb-data",
    "--max-iter", "12000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "128-16383",
    "--init-scheme", "xavier",
]

print("Starting V17 (Xavier init + ASCII-only + d_model=512)...")
print(f"Command: {' '.join(CMD)}")
subprocess.run(CMD)
