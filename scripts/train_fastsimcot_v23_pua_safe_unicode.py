#!/usr/bin/env python3
"""FastSimCoT V23 — Unicode tokenizer with PUA-safe banned tokens.

Reuses train_base for shared config.
"""

import subprocess, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from train_base import BASE, build_cmd

cmd = build_cmd(["--banned-tokens", "pua-safe"])
print(f"V23: {' '.join(cmd)}", file=sys.stderr)
subprocess.run(cmd, cwd=BASE)
