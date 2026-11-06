#!/usr/bin/env python3
"""FastSimCoT V20 — Banned tokens (256-16383) properly wired through model builder.

Reuses train_base for shared config.

Previous runs (V11, V19) claimed to use banned tokens but the wiring was broken.

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,  # stream from HF
        banned_tokens="256-16383",
    )
"""

import subprocess, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from train_base import BASE, build_cmd

cmd = build_cmd(banned_tokens="256-16383")
print(f"V20: {' '.join(cmd)}", file=sys.stderr)
subprocess.run(cmd, cwd=BASE)
