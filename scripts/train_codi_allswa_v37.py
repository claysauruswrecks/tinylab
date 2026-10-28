#!/usr/bin/env python3
"""V37: codi-allswa — single-path all-SWA Codi with discovery head.

Tests whether merging codi's encoder/decoder split into a single path
of SWA blocks with the discovery head mechanism improves reasoning.

Architecture: x -> SWA blocks (n_layers) -> GRU -> discovery head -> readout
All blocks are SWA (no linear attention layers). Discovery head provides
auxiliary vocab prediction loss alongside main token prediction.

Key configs to test:
  - d=256, 6 layers, latent_tokens=4, discovery_lambda=0.1 (matching codi baseline)
"""

import subprocess
import sys
from pathlib import Path

DATA = Path("/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet")

CMD = (
    f"python -m m2r.train "
    f"--model codi-allswa "
    f"--tokenizer-type unicode "
    f"--banned-tokens pua-safe "
    f"--seq-len 1024 "
    f"--d-model 256 "
    f"--n-layers 6 "
    f"--dff 512 "
    f"--window 64 "
    f"--latent-tokens 4 "
    f"--discovery-lambda 0.1 "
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
    f"--wandb-offline "
)

print("=" * 80)
print("V37: codi-allswa — single-path all-SWA Codi with discovery head")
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
