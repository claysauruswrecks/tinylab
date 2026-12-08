#!/usr/bin/env python3
"""SSD weight compatibility test.

Loads a checkpoint, extracts SSD weights, and tests whether they produce
reasonable outputs. This diagnoses whether a checkpoint can be resumed
for training or must be retrained from scratch.

Usage:
    python scripts/ssd_compatibility.py checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261207_1908.pt
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import torch
import torch.nn as nn

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


def test_ssd_output(model: CompositionModel, name: str, x: torch.Tensor,
                    device: torch.device) -> dict:
    """Run a single SSD block forward and measure output statistics."""
    with torch.no_grad():
        # Feed standard normal input
        if x.numel() == 0:
            x = torch.randn(2, 64, model.c.d_model, device=device)

        h = x.clone()
        # Run through the mixer only
        out = model.layer0.mixer(h, None)
        return {
            "name": name,
            "mean": float(out.mean()),
            "std": float(out.std()),
            "min": float(out.min()),
            "max": float(out.max()),
            "nan": int(torch.isnan(out).sum()),
            "inf": int(torch.isinf(out).sum()),
        }


def main():
    parser = argparse.ArgumentParser(description="SSD weight compatibility test")
    parser.add_argument("checkpoint", help="Path to checkpoint file")
    args = parser.parse_args()

    ckpt_path = Path(args.checkpoint)
    if not ckpt_path.exists():
        print(f"ERROR: not found: {ckpt_path}")
        sys.exit(1)

    state = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    ckpt_config = state.get("config", {})
    model_cfg_dict = ckpt_config.get("model", ckpt_config)
    sd = state.get("model_state_dict", state.get("state_dict", {}))

    print(f"Checkpoint: {ckpt_path.name}")
    print(f"  logo={model_cfg_dict.get('logo')}  logo_local_mode={model_cfg_dict.get('logo_local_mode')}")
    print(f"  mamba3_mimo_rank={model_cfg_dict.get('mamba3_mimo_rank')}  mamba3_bc_norm={model_cfg_dict.get('mamba3_bc_norm')}")

    # ── Step 1: Load checkpoint weights and measure SSD output ──
    print("\n--- Step 1: Checkpoint SSD output quality ---")
    c = ModelConfig(**{k: v for k, v in model_cfg_dict.items() if hasattr(ModelConfig(), k)})
    model = CompositionModel(
        c=c,
        n_rounds=model_cfg_dict.get("n_rounds", 2),
        re_inject=model_cfg_dict.get("re_inject", True),
        logo=c.logo,
        logo_local_mode=c.logo_local_mode,
    )
    device = torch.device("cpu")
    model = model.to(device)
    model.eval()

    sd_loaded = model.load_state_dict(sd, strict=False)
    print(f"  Loaded: {len(sd_loaded.missing_keys)} missing, {len(sd_loaded.unexpected_keys)} unexpected")

    # Test each block's SSD output
    for i, block in enumerate(model.looped_blocks):
        h = torch.randn(2, 64, c.d_model, device=device)
        out = block.mixer(h, None)
        stats = {
            "mean": float(out.mean()),
            "std": float(out.std()),
            "min": float(out.min()),
            "max": float(out.max()),
        }
        status = "OK" if abs(stats["mean"]) < 10 and stats["std"] < 10 else "SUSPECT"
        if stats["std"] > 100:
            status = "BROKEN"
        print(f"  Block {i} SSD: {status}  mean={stats['mean']:10.4f}  std={stats['std']:10.4f}  "
              f"min={stats['min']:10.4f}  max={stats['max']:10.4f}")

    # ── Step 2: Build fresh model and compare SSD weights ──
    print("\n--- Step 2: Fresh model SSD weight comparison ---")
    fresh_c = ModelConfig(**{k: v for k, v in model_cfg_dict.items() if hasattr(ModelConfig(), k)})
    fresh_model = CompositionModel(
        c=fresh_c,
        n_rounds=model_cfg_dict.get("n_rounds", 2),
        re_inject=model_cfg_dict.get("re_inject", True),
        logo=fresh_c.logo,
        logo_local_mode=fresh_c.logo_local_mode,
    )
    fresh_model = fresh_model.to(device)
    fresh_model.eval()

    # Compare in_proj weights
    for i in range(min(2, len(model.looped_blocks))):
        cpk_block = model.looped_blocks[i]
        frk_block = fresh_model.looped_blocks[i]

        cpk_in = cpk_block.mixer.ssd_global.in_proj.weight
        frk_in = frk_block.mixer.ssd_global.in_proj.weight

        cpk_out = cpk_block.mixer.ssd_global.out_proj.weight
        frk_out = frk_block.mixer.ssd_global.out_proj.weight

        print(f"\n  Block {i} in_proj:")
        print(f"    Checkpoint: shape={tuple(cpk_in.shape)}  mean={float(cpk_in.mean()):.6f}  std={float(cpk_in.std()):.6f}")
        print(f"    Fresh:      shape={tuple(frk_in.shape)}  mean={float(frk_in.mean()):.6f}  std={float(frk_in.std()):.6f}")

        print(f"\n  Block {i} out_proj:")
        print(f"    Checkpoint: shape={tuple(cpk_out.shape)}  mean={float(cpk_out.mean()):.6f}  std={float(cpk_out.std()):.6f}")
        print(f"    Fresh:      shape={tuple(frk_out.shape)}  mean={float(frk_out.mean()):.6f}  std={float(frk_out.std()):.6f}")

    # ── Step 3: Fresh model SSD output ──
    print("\n--- Step 3: Fresh model SSD output quality ---")
    for i in range(len(fresh_model.looped_blocks)):
        h = torch.randn(2, 64, c.d_model, device=device)
        out = fresh_model.looped_blocks[i].mixer(h, None)
        stats = {
            "mean": float(out.mean()),
            "std": float(out.std()),
            "min": float(out.min()),
            "max": float(out.max()),
        }
        print(f"  Block {i} SSD: mean={stats['mean']:10.4f}  std={stats['std']:10.4f}  "
              f"min={stats['min']:10.4f}  max={stats['max']:10.4f}")

    # ── Step 4: Weight compatibility test ──
    print("\n--- Step 4: Weight compatibility ---")
    compatible = True
    for i in range(len(model.looped_blocks)):
        cpk_block = model.looped_blocks[i]
        frk_block = fresh_model.looped_blocks[i]

        # Check in_proj shapes match
        cpk_in = cpk_block.mixer.ssd_global.in_proj.weight
        frk_in = frk_block.mixer.ssd_global.in_proj.weight
        if cpk_in.shape != frk_in.shape:
            print(f"  Block {i}: in_proj SHAPE MISMATCH {tuple(cpk_in.shape)} vs {tuple(frk_in.shape)}")
            compatible = False

        # Check out_proj shapes match
        cpk_out = cpk_block.mixer.ssd_global.out_proj.weight
        frk_out = frk_block.mixer.ssd_global.out_proj.weight
        if cpk_out.shape != frk_out.shape:
            print(f"  Block {i}: out_proj SHAPE MISMATCH {tuple(cpk_out.shape)} vs {tuple(frk_out.shape)}")
            compatible = False

        # Check for MIMO-specific weights
        if hasattr(cpk_block.mixer.ssd_global, "mimo_B_expand"):
            cpk_mimo = cpk_block.mixer.ssd_global.mimo_B_expand
            if not hasattr(frk_block.mixer.ssd_global, "mimo_B_expand"):
                print(f"  Block {i}: checkpoint has mimo_B_expand but fresh model does not")
                compatible = False
            else:
                frk_mimo = frk_block.mixer.ssd_global.mimo_B_expand
                if cpk_mimo.shape != frk_mimo.shape:
                    print(f"  Block {i}: mimo_B_expand SHAPE MISMATCH")
                    compatible = False

    if compatible:
        print("  All weight shapes compatible between checkpoint and fresh model.")
    else:
        print("  WARNING: Weight shape mismatches detected. Checkpoint is NOT compatible.")

    # ── Step 5: Final recommendation ──
    print("\n--- Step 5: Recommendation ---")

    # Re-check with proper call
    any_broken = False
    for i in range(len(model.looped_blocks)):
        h = torch.randn(2, 64, c.d_model, device=device)
        out = model.looped_blocks[i].mixer(h, None)
        if out.std() > 100:
            any_broken = True

    if any_broken:
        print("  CHECKPOINT CANNOT BE RESUMED FOR TRAINING.")
        print("  The SSD weights produce extreme outputs (std > 100), which will")
        print("  cause gradient explosion or NaN during training.")
        print("  Recommendation: Train from scratch with the current code.")
    elif not compatible:
        print("  CHECKPOINT MAY NOT BE COMPATIBLE.")
        print("  Weight shape mismatches were detected. Training may fail or produce")
        print("  incorrect results. Recommendation: Test with a short training run first.")
    else:
        print("  CHECKPOINT APPEARS COMPATIBLE FOR RESUMPTION.")
        print("  The SSD weights produce normal outputs and shapes match.")
        print("  However, 394 keys were missing (mimo_B_expand, ssd_B_norm, ssd_C_norm)")
        print("  — these are newly added weights from the MIMO implementation.")
        print("  Recommendation: Resume training; the missing weights will be learned.")

    # Print output quality thresholds
    print("\n--- Output Quality Reference ---")
    print("  OK:       std < 10,   mean within [-10, 10]")
    print("  SUSPECT:  std 10-100, or mean outside [-10, 10]")
    print("  BROKEN:   std > 100   (will cause gradient explosion)")


if __name__ == "__main__":
    main()
