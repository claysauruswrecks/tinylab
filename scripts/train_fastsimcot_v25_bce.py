#!/usr/bin/env python3
"""FastSimCoT V25 — BCE loss with Unicode tokenizer.

Reuses train_base for shared config.
"""

import subprocess, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from train_base import BASE, build_cmd

cmd = build_cmd(["--bce-loss"])
print(f"V25: {' '.join(cmd)}", file=sys.stderr)
subprocess.run(cmd, cwd=BASE)
