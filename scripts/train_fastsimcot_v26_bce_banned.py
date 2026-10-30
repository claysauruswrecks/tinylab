#!/usr/bin/env python3
"""FastSimCoT V26 — BCE loss + PUA-safe banned tokens.

Reuses train_base for shared config.

Result: Model learned to output nothing (empty predictions).
BCE + banned together is too restrictive — model has no safe tokens.

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,
        banned_tokens="pua-safe",
        bce_loss=True,
    )
"""

import subprocess, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from train_base import BASE, build_cmd

cmd = build_cmd(banned_tokens="pua-safe", bce_loss=True)
print(f"V26: {' '.join(cmd)}", file=sys.stderr)
subprocess.run(cmd, cwd=BASE)
