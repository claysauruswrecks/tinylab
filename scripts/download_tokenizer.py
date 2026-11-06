#!/usr/bin/env python3
"""Download the M2R tokenizer from HuggingFace Hub.

Saves to tinylab/tokenizer/tokenizer.model (HuggingFace format)
and tinylab/tokenizer/tokenizer.json (tokenizer.json from the repo).

Usage:
    python scripts/download_tokenizer.py
    python scripts/download_tokenizer.py --save-dir ../tinylab/tokenizer
"""

import argparse
from pathlib import Path

from huggingface_hub import hf_hub_download


def download_tokenizer(save_dir: str | Path = "tinylab/tokenizer") -> None:
    save_dir = Path(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    repo_id = "nvidia/NVIDIA-Nemotron-Nano-9B-v2"

    print(f"Downloading tokenizer from {repo_id}...")

    # Download tokenizer.model (the binary BPE model)
    tokenizer_model_path = hf_hub_download(
        repo_id=repo_id,
        filename="tokenizer.model",
        local_dir=save_dir,
    )
    print(f"Saved tokenizer.model to {save_dir / 'tokenizer.model'}")

    # Download tokenizer.json (the JSON config)
    tokenizer_json_path = hf_hub_download(
        repo_id=repo_id,
        filename="tokenizer.json",
        local_dir=save_dir,
    )
    print(f"Saved tokenizer.json to {save_dir / 'tokenizer.json'}")

    # Also download added_tokens.json and special_tokens_map.json if present
    for filename in [
        "added_tokens.json",
        "special_tokens_map.json",
        "tokenizer_config.json",
    ]:
        try:
            path = hf_hub_download(
                repo_id=repo_id,
                filename=filename,
                local_dir=save_dir,
            )
            print(f"Saved {filename} to {save_dir / filename}")
        except Exception:
            print(f"  {filename} not found in repo — skipping")

    print(f"Tokenizer downloaded to {save_dir.resolve()}")
    # Verify files
    for f in ["tokenizer.model", "tokenizer.json"]:
        fp = save_dir / f
        if fp.exists():
            print(f"  {f}: {fp.stat().st_size:,} bytes")
        else:
            print(f"  {f}: MISSING")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download M2R tokenizer")
    parser.add_argument("--save-dir", default="tinylab/tokenizer", help="Directory to save tokenizer files")
    args = parser.parse_args()
    download_tokenizer(args.save_dir)
