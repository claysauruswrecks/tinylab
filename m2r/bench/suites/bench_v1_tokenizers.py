"""Quick comparison of v1 BPE vs Unicode training runs.

Usage:
    python -m m2r.bench.suites.bench_v1_tokenizers --checkpoints-dir checkpoints
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

import torch


def load_checkpoint_metadata(path: Path) -> Optional[dict]:
    """Load checkpoint and extract metadata.

    Returns None if file doesn't exist or can't be loaded.
    """
    try:
        ckpt = torch.load(path, map_location="cpu", weights_only=False)
        config = ckpt.get("config", {})
        model_cfg = config.get("model", {}) if isinstance(config.get("model"), dict) else config
        train_cfg = config.get("train", {}) if isinstance(config.get("train"), dict) else {}

        return {
            "file": str(path),
            "step": ckpt.get("step", "?"),
            "best_val_loss": ckpt.get("best_val_loss", "?"),
            "d_model": model_cfg.get("d_model", "?"),
            "n_layers": config.get("n_layers", "?"),
            "vocab_size": model_cfg.get("vocab_size", "?"),
            "d_ff": model_cfg.get("d_ff", "?"),
            "dtype": train_cfg.get("dtype", "?"),
        }
    except Exception as e:
        print(f"Warning: could not load {path}: {e}")
        return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare v1 BPE vs Unicode checkpoints",
    )
    parser.add_argument(
        "--checkpoints-dir",
        type=str,
        default="checkpoints",
        help="Directory containing checkpoints",
    )
    args = parser.parse_args()

    ckpt_dir = Path(args.checkpoints_dir)
    checkpoints: dict[str, dict] = {}

    # Load best BPE checkpoint
    bpe_path = ckpt_dir / "best_v1.pt"
    if bpe_path.exists():
        checkpoints["v1-BPE"] = load_checkpoint_metadata(bpe_path)

    # Load best Unicode checkpoint
    unicode_path = ckpt_dir / "best_v1-unicode.pt"
    if unicode_path.exists():
        checkpoints["v1-Unicode"] = load_checkpoint_metadata(unicode_path)

    if not checkpoints:
        print("No checkpoints found. Run train_v1_comparison.sh first.")
        return

    # Print comparison table
    header = (
        f"{'Model':<15} {'Step':>8} {'Val Loss':>10} "
        f"{'Vocab':>8} {'d_ff':>6} {'d_model':>8} {'Layers':>6}"
    )
    print(header)
    print("-" * 65)
    for name, meta in checkpoints.items():
        if meta:
            print(
                f"{name:<15} {str(meta['step']):>8} {str(meta['best_val_loss']):>10} "
                f"{str(meta['vocab_size']):>8} {str(meta['d_ff']):>6} "
                f"{str(meta['d_model']):>8} {str(meta['n_layers']):>6}"
            )


if __name__ == "__main__":
    main()
