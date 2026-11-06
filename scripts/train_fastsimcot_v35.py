#!/usr/bin/env python3
"""V35: GRU sequence loss + scheduled sampling + improved scoring (normalized axes).

V34 showed that scheduled sampling changes the collapse pattern (from [188] to #)
but the model still collapses at step 2000 (val_loss=1.32, score=9).

The problem was the scoring: loss floor at 0.1 drowned out improvements because
500K token runs have much higher loss than 1B token runs. V35 uses improved
scoring with normalized axes and loss floor raised to 2.0.

Key changes from V34:
  - Improved 5-axis scoring: normalized axes to 0-1 range
  - Loss floor raised from 0.1 to 2.0 (appropriate for 500K token runs)
  - More training steps (50M tokens instead of 2M)
  - Same scheduled sampling (10% -> 50% linearly)

This allows the score to capture improvements even when val_loss > 0.1.
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )


import subprocess
import sys
from pathlib import Path

DATA = Path("/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet")

CMD = (
    f"python -m tinylab.train "
    f"--model fastsimcot "
    f"--tokenizer-type unicode "
    f"--banned-tokens pua-safe "
    f"--seq-len 1024 "
    f"--d-model 512 "
    f"--n-layers 6 "
    f"--dff 1024 "
    f"--window 256 "
    f"--lr 0.0001 "
    f"--warmup 1000 "
    f"--total-tokens 50000000 "
    f"--tokens-per-step 1024 "
    f"--log-every 100 "
    f"--eval-every 500 "
    f"--data-source local "
    f"--data-file {DATA} "
    f"--init-scheme xavier "
    f"--ckpt-dir checkpoints "
    f"--resume-from checkpoints/best_fastsimcot__d512__6l512__lr0p0001__uni__1024__20261027_2148.pt "
    f"--gru-sequence-loss "
    f"--scheduled-sampling "
    f"--wandb-offline "
)

print("=" * 80)
print("V35: GRU sequence loss + scheduled sampling + improved scoring")
print("=" * 80)
print(f"Data: {DATA}")
print(f"CMD: {CMD}")
print("=" * 80)

result = subprocess.run(
    CMD,
    shell=True,
    cwd=str(Path(__file__).parent.parent),
)
sys.exit(result.returncode)
