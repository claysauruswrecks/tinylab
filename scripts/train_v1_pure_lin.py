#!/usr/bin/env python3
"""Train V1Model with pure linear attention (no SWA).

Hypothesis: Pure Linear Attention avoids autoregressive collapse because
Linear Attention provides global context at every layer, unlike SWA which
only sees a sliding window. This should prevent the repetition loop that
causes collapse.
"""
import subprocess, sys

data_file = "/Users/couchetard/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
cmd = [
    sys.executable, "-m", "m2r.train",
    "--model", "v1",
    "--data-source", "local",
    "--data-file", data_file,
    "--d-model", "256",
    "--n-layers", "6",
    "--seq-len", "1024",
    "--lr", "3e-05",
    "--warmup", "500",
    "--weight-decay", "0.1",
    "--grad-clip", "1.0",
    "--tokenizer-type", "unicode",
    "--total-tokens", "3145728000",
    "--dtype", "fp32",
    "--seq-len-cap", "1024",
    "--wandb-offline",
    "--label-smoothing", "0.05",
    "--wandb-project", "m2r-v1-lin",
    "--wandb-dir", "wandb-data",
    "--max-iter", "3000",
    "--layer-types", "vectorized_lin,vectorized_lin,vectorized_lin,vectorized_lin,vectorized_lin,vectorized_lin",
]

result = subprocess.run(cmd, cwd="/Users/couchetard/openagent-workspace/private/littlemachines", timeout=3600)
sys.exit(result.returncode)
