#!/usr/bin/env python3
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: 61 historical training scripts (v3–v43, codi, simcot, hybrid, nemotron, v0/v1) that predate the unified ``tinylab.train`` package. They use hardcoded paths, ad-hoc subprocess calls, and are superseded by YAML configs in experiments/ plus the composition model pipeline.
#
# Future integration plan: The experiment knowledge is preserved in scripts/consolidated_experiments.py (reference only). If any training technique (e.g., gru-sequence-loss, autoregressive-loss, specific init schemes) is still needed, it should be wired through the modern config system (tinylab/train/config.py) and tested in the composition ramp pipeline, not via standalone scripts.
# ============================================================================
#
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
