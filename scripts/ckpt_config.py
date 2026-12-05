#!/usr/bin/env python3
"""Quick config dump from the checkpoint."""
import sys, torch
from pathlib import Path

ckpt_path = Path(__file__).parent / "checkpoints" / "final_composition__d256__5l256__lr0p01__uni__131072__20261204_2346.pt"
ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)

print(f"Keys: {list(ckpt.keys())}")

c = ckpt.get("config")
print(f"\nConfig type: {type(c)}")
print(f"Config dir: {[x for x in dir(c) if not x.startswith('_')]}")

for section in ["model", "train", "optim", "data", "pipeline"]:
    if hasattr(c, section):
        obj = getattr(c, section)
        print(f"\n=== {section.upper()} ===")
        for k in sorted(dir(obj)):
            if not k.startswith("_"):
                v = getattr(obj, k)
                if not callable(v):
                    print(f"  {k}: {v}")
