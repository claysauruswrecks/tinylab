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
"""V27: Unicode tokenizer baseline (no bans, no BCE).

This is the first FastSimCoT run with the CORRECT tokenizer for the model.
All previous runs (V5-V26) used the BPE tokenizer (Nemotron, 131K vocab)
with a model that has only 16,384 embedding entries. This caused massive
token clamping (90%+ of tokens mapped to token 16383), which was the
root cause of collapse.

V27 uses the Unicode tokenizer (16,384 tokens) which matches the model's
embedding table size. This eliminates token clamping entirely.

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    CMD = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )
"""
import subprocess
import sys
from scripts.train_base import build_cmd

CMD = build_cmd(
    extra_flags=[
        "--data-source", "local",
        "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
        "--tokenizer-type", "unicode",
    ],
)

print("V27: Unicode tokenizer baseline (no bans, no BCE)")
print("CMD:", " ".join(CMD))
print()

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/tinylab")
sys.exit(result.returncode)
