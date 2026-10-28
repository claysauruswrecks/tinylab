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

Expected runtime: ~15-20 hours at ~2700 tok/s on Apple M4 Max CPU.
"""

import subprocess
import sys
from pathlib import Path

DATA = Path("/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet")

CMD = (
    f"uv run python -m m2r.train "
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
    f"--gru-sequence-loss "
)

print("=" * 80)
print("V33: GRU sequence loss + weighted 5-axis scoring + early stopping")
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
