"""V33: GRU sequence loss + weighted 5-axis scoring + early stopping.

V32 (d_model=512, unicode, PUA-safe) achieved first non-zero ICL accuracy (0.020)
but collapsed in autoregressive generation. The root cause is training only on
the last token instead of the full sequence.

V33 trains with _gru_sequence_loss (GRU readout on full sequence, teacher-forced).
This trains the GRU to handle multi-step input, matching autoregressive generation.

Key changes from V32:
  - _gru_sequence_loss instead of _last_position_loss
  - --seq-len 1024 (same as V32, not default 16384)
  - --banned-tokens pua-safe (same as V32)
  - Weighted 5-axis scoring (25/25/20/15/15) with loss floor
  - Early stopping: train < 10k tok/s abort, infer < 50 tok/s mark collapsed
  - d_model=512, n_layers=6, window=256 (same as V32)
  - lr=1e-4, warmup=1000
  - seq_len=1024, total_tokens=50M (2.5x more than V32)

To reproduce with Nemotron pretrain data instead of local parquet:
    from scripts.train_base import build_cmd_hf
    CMD = " ".join(build_cmd_hf(
        dataset_type="pretrain",
        data_file="/path/to/math.parquet",
        model="fastsimcot",
        d_model=512,
        n_layers=6,
        window=256,
        tokenizer_type="unicode",
        banned_tokens="pua-safe",
        init_scheme="xavier",
        gru_sequence_loss=True,
        seq_len=1024,
        total_tokens=50_000_000,
        lr=1e-4,
        warmup=1000,
        extra_flags=["--ckpt-dir", "checkpoints"],
    ))
"""

import subprocess
import sys
from pathlib import Path

from scripts.train_base import build_cmd

DATA = Path("/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet")

cmd = build_cmd(
    d_model=512,
    n_layers=6,
    window=256,
    tokenizer_type="unicode",
    banned_tokens="pua-safe",
    init_scheme="xavier",
    gru_sequence_loss=True,
    extra_flags=[
        "--seq-len", "1024",
        "--total-tokens", "50000000",
        "--lr", "0.0001",
        "--warmup", "1000",
        "--log-every", "100",
        "--eval-every", "500",
        "--data-file", str(DATA),
        "--ckpt-dir", "checkpoints",
    ],
)

print("=" * 80)
print("V33: GRU sequence loss + weighted 5-axis scoring + early stopping")
print("=" * 80)
print(f"Data: {DATA}")
print(f"CMD: {' '.join(cmd)}")
print("=" * 80)

result = subprocess.run(cmd)
sys.exit(result.returncode)
