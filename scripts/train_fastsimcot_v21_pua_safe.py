#!/usr/bin/env python3
"""FastSimCoT V21 — PUA-safe banned tokens (preserve special token bytes).

This run uses PUA-safe banned tokens that preserve the private use area bytes
used for atomic special tokens. This tests if preserving PUA bytes during
training improves coherence compared to V20 (which banned all tokens > 255).

PUA special tokens use bytes: [128, 129, 130, 131, 132, 133, 134, 135, 136, 137,
138, 139, 140, 141, 142, 176, 243]. These are NOT banned.

Banned: all tokens 256-16383 EXCEPT the PUA bytes above.

Hypothesis: If the model needs PUA bytes to learn special token structure
(turn markers, reasoning blocks), then banning them during training will cause
the model to produce empty predictions (as seen in V20 inference).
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

print(f"V21: {' '.join(CMD)}", file=sys.stderr)
subprocess.run(CMD, cwd=BASE)
