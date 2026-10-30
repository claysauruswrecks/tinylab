#!/usr/bin/env python3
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
    "uv", "run", "-m", "m2r.train",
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
    "--ckpt-dir", "/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints",
    "--wandb-offline",
]

print("V30: Unicode tokenizer + PUA-safe banned tokens + LR=5e-5")
print("CMD:", " ".join(CMD))
print()

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/littlemachines")
sys.exit(result.returncode)
