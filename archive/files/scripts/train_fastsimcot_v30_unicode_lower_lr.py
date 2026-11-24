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
"""V30: Unicode tokenizer + PUA-safe banned tokens + lower LR.

V27b (LR=1e-4) was generating English-like words but became unstable
(val loss went from 0.0826 to 8.8190). V30 uses LR=5e-5 to reduce
instability.

Training target: 50M tokens.
Expected runtime: ~4 hours at ~3100 tok/s.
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
    "--total-tokens", "50000000",
    "--tokens-per-step", "1024",
    "--lr", "5e-5",
    "--warmup", "100",
    "--log-every", "10",
    "--eval-every", "500",
    "--max-iter", "49000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "pua-safe",
    "--ckpt-dir", "/Users/couchetard/openagent-workspace/private/tinylab/checkpoints",
    "--wandb-offline",
]

print("V30: Unicode tokenizer + PUA-safe banned tokens + LR=5e-5")
print("CMD:", " ".join(CMD))
print()

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/tinylab")
sys.exit(result.returncode)
