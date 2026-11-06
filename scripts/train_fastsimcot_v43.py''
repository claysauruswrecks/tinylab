#!/usr/bin/env python3
"""Train FastSimCoT with last-position loss (V43).

The _gru_sequence_loss trains the model to predict every token in the
sequence given the encoder state at that position. This doesn't match
inference, where we only have the prompt encoder states.

_v43 uses _last_position_loss: encode the full sequence, feed the last
encoder state through the GRU, and predict the last token. This matches
inference where we encode the prompt and predict the next token.

To reproduce with Nemotron pretrain data instead of local parquet:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # or path to cached parquet
        d_model=512,
        n_layers=6,
        window=128,
        banned_tokens="pua-safe",
        extra_flags=["--log-every", "5", "--eval-every", "250", "--max-iter", "5000"],
    )
"""
import subprocess
from scripts.train_base import build_cmd

cmd = build_cmd(
    d_model=512,
    n_layers=6,
    window=128,
    tokenizer_type="unicode",
    # NO gru_sequence_loss — uses _last_position_loss by default
    banned_tokens="pua-safe",
    init_scheme="kaiming",
    extra_flags=[
        "--log-every", "5",
        "--eval-every", "250",
        "--max-iter", "5000",  # 500K tokens
    ],
)

print(" ".join(cmd))
subprocess.run(cmd)
