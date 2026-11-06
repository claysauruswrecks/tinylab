#!/usr/bin/env python3
"""V41: hybrid-allswa — Mixed SWA/Lin architecture with SimCoT structured memory.

Tests whether adding Linear Attention layers to simcot-allswa fixes collapse.

Architecture: x -> [SWA, Lin, SWA, Lin, SWA, Lin] -> GRU -> attention projection -> readout

Key insight from v0: Mixed [swa, lin, swa, lin, swa, lin] works because
Linear Attention provides global context that breaks the repetition loop.

This combines:
- v0's working mixed architecture (swa + lin layers)
- simcot-allswa's structured memory (GRU + attention projection)
- GRU sequence loss for better training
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
    f"--model hybrid "
    f"--tokenizer-type unicode "
    f"--banned-tokens pua-safe "
    f"--seq-len 1024 "
    f"--d-model 256 "
    f"--n-layers 6 "
    f"--dff 512 "
    f"--layer-types swa,lin,swa,lin,swa,lin "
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
    f"--wandb-offline "
)

print("=" * 80)
print("V41: hybrid-allswa — Mixed SWA/Lin with SimCoT structured memory")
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
