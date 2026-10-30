#!/usr/bin/env python3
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

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/littlemachines")
sys.exit(result.returncode)
