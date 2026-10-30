#!/usr/bin/env python3
"""V32: Unicode tokenizer + PUA-safe banned tokens + larger model (d_model=512).

V29 (d_model=512) was stuck during initialization (435GB VSZ). V32 uses the
same configuration but with a shorter training target to reduce the time spent
initializing.

The larger model (d_model=512) has ~34M params (vs 13M for d_model=256).
This should help the model learn coherent reasoning text.

Training target: 20M tokens (faster than 50M).
Expected runtime: ~2 hours at ~2700 tok/s.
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
    "--total-tokens", "20000000",
    "--tokens-per-step", "1024",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "10",
    "--eval-every", "200",
    "--max-iter", "19500",
    "--tokenizer-type", "unicode",
    "--banned-tokens", "pua-safe",
    "--ckpt-dir", "/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints",
    "--wandb-offline",
    "--d-model", "512",
]

print("V32: Unicode tokenizer + PUA-safe banned tokens + d_model=512")
print("CMD:", " ".join(CMD))
print()

result = subprocess.run(CMD, cwd="/Users/couchetard/openagent-workspace/private/littlemachines")
sys.exit(result.returncode)
