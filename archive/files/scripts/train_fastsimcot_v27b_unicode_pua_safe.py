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
"""V27b: Unicode tokenizer + PUA-safe banned tokens.

This is the first FastSimCoT run with BOTH the correct tokenizer AND
banned tokens. All previous runs used the BPE tokenizer (Nemotron,
131K vocab) with a model that has only 16,384 embedding entries.

V27b uses the Unicode tokenizer (16,384 tokens) which matches the model's
embedding table size, AND bans all tokens > 255 (preserving PUA special
token bytes 128-142, 176, 243).

This eliminates both:
1. Token clamping (BPE tokenizer produces tokens up to 131K)
2. Collapse to random high-numbered tokens (by banning > 255)
"""
import subprocess
import sys

CMD = [
    "uv", "run", "-m", "tinylab.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--seq-len", "1024",
    "--total-tokens", "194969600",
    "--tokens-per-step", "1024",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "10",
    "--eval-every", "500",
    "--max-iter", "19000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "pua-safe",
]

print("V27b: Unicode tokenizer + PUA-safe banned tokens")
print("CMD:", " ".join(CMD))
print()

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/tinylab")
sys.exit(result.returncode)
