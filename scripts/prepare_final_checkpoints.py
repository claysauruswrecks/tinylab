#!/usr/bin/env python3
"""Save final clean checkpoints for OSS release.

Strips training state from checkpoints, keeping only model weights.
Also records metadata (val_loss, throughput, tokens, etc.) alongside.

Usage:
    python scripts/prepare_final_checkpoints.py
"""

import json
import shutil
import sys
from pathlib import Path

import torch

CHECKPOINT_DIR = Path(__file__).parent.parent / "checkpoints"
OUTPUT_DIR = Path(__file__).parent.parent / "models"
METRICS_DIR = Path(__file__).parent.parent / "wandb-data"

EXPERIMENT_INFO = {
    "final_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261024_1718.pt": {
        "name": "fastsimcot-banned255",
        "description": "FastSimCoT with banned tokens >255. Prevents collapse to rare Unicode. Best val loss: 0.0635. Throughput: 253k tok/s.",
        "val_loss": 0.0635,
        "throughput": 253914,
        "tokens": 194969600,
        "steps": 11900,
        "init_scheme": "kaiming",
        "banned_tokens": "256-16383",
        "tokenizer": "unicode",
        "d_model": 256,
        "n_layers": 6,
        "window": 256,
        "activation": "relu2",
        "lr": 1e-5,
        "warmup": 2000,
        "seq_len_cap": 1024,
    },
    "final_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261025_1809.pt": {
        "name": "fastsimcot-pua-safe",
        "description": "FastSimCoT with PUA-safe banned tokens (preserves special token bytes 128-142, 176, 243). Xavier init. Best val loss: 0.0952. Throughput: 225k tok/s.",
        "val_loss": 0.0952,
        "throughput": 225488,
        "tokens": 194969600,
        "steps": 11900,
        "init_scheme": "xavier",
        "banned_tokens": "pua-safe",
        "tokenizer": "unicode",
        "d_model": 256,
        "n_layers": 6,
        "window": 256,
        "activation": "relu2",
        "lr": 1e-5,
        "warmup": 2000,
        "seq_len_cap": 1024,
    },
}


def save_clean_checkpoint(src_path: Path, info: dict) -> None:
    """Load a checkpoint, strip training state, save as clean model file."""
    print(f"\nProcessing: {src_path.name}")

    # Load checkpoint
    ckpt = torch.load(src_path, map_location="cpu", weights_only=True)
    state = ckpt.get("model_state", ckpt)

    # Strip buffer keys that are not in the model
    clean_state = {
        k: v for k, v in state.items()
        if not k.startswith("_mem") and not k.startswith("_aux")
    }

    # Save clean state dict
    model_filename = f"{info['name']}.pt"
    model_path = OUTPUT_DIR / model_filename
    torch.save(clean_state, model_path)
    print(f"  Saved clean model: {model_path} ({model_path.stat().st_size / 1e6:.1f} MB)")

    # Save metadata JSON
    meta = {
        "name": info["name"],
        "description": info["description"],
        "architecture": {
            "model_type": "fastsimcot",
            "d_model": info["d_model"],
            "n_layers": info["n_layers"],
            "window": info["window"],
            "activation": info["activation"],
            "tokenizer": info["tokenizer"],
            "vocab_size": 16384,
            "banned_tokens": info["banned_tokens"],
            "init_scheme": info["init_scheme"],
        },
        "training": {
            "val_loss": info["val_loss"],
            "throughput_tok_s": info["throughput"],
            "total_tokens": info["tokens"],
            "steps": info["steps"],
            "lr": info["lr"],
            "warmup_steps": info["warmup"],
            "seq_len_cap": info["seq_len_cap"],
        },
        "file": str(model_path),
        "source_checkpoint": str(src_path),
    }

    meta_path = OUTPUT_DIR / f"{info['name']}.json"
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"  Saved metadata: {meta_path}")


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    for ckpt_name, info in EXPERIMENT_INFO.items():
        src = CHECKPOINT_DIR / ckpt_name
        if not src.exists():
            print(f"SKIP: {src} not found")
            continue
        save_clean_checkpoint(src, info)

    # Also save a model index
    index = []
    for meta_path in sorted(OUTPUT_DIR.glob("*.json")):
        with open(meta_path) as f:
            meta = json.load(f)
        index.append(meta)

    index_path = OUTPUT_DIR / "models.json"
    with open(index_path, "w") as f:
        json.dump(index, f, indent=2)
    print(f"\nSaved model index: {index_path}")
    print(f"Total models: {len(index)}")
    for m in index:
        print(f"  {m['name']}: val_loss={m['training']['val_loss']}, "
              f"throughput={m['training']['throughput_tok_s']} tok/s")


if __name__ == "__main__":
    main()
