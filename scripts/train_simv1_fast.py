#!/usr/bin/env python3
"""Train SimV1 model — 12-layer SWA + GRU on math data.

Architecture:
    x → [12 SWA blocks] → h_last → GRU → readout → logits

Design rationale:
    - 12 SWA blocks (no positional emb) for deeper reasoning
    - Single path (no dual encoder/decoder) for speed
    - GRU memory + readout for stateful reasoning
    - Math data for meaningful loss signal

Expected: 12 layers should give better reasoning than 6, while
keeping the single-path design fast.

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,
        model="simv1",
        n_layers=12,
        d_model=256,
        seq_len=1024,
        lr=3e-5,
        extra_flags=["--dtype", "bf16", "--total-tokens", "20000000",
                     "--log-every", "5"],
    )
"""
import subprocess, sys

cmd = [
    sys.executable, "-m", "tinylab.train",
    "--model", "simv1",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--data-source", "local",
    "--lr", "3e-05",
    "--seq-len-cap", "1024",
    "--n-layers", "12",
    "--d-model", "256",
    "--dtype", "bf16",
    "--total-tokens", "20000000",
    "--log-every", "5",
]

subprocess.run(cmd)
