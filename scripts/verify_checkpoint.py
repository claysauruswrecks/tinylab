#!/usr/bin/env python3
"""Load a trained model checkpoint and verify it can be loaded without errors."""

from __future__ import annotations

import argparse
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--model", default="v0")
    parser.add_argument("--tokenizer-type", default="amx_bpe")
    args = parser.parse_args()

    print(f"Loading checkpoint: {args.checkpoint}")
    print(f"Model: {args.model}")
    print(f"Tokenizer: {args.tokenizer_type}")

    # Import and load model
    from pathlib import Path
    import torch

    ckpt_path = Path(args.checkpoint)
    if not ckpt_path.exists():
        print(f"ERROR: Checkpoint not found at {ckpt_path}")
        sys.exit(1)

    # Load state dict
    state_dict = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    print(f"Checkpoint keys: {list(state_dict.keys())[:10]}...")

    # Load model config
    from tinylab.models import Model
    from tinylab.models.model_kwargs import MODEL_KWARGS

    model_kwargs = MODEL_KWARGS.get(args.model, {})
    print(f"Model kwargs: {model_kwargs}")

    # Create model
    model = Model(**model_kwargs)
    model.load_state_dict(state_dict.get("model_state_dict", state_dict))
    model.eval()

    print(f"Model loaded successfully")
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
    print(f"Embedding dim: {model_kwargs.get('d_model', 'N/A')}")
    print(f"Layers: {model_kwargs.get('n_layers', 'N/A')}")

    # Quick forward pass
    import torch
    dummy_input = torch.randint(0, 16384, (1, 64))
    with torch.no_grad():
        output = model(dummy_input)
    print(f"Forward pass OK: input={dummy_input.shape} -> output={output.shape}")

    print("\nVERDICT: Model checkpoint loads and runs correctly")


if __name__ == "__main__":
    main()
