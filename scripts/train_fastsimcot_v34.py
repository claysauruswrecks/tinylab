"""V34: GRU sequence loss + scheduled sampling + weighted 5-axis scoring.

V33 (gru_sequence_loss) showed loss dropping 5.70 -> 2.87 at step 300, but
the model still collapses to single-character repetition (e.g. 'MMMMMMMM').

The root cause is teacher forcing: the GRU always sees ground truth during
training, so it never learns to recover from its own mistakes. During
inference, the GRU processes its own predictions, which are wrong — and
it has no mechanism to recover.

V34 fixes this with scheduled sampling: randomly replace ground-truth tokens
with model predictions during training (10% at start, linearly increasing
to 50% by end of training). This forces the GRU to learn recovery from its
own mistakes, reducing the training-inference distribution mismatch.

Key changes from V33:
  - --scheduled-sampling: replaces ground-truth with model predictions
    during GRU sequence loss (10% -> 50% linearly over training)
  - Everything else same as V33: gru_sequence_loss, d_model=512, seq_len=1024

Expected behavior:
  - Early training: mostly ground truth, model learns basic patterns
  - Mid training: 30% model predictions, GRU starts recovering from errors
  - Late training: 50% model predictions, GRU handles full autoregressive

This is called "scheduled sampling" in the literature (Bengio et al. 2015).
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
print("V34: GRU sequence loss + scheduled sampling (10% -> 50%)")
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
