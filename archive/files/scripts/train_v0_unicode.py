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
"""Train v0 (mixed SWA/Linear Attention) model with unicode tokenizer.

The v0 model uses standard Transformer architecture with mixed
SWA/Linear Attention layers. It predicts the last token of the sequence.
Unlike FastSimCoT, it has no GRU and uses standard positional encoding.

This should work for autoregressive generation because:
1. Standard positional encoding works at any sequence length
2. Standard Transformer autoregressive training (next-token prediction)
3. No GRU to complicate inference
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )

import subprocess

cmd = [
    "uv", "run", "-m", "tinylab.train",
    "--model", "v0",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--seq-len", "1024",
    "--total-tokens", "194969600",
    "--tokens-per-step", "1024",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "5",
    "--eval-every", "250",
    "--max-iter", "5000",
    "--d-model", "256",
    "--n-layers", "6",
    "--window", "128",
    "--tokenizer-type", "unicode",
]

print(" ".join(cmd))
subprocess.run(cmd)
