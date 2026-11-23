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
"""FastSimCoT V19 — PUA-safe banned tokens + Xavier init + ASCII.

Tests PUA-safe banned tokens (preserves special token bytes 128, 129, 130,
131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 176, 243)
with Xavier initialization.

Hypothesis: The ASCII-only ban (V12, V15, V16) was too aggressive — it
banned all PUA bytes that encode special tokens (turn:user, turn:assistant,
reasoning:start, etc.). By preserving PUA bytes, the model can learn to
output special tokens while still avoiding collapse to rare Unicode codepoints.

Expected: 5-axis score > 4260 (V15's peak) + ability to generate special tokens.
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
    "--wandb-project", "m2r-train-fastsimcot-v19-pua-safe",
    "--wandb-dir", "wandb-data",
    "--max-iter", "12000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "pua-safe",
    "--init-scheme", "xavier",
]

print("Starting V19 (PUA-safe banned tokens + Xavier init)...")
print(f"Command: {' '.join(CMD)}")
subprocess.run(CMD)
