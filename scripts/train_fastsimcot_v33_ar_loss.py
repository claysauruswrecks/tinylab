#!/usr/bin/env python3
"""V33: Continue V32 with autoregressive loss.

V32 was trained with teacher-forced last-position loss only. The model
generates correct single-step predictions but collapses in autoregressive
mode because the GRU memory is never updated during inference.

We fixed the GRU memory bug (generate_latents now writes _mem_buf).
V33 trains with autoregressive loss to bridge the training-inference gap.

Configuration:
  - d_model=512, n_layers=6, q_heads=2, d_head=32, d_ff=640
  - Unicode tokenizer (vocab 16,384)
  - PUA-safe banned tokens (256-16383)
  - Autoregressive loss (trains step-by-step)
  - LR=1e-4 (same as V32)
  - Resumes from V32 best checkpoint
  - Short run: 5M tokens (~600 steps at seq_len=1024, tokens_per_step=1024)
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

# V32 best checkpoint (d_model=512, lr=1e-4)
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
    f"--seq-len 1024 "
    f"--total-tokens 5000000 "
    f"--tokens-per-step 1024 "
    f"--lr 1e-4 "
    f"--warmup 100 "
    f"--log-every 10 "
    f"--eval-every 500 "
    f"--max-iter 5500 "
    f"--tokenizer-type unicode "
    f"--banned-tokens pua-safe "
    f"--autoregressive-loss "
    f"--d-model 512 "
    f"--n-layers 6 "
    f"--window 256 "
    f"--dff 640 "
    f"--ckpt-dir /Users/couchetard/openagent-workspace/private/littlemachines/checkpoints "
    f"--wandb-offline "
    f"--resume-from {CKPT}"
)

print("=" * 80)
print("V33: V32 checkpoint + autoregressive loss (short run)")
print("=" * 80)
print(f"Checkpoint: {CKPT.name}")
print(f"Data: {DATA}")
print(f"CMD: {CMD}")
print("=" * 80)

subprocess.run(CMD, shell=True, check=True)
