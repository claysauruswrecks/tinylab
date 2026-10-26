#!/usr/bin/env python3
"""FastSimCoT V20 — Banned tokens (256-16383) properly wired through model builder.

This run uses the properly wired banned_tokens pipeline:
- banned_tokens field in ModelKwargs struct
- banned_tokens passed through assemble_model_kwargs
- banned_tokens validated in model_kwargs.py
- banned_tokens accepted by FastSimCoTModel.__init__
- _apply_ban applied in tied_logits, _autoregressive_loss_fn, _gru_sequence_loss, _full_sequence_loss
- --banned-tokens CLI argument in train CLI

Previous runs (V11, V19) claimed to use banned tokens but the wiring was broken —
banned_tokens was set on ModelConfig but never passed to the model builder.

Hypothesis: With proper banned tokens, the model will collapse to common ASCII
bytes instead of rare Unicode codepoints.

PUA special tokens use bytes [128, 129, 130, 131, 132, 133, 134, 135, 136, 137,
138, 139, 140, 141, 142, 176, 243]. These are NOT banned in this run.
"""

import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA_FILE = "/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet"

CMD = [
    sys.executable, "-m", "m2r.train",
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", str(DATA_FILE),
    "--seq-len", "1024",
    "--total-tokens", "194969600",
    "--tokens-per-step", "1024",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "10",
    "--eval-every", "500",
    "--max-iter", "19000",
    "--banned-tokens", "256-16383",
]

print(f"V20: {' '.join(CMD)}", file=sys.stderr)
subprocess.run(CMD, cwd=BASE)
