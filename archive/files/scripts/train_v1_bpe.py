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
"""Train v1 (mixed SWA/Linear Attention) model with AMX BPE tokenizer.

This tests whether the autoregressive collapse is caused by the Unicode
tokenizer's byte-level granularity (sub-word tokens) vs the AMX BPE
tokenizer's word-level granularity (whole words as single tokens).

Both tokenizers have 16384 vocab size, but AMX BPE tokens are semantic
(whole words like "the", "and", "hello") while Unicode tokens are bytes
("the" = 3 tokens: [116, 104, 101]).

V1Model with AMX BPE should match the v0 AMX setup (which works!) but
with V1 architecture (banded_swa + vectorized_lin attention).

Expected: If BPE prevents collapse, then the tokenizer granularity is
the root cause of V1Model collapse.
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
    "--model", "v1",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--seq-len", "1024",
    "--total-tokens", "194969600",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "5",
    "--eval-every", "250",
    "--max-iter", "5000",
    "--d-model", "256",
    "--n-layers", "6",
    "--window", "128",
    "--tokenizer-type", "amx_bpe",
]

print(" ".join(cmd))
subprocess.run(cmd)
