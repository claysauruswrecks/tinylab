#!/usr/bin/env python3
"""Test v1 inference with correct checkpoint loading."""
import sys
import pytest
sys.path.insert(0, '.')

import torch
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.infer import build_prompt, generate, decode_generation
from tinylab.train import build_model
from tinylab.config import Config

tokenizer = UnicodeTokenizer()
ckpt_path = "checkpoints/best_v1__d256__6l256__lr0p0001__uni__1024__20261029_0432.pt"
ckpt = None
try:
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=True)
except FileNotFoundError:
    ckpt = None
if ckpt is None:
    pytest.skip("Checkpoint not found", allow_module_level=True)

config = Config()
object.__setattr__(config.model, "d_model", 256)
object.__setattr__(config.model, "n_layers", 6)
object.__setattr__(config.model, "vocab_size", 16384)
model = build_model(config, "v1")

# Load from model_state key (correct key for this checkpoint)
state_dict = ckpt.get("model_state", ckpt.get("state_dict", ckpt))
model.load_state_dict(state_dict, strict=False)
model.eval()

# Test multiple prompts
prompts = [
    "What is 15 + 27?",
    "The answer is",
    "Calculate 100 divided by 4",
]

for prompt in prompts:
    prompt_ids = build_prompt(prompt, "unicode", tokenizer)
    print(f"\n=== Prompt: {prompt} ===")
    print(f"Prompt length: {prompt_ids.shape[1]} tokens")
    
    generated, tok_s = generate(model, prompt_ids, tokenizer, "unicode",
        max_new_tokens=64, temperature=0.7, top_p=0.9)
    text = decode_generation(generated, tokenizer, "unicode", prompt_ids.shape[1])
    print(f"Generated: {text[:200]}")
    print(f"Speed: {tok_s:.1f} tok/s")
