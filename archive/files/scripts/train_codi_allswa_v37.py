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
"""V37: codi-allswa — single-path all-SWA Codi with discovery head.

Tests whether merging codi's encoder/decoder split into a single path
of SWA blocks with the discovery head mechanism improves reasoning.

Architecture: x -> SWA blocks (n_layers) -> GRU -> discovery head -> readout
All blocks are SWA (no linear attention layers). Discovery head provides
auxiliary vocab prediction loss alongside main token prediction.

Key configs to test:
  - d=256, 6 layers, latent_tokens=4, discovery_lambda=0.1 (matching codi baseline)

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    CMD = build_cmd_hf(
        dataset_type="pretrain",
        data_file=str(DATA),
        model="codi-allswa",
        d_model=256,
        n_layers=6,
        window=64,
        banned_tokens="pua-safe",
        gru_sequence_loss=True,
        extra_flags=["--dff", "512", "--latent-tokens", "4",
                     "--discovery-lambda", "0.1", "--scheduled-sampling",
                     "--ckpt-dir", "checkpoints", "--wandb-offline"],
    )
"""

import subprocess
import sys
from pathlib import Path

from scripts.train_base import build_cmd

DATA = Path("/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet")

CMD = build_cmd(
    model="codi-allswa",
    d_model=256,
    n_layers=6,
    window=64,
    tokenizer_type="unicode",
    banned_tokens="pua-safe",
    init_scheme="xavier",
    gru_sequence_loss=True,
    extra_flags=[
        "--seq-len", "1024",
        "--total-tokens", "50000000",
        "--tokens-per-step", "1024",
        "--lr", "0.0001",
        "--warmup", "1000",
        "--log-every", "100",
        "--eval-every", "500",
        "--data-source", "local",
        "--data-file", str(DATA),
        "--dff", "512",
        "--latent-tokens", "4",
        "--discovery-lambda", "0.1",
        "--scheduled-sampling",
        "--ckpt-dir", "checkpoints",
        "--wandb-offline",
    ],
)

print("=" * 80)
print("V37: codi-allswa — single-path all-SWA Codi with discovery head")
print("=" * 80)
print(f"Data: {DATA}")
print(f"CMD: {' '.join(CMD)}")
print("=" * 80)

result = subprocess.run(CMD)
sys.exit(result.returncode)
