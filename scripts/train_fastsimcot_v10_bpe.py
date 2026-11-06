#!/usr/bin/env python3
"""Train FastSimCoT with BPE tokenizer — Experiment 10.

FastSimCoT-v10: d_model=256, 6 layers, BPE tokenizer.

Hypothesis: The UnicodeTokenizer causes collapse because it treats every UTF-8 byte as a token,
leading to rare Unicode codepoints (like 4535, 3863) that the model collapses to.
BPE tokenization should fix this because:
1. BPE vocabularies don't have rare Unicode codepoints
2. BPE tokens are more semantically meaningful
3. The AMX model uses BPE and doesn't collapse in the same way

Prediction: BPE tokenization will produce more diverse and coherent output.
"""
To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HuggingFace
    )


import subprocess
import sys

CMD = [
    sys.executable, "-m", "tinylab.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", "/Users/couchetard/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet",
    "--d-model", "256",
    "--n-layers", "6",
    "--window", "128",
    "--act", "gelu",
    "--lr", "1e-05",
    "--warmup", "2000",
    "--grad-clip", "0.0",
    "--dtype", "fp32",
    "--seq-len", "4096",
    "--seq-len-cap", "1024",
    "--total-tokens", "194969600",
    "--eval-every", "500",
    "--wandb-offline",
    "--wandb-project", "m2r-train-fastsimcot-v10-bpe",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
    "--tokenizer-type", "amx_bpe",
]

subprocess.run(CMD)
