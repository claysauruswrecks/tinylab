#!/usr/bin/env python3
"""FastSimCoT V23 — Unicode tokenizer with PUA-safe banned tokens.

Reuses train_base for shared config.

To reproduce with Nemotron pretrain data:
    from scripts.train_base import build_cmd_hf
    cmd = build_cmd_hf(
        dataset_type="pretrain",
        data_file=None,
        tokenizer_type="unicode",
        banned_tokens="pua-safe",
    )
"""

import subprocess, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from train_base import BASE, build_cmd

cmd = build_cmd(tokenizer_type="unicode", banned_tokens="pua-safe")
print(f"V23: {' '.join(cmd)}", file=sys.stderr)
subprocess.run(cmd, cwd=BASE)
