#!/usr/bin/env python3
"""V39: simcot-allswa — single-path all-SWA with Professor Forcing.

Tests whether Professor Forcing (Wu et al. 2016) fixes autoregressive collapse.

Professor Forcing:
- During teacher-forced training, a "professor" network generates noisy inputs
- The "student" network must predict the next token from noisy inputs
- Noise level decreases over training (like scheduled sampling)
- Directly targets exposure bias: forces the model to learn recovery from noise
- More aggressive than imitation loss: instead of matching hidden states,
  the model must denoise and produce correct outputs

Architecture: x -> SWA blocks (n_layers) -> GRU -> attention projection -> readout
All blocks are SWA (no linear attention layers).

Key configs:
  - d=256, 6 layers, d_mem=16, professor_forcing=True, noise_scale=0.3
  - scheduled_sampling=True (combined with professor forcing for robustness)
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
    f"--professor-forcing "
    f"--noise-scale 0.3 "
    f"--wandb-offline "
)

print("=" * 80)
print("V39: simcot-allswa — Professor Forcing to fix exposure bias")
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
