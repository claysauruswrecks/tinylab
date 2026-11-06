#!/usr/bin/env python3
"""Train v1 (mixed SWA/Linear Attention) model with unicode tokenizer.

V1Model uses the same architecture as v0 AMX (which works!) but with
unicode tokenizer. This is the mixed SWA/Linear Attention architecture
that avoids the collapse seen in pure SWA models.

Expected: standard Transformer autoregressive training -> coherent generation.
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )

import subprocess

cmd = [
    "uv", "run", "-m", "tinylab.train",
    "--model", "v1",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--seq-len", "1024",
    "--total-tokens", "194969600",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "5",
    "--eval-every", "250",
    "--max-iter", "5000",
    "--d-model", "256",
    "--n-layers", "6",
    "--window", "128",
    "--tokenizer-type", "unicode",
]

print(" ".join(cmd))
subprocess.run(cmd)
