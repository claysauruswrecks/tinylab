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
"""V35: Autoregressive loss on first window only (seq_len=64, window=32).

Strategy: Train with autoregressive loss on the first window (32 tokens)
where the model can see meaningful context, then switch to teacher-forced
last-position loss for the rest. This is a hybrid approach that avoids
the extreme slowness of full-sequence AR loss.

The key insight: the GRU needs to learn to maintain state during autoregressive
generation. Training with AR loss on the first window teaches the GRU to
handle multi-step input. The teacher-forced loss on the rest teaches the
model to predict the final answer.
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )

import subprocess
import sys
from pathlib import Path

# Use the canonical data path
DATA_FILE = "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet"

# Build command
CMD = (
    f"uv run python -m tinylab.train "
    f"--model fastsimcot "
    f"--tokenizer-type unicode "
    f"--banned-tokens 256-16383 "
    f"--d-model 256 "
    f"--n-layers 6 "
    f"--dff 512 "
    f"--seq-len 64 "
    f"--window 32 "
    f"--lr 1e-4 "
    f"--warmup 1000 "
    f"--total-tokens 20000000 "
    f"--tokens-per-step 32 "
    f"--log-every 100 "
    f"--val-every 500 "
    f"--snapshot-every 1000 "
    f"--seed 42 "
    f"--data-file {DATA_FILE} "
    f"--autoregressive-loss "
    f"--init-scheme xavier "
)

print(f"V35: AR loss on first window, d_model=256, seq_len=64, window=32")
print(f"CMD: {CMD}")

result = subprocess.run(CMD, shell=True, env={**__import__('os').environ})
sys.exit(result.returncode)
