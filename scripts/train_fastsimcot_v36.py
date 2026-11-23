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
"""V36: Fresh training with lower LR, d_model=256, 50M tokens.

Lower LR (5e-5) to help escape sharp local minima.
d_model=256 for speed (faster than 512).
50M tokens for more exposure.
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )

import subprocess
import sys

DATA_FILE = "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet"

CMD = (
    f"uv run python -m tinylab.train "
    f"--model fastsimcot "
    f"--tokenizer-type unicode "
    f"--banned-tokens 256-16383 "
    f"--d-model 256 "
    f"--n-layers 6 "
    f"--dff 512 "
    f"--seq-len 1024 "
    f"--window 256 "
    f"--lr 5e-5 "
    f"--warmup 2000 "
    f"--total-tokens 50000000 "
    f"--tokens-per-step 32 "
    f"--log-every 100 "
    f"--data-source local "
    f"--data-file {DATA_FILE} "
    f"--init-scheme xavier "
)

print(f"V36: Fresh, LR=5e-5, d_model=256, 50M tokens")
print(f"CMD: {CMD}")

result = subprocess.run(CMD, shell=True, env={**__import__('os').environ})
sys.exit(result.returncode)
