#!/usr/bin/env python3
"""V34: Fine-tune V32 with autoregressive loss on SHORT sequences.

V33 showed that autoregressive loss at seq_len=1024 is infeasible (213s/step).
V34 uses seq_len=64 where AR loss is fast enough (~2-3s/step).

The idea: fine-tune the V32 model on short sequences with AR loss to teach
the GRU how to maintain memory across autoregressive steps. Then evaluate
on longer sequences.

Configuration:
  - Resumes from V32 best checkpoint
  - Autoregressive loss
  - Short sequences: seq_len=64
  - Same d_model=512, n_layers=6
  - Unicode tokenizer, PUA-safe banned tokens
  - Short run: 1M tokens (~15,625 steps at 64 tokens/step)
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

CKPT = Path("/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d512__6l512__lr0p0001__uni__1024__20261026_1530.pt")
DATA = Path("/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet")

if not CKPT.exists():
    print(f"ERROR: V32 checkpoint not found: {CKPT}")
    sys.exit(1)

CMD = (
    f"uv run -m m2r.train "
    f"--model fastsimcot "
    f"--data-source local "
    f"--data-file {DATA} "
    f"--seq-len 64 "
    f"--total-tokens 1000000 "
    f"--tokens-per-step 64 "
    f"--lr 5e-5 "
    f"--warmup 100 "
    f"--log-every 10 "
    f"--eval-every 500 "
    f"--max-iter 5000 "
    f"--tokenizer-type unicode "
    f"--banned-tokens pua-safe "
    f"--autoregressive-loss "
    f"--d-model 512 "
    f"--n-layers 6 "
    f"--window 32 "
    f"--dff 640 "
    f"--ckpt-dir /Users/couchetard/openagent-workspace/private/littlemachines/checkpoints "
    f"--wandb-offline "
    f"--resume-from {CKPT}"
)

print("=" * 80)
print("V34: V32 + autoregressive loss (short seq=64)")
print("=" * 80)
print(f"Checkpoint: {CKPT.name}")
print(f"Data: {DATA}")
print(f"CMD: {CMD}")
print("=" * 80)

subprocess.run(CMD, shell=True, check=True)
