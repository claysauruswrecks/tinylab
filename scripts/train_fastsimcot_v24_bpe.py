#!/usr/bin/env python3
"""FastSimCoT V24 — AMX BPE tokenizer with fastsimcot model.

Path A: Tests whether the BPE tokenizer prevents collapse-to-repetition.
The AMX model uses BPE and does not collapse in the same way as our
UnicodeTokenizer-based FastSimCoT models.

Key differences from UnicodeTokenizer:
- BPE vocab has ~16k learned subword units (not raw Unicode codepoints)
- All tokens in BPE vocab have training signal (learned from data)
- No rare Unicode codepoints (4535, 3863, 7123) that the model has
  never seen during training

Hypothesis: The collapse was a tokenizer artifact. With BPE, all tokens
are semantically meaningful subwords from the training data, so the model
should not collapse to rare/unseen tokens.

Note: The fastsimcot family now supports both unicode and amx_bpe tokenizers
(see m2r/catalog.py).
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
    "--lr", "0.0001",
    "--warmup-steps", "100",
    "--tokenizer-type", "amx_bpe",
    "--snapshot-every", "500",
    "--seed", "42",
]

print(f"V24 BPE Tokenizer Training")
print(f"Data: {DATA_FILE}")
print(f"Command: {' '.join(CMD)}")
print()

subprocess.run(CMD, cwd=str(BASE))
