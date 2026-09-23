#!/usr/bin/env python3
"""Download dataset slices for M2R benchmarking.

Usage:
    python scripts/download_data.py                # MathCAMPS (default)
    python scripts/download_data.py --dataset mathcamps
    python scripts/download_data.py --dataset littlecurriculum --split train
    python scripts/download_data.py --save-dir ../data
"""
import argparse
import os
import sys
from pathlib import Path


def download_mathcamps(save_dir: str | Path) -> None:
    """Download MathCAMPS dataset from HuggingFace.

    MathCAMPS: K-8 math word problems with gold answers, tied to Common Core standards.
    Used for: RL training, eval, verification
    Size: ~50MB
    """
    save_dir = Path(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    print("Downloading MathCAMPS dataset...")
    try:
        from datasets import load_dataset
        ds = load_dataset("mathcamps/mathcamps", split="train", streaming=True)
        # Save first 1000 examples as parquet
        items = []
        for i, item in enumerate(ds):
            if i >= 1000:
                break
            items.append(item)

        import pandas as pd
        df = pd.DataFrame(items)
        path = save_dir / "mathcamps_sample.parquet"
        df.to_parquet(path)
        print(f"Saved {len(items)} MathCAMPS examples to {path} ({path.stat().st_size:,} bytes)")
    except ImportError:
        print("datasets/pandas not installed — skip (needed: pip install datasets pandas)")
        return


def download_littlecurriculum(save_dir: str | Path, split: str = "train") -> None:
    """Download a small slice of LittleCurriculum-Chat from HuggingFace.

    LittleCurriculum-Chat: K-5 filtered pretrain corpus (~88B tokens total).
    This downloads only a small sample for benchmarking.
    Configs: "math" (79,543 samples), "general_knowledge" (484,787 samples).

    Args:
        save_dir: Directory to save data files
        split: Unused here — the "math" config is always used
    """
    save_dir = Path(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    print(f"Downloading LittleCurriculum-Chat (config=math, split={split})...")
    try:
        from datasets import load_dataset
        ds = load_dataset("littlelearner/LittleCurriculum-Chat", "math", streaming=True)
        items = []
        for i, item in enumerate(ds):
            if i >= 1000:
                break
            items.append(item)

        import pandas as pd
        df = pd.DataFrame(items)
        path = save_dir / "littlecurriculum_sample.parquet"
        df.to_parquet(path)
        print(f"Saved {len(items)} LittleCurriculum examples to {path} ({path.stat().st_size:,} bytes)")
    except ImportError:
        print("datasets/pandas not installed — skip (needed: pip install datasets pandas)")
        return


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download M2R dataset slices")
    parser.add_argument("--dataset", choices=["mathcamps", "littlecurriculum"],
                        default="mathcamps", help="Dataset to download")
    parser.add_argument("--split", default="train", help="Dataset split")
    parser.add_argument("--save-dir", default="data", help="Directory to save data files")
    args = parser.parse_args()

    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    if args.dataset == "mathcamps":
        download_mathcamps(save_dir)
    elif args.dataset == "littlecurriculum":
        download_littlecurriculum(save_dir, args.split)

    print("Done.")
