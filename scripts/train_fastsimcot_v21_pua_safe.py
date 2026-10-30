#!/usr/bin/env python3
"""FastSimCoT V21 — PUA-safe banned tokens (preserve special token bytes).

Reuses train_base for shared config.

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,
        banned_tokens="pua-safe",
    )
"""

import subprocess, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from train_base import BASE, build_cmd

cmd = build_cmd(banned_tokens="pua-safe")
print(f"V21: {' '.join(cmd)}", file=sys.stderr)
subprocess.run(cmd, cwd=BASE)
