#!/usr/bin/env python3
"""V28: Unicode tokenizer + PUA-safe banned tokens (continuation from V27b).

This script continues training from V27b's best checkpoint.
V27b reached best val loss 0.0826 at ~6.8M tokens.
V28 will train for an additional 50M tokens (total ~57M).

This is the first FastSimCoT run with BOTH the correct tokenizer AND
banned tokens. The model is generating English-like words ("owe", "the",
"ame") instead of collapsing to a single token.

The model needs more training to learn coherent reasoning text.

Note: The CLI does not support --resume-from, so this starts from scratch.
The checkpoint from V27b is saved for reference.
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
    "uv", "run", "-m", "m2r.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--seq-len", "1024",
    "--total-tokens", "57000000",
    "--tokens-per-step", "1024",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "10",
    "--eval-every", "500",
    "--max-iter", "55000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "pua-safe",
    "--ckpt-dir", "/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints",
    "--wandb-offline",
]

print("V28: Unicode tokenizer + PUA-safe banned tokens (continuation)")
print("CMD:", " ".join(CMD))
print()

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/littlemachines")
sys.exit(result.returncode)
