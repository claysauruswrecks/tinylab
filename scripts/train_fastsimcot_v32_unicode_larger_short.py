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
"""V32: Unicode tokenizer + PUA-safe banned tokens + larger model (d_model=512).

V29 (d_model=512) was stuck during initialization (435GB VSZ). V32 uses the
same configuration but with a shorter training target to reduce the time spent
initializing.

The larger model (d_model=512) has ~34M params (vs 13M for d_model=256).
This should help the model learn coherent reasoning text.

Training target: 20M tokens (faster than 50M).
Expected runtime: ~2 hours at ~2700 tok/s.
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
    "uv", "run", "-m", "tinylab.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--seq-len", "1024",
    "--total-tokens", "20000000",
    "--tokens-per-step", "1024",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "10",
    "--eval-every", "200",
    "--max-iter", "19500",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "pua-safe",
    "--ckpt-dir", "/Users/couchetard/openagent-workspace/private/tinylab/checkpoints",
    "--wandb-offline",
    "--d-model", "512",
]

print("V32: Unicode tokenizer + PUA-safe banned tokens + d_model=512")
print("CMD:", " ".join(CMD))
print()

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/tinylab")
sys.exit(result.returncode)
