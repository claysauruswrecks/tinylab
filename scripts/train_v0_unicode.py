#!/usr/bin/env python3
"""Train v0 (mixed SWA/Linear Attention) model with unicode tokenizer.

The v0 model uses standard Transformer architecture with mixed
SWA/Linear Attention layers. It predicts the last token of the sequence.
Unlike FastSimCoT, it has no GRU and uses standard positional encoding.

This should work for autoregressive generation because:
1. Standard positional encoding works at any sequence length
2. Standard Transformer autoregressive training (next-token prediction)
3. No GRU to complicate inference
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
    "--model", "v0",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet",
    "--seq-len", "1024",
    "--total-tokens", "194969600",
    "--tokens-per-step", "1024",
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
