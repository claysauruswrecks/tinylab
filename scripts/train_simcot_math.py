#!/usr/bin/env python3
"""Train SimCoT — 6-layer SWA + GRU on math data.

Architecture:
    x → [6 SWA blocks] → h_enc
    x → [6 SWA blocks] → h_dec
    h_enc, h_dec → GRU → readout → logits

Expected: ~232k tok/s on this machine (per earlier Docker runs).
"""
import subprocess, sys

cmd = [
    sys.executable, "-m", "m2r.train",
    "--model", "simcot",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--data-source", "local",
    "--lr", "3e-05",
    "--seq-len-cap", "1024",
    "--n-layers", "6",
    "--d-model", "256",
    "--dtype", "bf16",
    "--total-tokens", "20000000",
    "--log-every", "5",
]

subprocess.run(cmd)
