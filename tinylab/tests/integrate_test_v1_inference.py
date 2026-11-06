#!/usr/bin/env python3
"""Test inference for v1 model with unicode tokenizer."""
import sys
import pytest
sys.path.insert(0, '.')

import torch
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.infer import build_prompt, generate, decode_generation
from tinylab.train import build_model
from tinylab.config import Config

# Load tokenizer
tokenizer = UnicodeTokenizer()

# Load checkpoint
ckpt_path = "checkpoints/best_v1__d256__6l256__lr0p0001__uni__1024__20261029_0432.pt"
ckpt = None
try:
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=True)
except FileNotFoundError:
    ckpt = None
if ckpt is None:
    pytest.skip("Checkpoint not found", allow_module_level=True)

# Build model via standard path
config = Config()
object.__setattr__(config.model, "d_model", 256)
object.__setattr__(config.model, "n_layers", 6)
object.__setattr__(config.model, "vocab_size", 16384)
model = build_model(config, "v1")

# Load weights
state_dict = ckpt.get("state_dict", ckpt)
model.load_state_dict(state_dict, strict=False)
model.eval()

print(f"Model loaded from {ckpt_path}")
print(f"Model dtype: {next(model.parameters()).dtype}")

# Test body output shape
test_out = model.body(torch.randint(0, 100, (1, 10)), None)
print(f"Body output shape: {test_out.shape}")

# Build prompt
prompt = "What is 15 + 27?"
prompt_ids = build_prompt(prompt, "unicode", tokenizer)
print(f"\nPrompt: {prompt}")
print(f"Prompt length: {prompt_ids.shape[1]} tokens")

# Generate with temperature for more diverse output
print("\n--- Generation (temperature=0.8) ---")
generated, tok_s = generate(
    model=model,
    prompt_ids=prompt_ids,
    tokenizer=tokenizer,
    tokenizer_type="unicode",
    max_new_tokens=64,
    temperature=0.8,
    top_p=0.95,
)

input_len = prompt_ids.shape[1]
output_text = decode_generation(generated, tokenizer, "unicode", input_len)
print(f"\nGenerated text:\n{output_text}")
print(f"\nSpeed: {tok_s:.1f} tok/s")
print(f"Total tokens: {generated.shape[1]}")
