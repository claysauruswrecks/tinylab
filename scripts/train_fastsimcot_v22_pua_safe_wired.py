#!/usr/bin/env python3
"""FastSimCoT V22 — PUA-safe banned tokens with proper wiring.

This run uses banned tokens (256-16383) with proper wiring through the
model builder and loss functions. All PUA special token bytes [128-142,
176, 243] are preserved because they are < 256.

Hypothesis: Training-time bans will prevent the model from learning to
output banned tokens, which should improve inference coherence compared
to inference-only bans (V11).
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

print(f"V22: {' '.join(CMD)}", file=sys.stderr)
subprocess.run(CMD, cwd=BASE)
