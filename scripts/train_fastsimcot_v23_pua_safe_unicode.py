#!/usr/bin/env python3
"""FastSimCoT V23 — Unicode tokenizer with PUA-safe banned tokens.

This run uses banned tokens (256-16383) with the Unicode tokenizer.
The fastsimcot family was reverted from amx_bpe back to unicode so that
banning tokens > 255 only removes rare Unicode codepoints while keeping
all valid UTF-8 bytes (0-255) including PUA special token bytes.

PUA bytes [128-142, 176, 243] are preserved because they are < 256.

Hypothesis: Training with banned tokens will prevent the model from
learning to output rare Unicode collapse tokens (4535, 3863, 7123),
forcing it to choose from valid bytes with training signal.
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
    "--banned-tokens", "pua-safe",
]

print(f"V23: {' '.join(CMD)}", file=sys.stderr)
subprocess.run(CMD, cwd=BASE)
