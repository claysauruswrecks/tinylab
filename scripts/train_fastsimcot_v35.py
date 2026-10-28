#!/usr/bin/env python3
"""V35: Teacher-forced loss with random position sampling.

Instead of always predicting the last token, randomly sample a position
from the last 50% of the sequence. This forces the GRU to learn to handle
inputs of varying lengths, bridging the gap between teacher-forced training
and autoregressive inference.

d_model=256, seq_len=64, window=32, banned tokens 256-16383.
"""
import subprocess
import sys
from pathlib import Path

DATA_FILE = "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet"

CMD = (
    f"uv run python -m m2r.train "
    f"--model fastsimcot "
    f"--tokenizer-type unicode "
    f"--banned-tokens 256-16383 "
    f"--d-model 256 "
    f"--n-layers 6 "
    f"--dff 512 "
    f"--seq-len 64 "
    f"--window 32 "
    f"--lr 1e-4 "
    f"--warmup 1000 "
    f"--total-tokens 20000000 "
    f"--tokens-per-step 32 "
    f"--log-every 100 "
    f"--val-every 500 "
    f"--seed 42 "
    f"--data-file {DATA_FILE} "
    f"--init-scheme xavier "
)

print(f"V35: Standard teacher-forced, d_model=256, seq_len=64, window=32")
print(f"CMD: {CMD}")

result = subprocess.run(CMD, shell=True, env={**__import__('os').environ})
sys.exit(result.returncode)
