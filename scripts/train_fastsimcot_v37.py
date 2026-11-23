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
#"""V37: d_model=512, LR=1e-4, Unicode + PUA-safe bans, 20M tokens.

Builds on V32 (d_model=512, LR=1e-4) which showed initial ICL accuracy (0.020)
but collapsed to 'h'. V36 (d_model=256, LR=5e-5) was even slower and never
showed ICL. V37 tries d_model=512 with the same LR as V32 but with the GRU
memory fix and logit_bias optimization.

Hypothesis: d_model=512 has enough capacity for coherent reasoning with
Unicode tokenizer, but needs the GRU memory fix and stable training.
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

# Base directory
BASE = Path(__file__).parent.parent

# Build command
CMD = (
    f"uv run python -m tinylab.train "
    f"--model fastsimcot "
    f"--tokenizer-type unicode "
    f"--banned-tokens 256-16383 "
    f"--d-model 512 "
    f"--n-layers 6 "
    f"--dff 1024 "
    f"--seq-len 1024 "
    f"--window 256 "
    f"--lr 0.0001 "
    f"--warmup 1000 "
    f"--total-tokens 20000000 "
    f"--tokens-per-step 32 "
    f"--log-every 100 "
    f"--data-source local "
    f"--data-file /Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet "
    f"--init-scheme xavier "
    f"--ckpt-dir checkpoints "
)

print(f"CMD: {CMD}", flush=True)

result = subprocess.run(
    CMD,
    shell=True,
    cwd=str(BASE),
)

sys.exit(result.returncode)
