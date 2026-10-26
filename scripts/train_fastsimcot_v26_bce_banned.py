#!/usr/bin/env python3
"""FastSimCoT V26 — BCE loss + PUA-safe banned tokens.

Reuses train_base for shared config.

Result: Model learned to output nothing (empty predictions).
BCE + banned together is too restrictive — model has no safe tokens.
"""

import subprocess, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from train_base import BASE, build_cmd

cmd = build_cmd(["--banned-tokens", "pua-safe", "--bce-loss"])
print(f"V26: {' '.join(cmd)}", file=sys.stderr)
subprocess.run(cmd, cwd=BASE)
