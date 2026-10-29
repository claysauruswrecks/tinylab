#!/usr/bin/env python3
"""Train v1 (mixed SWA/Linear Attention) model with unicode tokenizer.

V1Model uses the same architecture as v0 AMX (which works!) but with
unicode tokenizer. This is the mixed SWA/Linear Attention architecture
that avoids the collapse seen in pure SWA models.

Expected: standard Transformer autoregressive training -> coherent generation.
"""
import subprocess

cmd = [
    "uv", "run", "-m", "m2r.train",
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
