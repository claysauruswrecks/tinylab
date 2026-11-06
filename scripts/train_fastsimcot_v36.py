#!/usr/bin/env python3
"""V36: Fresh training with lower LR, d_model=256, 50M tokens.

Lower LR (5e-5) to help escape sharp local minima.
d_model=256 for speed (faster than 512).
50M tokens for more exposure.
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )

import subprocess
import sys

DATA_FILE = "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet"

CMD = (
    f"uv run python -m tinylab.train "
    f"--model fastsimcot "
    f"--tokenizer-type unicode "
    f"--banned-tokens 256-16383 "
    f"--d-model 256 "
    f"--n-layers 6 "
    f"--dff 512 "
    f"--seq-len 1024 "
    f"--window 256 "
    f"--lr 5e-5 "
    f"--warmup 2000 "
    f"--total-tokens 50000000 "
    f"--tokens-per-step 32 "
    f"--log-every 100 "
    f"--data-source local "
    f"--data-file {DATA_FILE} "
    f"--init-scheme xavier "
)

print(f"V36: Fresh, LR=5e-5, d_model=256, 50M tokens")
print(f"CMD: {CMD}")

result = subprocess.run(CMD, shell=True, env={**__import__('os').environ})
sys.exit(result.returncode)
