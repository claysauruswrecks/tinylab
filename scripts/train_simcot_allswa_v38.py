#!/usr/bin/env python3
"""V38: simcot-allswa — single-path all-SWA with imitation loss (DYSI).

Tests whether imitation loss bridges the gap between teacher-forced training
and autoregressive inference, fixing the exposure bias that causes token
collapse in V33-V37.

Imitation Loss (DYSI, Lin & Joty 2023):
- During training, run the GRU in both teacher-forced mode and self-generated mode
- Compute MSE between GRU hidden states from both modes
- Total loss = CE loss + lambda * imitation_loss
- This forces the GRU to behave indistinguishably regardless of input source
- Directly targets exposure bias: the root cause of autoregressive collapse

Architecture: x -> SWA blocks (n_layers) -> GRU -> attention projection -> readout
All blocks are SWA (no linear attention layers).

Key configs:
  - d=256, 6 layers, d_mem=16, imitation_loss=True, imitation_lambda=0.5
  - scheduled_sampling=True (combined with imitation loss for robustness)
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
    f"--model simcot-allswa "
    f"--tokenizer-type unicode "
    f"--banned-tokens pua-safe "
    f"--seq-len 1024 "
    f"--d-model 256 "
    f"--n-layers 6 "
    f"--dff 512 "
    f"--window 64 "
    f"--d-mem 16 "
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
    f"--gru-sequence-loss "
    f"--scheduled-sampling "
    f"--imitation-loss "
    f"--imitation-lambda 0.5 "
    f"--wandb-offline "
)

print("=" * 80)
print("V38: simcot-allswa — imitation loss (DYSI) to fix exposure bias")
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
