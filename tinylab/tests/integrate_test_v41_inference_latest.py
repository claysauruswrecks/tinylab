#!/usr/bin/env python3
"""Test inference on the latest V41 hybrid checkpoint."""
import sys
import pytest
import os
sys.path.insert(0, os.path.dirname(__file__))

import torch
from tinylab.model.hybrid_model import HybridModel
from tinylab.config import ModelConfig
from tinylab.data.tokenizer import UnicodeTokenizer

# Use the latest checkpoint
checkpoint_path = "checkpoints/best_hybrid__d256__6l256__lr0p0001__uni__1024__20261029_0256.pt"

print(f"Loading checkpoint from {checkpoint_path}...")
checkpoint = None
try:
    checkpoint = torch.load(checkpoint_path, map_location="cpu")
except FileNotFoundError:
    checkpoint = None

if checkpoint is None:
    pytest.skip("Checkpoint not found", allow_module_level=True)

# Create model config
config = ModelConfig(
    vocab_size=16384,
    d_model=256,
    d_ff=512,
    n_layers=6,
    layer_types=("swa", "lin", "swa", "lin", "swa", "lin"),
)

# Create model
model = HybridModel(
    config,
    n_layers=6,
    n_gru=2,
    n_lin=2,
    n_swa=2,
    d_mem=64,
)

# Load weights
model.load_state_dict(checkpoint["model_state"])
model.eval()
model.to("cpu")

print("Model loaded successfully.")

# Create tokenizer
tokenizer = UnicodeTokenizer(vocab_size=16384)

# Test inference
prompt = "What is 2 + 2?"
print(f"\nPrompt: {prompt}")

# Tokenize
input_ids = tokenizer.encode(prompt)
input_tensor = torch.tensor([input_ids], dtype=torch.long)

# Generate
with torch.no_grad():
    output = model.generate(
        input_tensor,
        max_new_tokens=64,
        temperature=0.7,
        top_k=50,
    )

# Decode
output_ids = output[0].tolist()
# Convert token IDs back to bytes
output_text = ""
for token_id in output_ids:
    if token_id < 128:  # ASCII
        output_text += chr(token_id)
    elif token_id >= 128:  # UTF-8 byte
        # Try to decode as UTF-8 byte
        try:
            output_text += bytes([token_id]).decode("utf-8")
        except UnicodeDecodeError:
            output_text += f"[{token_id}]"

print(f"\nGenerated text:\n{output_text}")
