#!/usr/bin/env python3
"""Train v1 (mixed SWA/Linear Attention) model with AMX BPE tokenizer.

This tests whether the autoregressive collapse is caused by the Unicode
tokenizer's byte-level granularity (sub-word tokens) vs the AMX BPE
tokenizer's word-level granularity (whole words as single tokens).

Both tokenizers have 16384 vocab size, but AMX BPE tokens are semantic
(whole words like "the", "and", "hello") while Unicode tokens are bytes
("the" = 3 tokens: [116, 104, 101]).

V1Model with AMX BPE should match the v0 AMX setup (which works!) but
with V1 architecture (banded_swa + vectorized_lin attention).

Expected: If BPE prevents collapse, then the tokenizer granularity is
the root cause of V1Model collapse.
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
    "--tokenizer-type", "amx_bpe",
]

print(" ".join(cmd))
subprocess.run(cmd)
