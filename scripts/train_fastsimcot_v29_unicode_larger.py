#!/usr/bin/env python3
"""V29: Unicode tokenizer + PUA-safe banned tokens + larger model (d_model=512).

This experiment tests if a larger model can learn coherent reasoning text.
V27b (d_model=256) was generating English-like words but no coherent reasoning.
V29 will use d_model=512 to see if more capacity helps.

Training target: 50M tokens (faster than 194M).
Expected runtime: ~2-3 hours at ~5000 tok/s.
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
    "--total-tokens", "50000000",
    "--tokens-per-step", "1024",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "10",
    "--eval-every", "500",
    "--max-iter", "49000",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "pua-safe",
    "--ckpt-dir", "/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints",
    "--wandb-offline",
    "--d-model", "512",
]

print("V29: Unicode tokenizer + PUA-safe banned tokens + d_model=512")
print("CMD:", " ".join(CMD))
print()

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/littlemachines")
sys.exit(result.returncode)
