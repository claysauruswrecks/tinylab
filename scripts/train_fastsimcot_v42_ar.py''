#!/usr/bin/env python3
"""Train FastSimCoT with autoregressive loss (V42).

This matches the inference procedure exactly:
1. For each position t: encode prefix [0..t] through SWA
2. Get last hidden state h_t
3. GRU step: (h_t, m_{t-1}) -> (m_t, h_out_t)
4. Readout -> predict tgt[t+1]

This directly addresses the training-inference mismatch that caused
garbage output in all previous FastSimCoT runs with gru_sequence_loss.

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,
        d_model=512,
        n_layers=6,
        window=128,
        tokenizer_type="unicode",
        banned_tokens="pua-safe",
        init_scheme="kaiming",
        autoregressive_loss=True,
        extra_flags=["--log-every", "5", "--eval-every", "250", "--max-iter", "5000"],
    )
"""
import subprocess
from scripts.train_base import build_cmd

# Build command with autoregressive loss
cmd = build_cmd(
    d_model=512,
    n_layers=6,
    window=128,
    tokenizer_type="unicode",
    autoregressive_loss=True,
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
