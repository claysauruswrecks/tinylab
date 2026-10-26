#!/usr/bin/env python3
"""FastSimCoT V25 — BCE loss with Unicode tokenizer.

Path B: Tests whether binary cross-entropy loss prevents collapse-to-repetition.

Cross-entropy softmax creates a "competition" problem: when the model is
uncertain, all 16,384 tokens compete, and rare tokens (4535, 3863, 7123)
always lose to common ones in the softmax denominator.

BCE treats each token as independent:
- Each token position has its own sigmoid + BCE
- No softmax competition across 16k tokens
- Rare tokens can learn their own probability without being suppressed
- The model doesn't need to "beat" 16,383 other tokens to learn

This addresses H1: distribution mismatch. The collapse was caused by
rare Unicode codepoints having zero training signal and losing softmax
competition. BCE removes the competition entirely.

Note: This uses the Unicode tokenizer (same as V23) with BCE loss
instead of cross-entropy.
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
    "--bce-loss",
    "--snapshot-every", "500",
    "--seed", "42",
]

print(f"V25 BCE Loss Training")
print(f"Data: {DATA_FILE}")
print(f"Command: {' '.join(CMD)}")
print()

subprocess.run(CMD, cwd=str(BASE))
