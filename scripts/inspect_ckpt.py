#!/usr/bin/env python
"""Inspect a checkpoint file and print its config."""
import sys, torch

ckpt_path = sys.argv[1] if len(sys.argv) > 1 else "checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261201_2252.pt"
ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)

print(f"Checkpoint: {ckpt_path}")
print(f"Keys: {list(ckpt.keys())}")

if "config" in ckpt:
    c = ckpt["config"]
    # Walk through all config sections
    for section in ["model", "train", "optim", "data", "pipeline"]:
        if hasattr(c, section):
            obj = getattr(c, section)
            print(f"\n=== {section.upper()} CONFIG ===")
            for k in sorted(dir(obj)):
                if not k.startswith("_"):
                    v = getattr(obj, k)
                    if not callable(v):
                        print(f"  {k}: {v}")

if "training_state" in ckpt:
    ts = ckpt["training_state"]
    print(f"\n=== TRAINING STATE ===")
    for k, v in ts.items():
        print(f"  {k}: {v}")

# List top-level tensor keys
for sd_key in ["state_dict", "model_state"]:
    if sd_key in ckpt:
        sd = ckpt[sd_key]
        print(f"\n=== {sd_key.upper()} ({len(sd)} tensors) ===")
        mamba3_keys = [k for k in sd.keys() if "mamba3" in k.lower() or "ssd" in k.lower() or "norm" in k.lower()]
        print(f"SSD/Mamba-3 related keys ({len(mamba3_keys)}):")
        for k in sorted(mamba3_keys)[:40]:
            t = sd[k]
            if hasattr(t, "shape"):
                print(f"  {k}: {t.shape}")
            else:
                print(f"  {k}: {type(t)}")
        break
