#!/usr/bin/env python3
"""Test FastSimCoT checkpoint for coherent output."""
import sys
import pytest
sys.path.insert(0, '.')

import torch
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.infer import build_prompt, generate, decode_generation
from tinylab.train.models import build_model
from tinylab.config import Config

# Load config from checkpoint
ckpt = None
try:
    ckpt = torch.load("checkpoints/best_fastsimcot__d256__6l256__lr0p0001__uni__1024__20261026_1438.pt", weights_only=False)
except FileNotFoundError:
    ckpt = None
if ckpt is None:
    pytest.skip("Checkpoint not found", allow_module_level=True)
config = Config(**ckpt["config"])

# Build model
model = build_model(config, "fastsimcot")
model.load_state_dict(ckpt["model_state"], strict=False)
model.eval()

tokenizer = UnicodeTokenizer()

# Test generation
prompt = "What is 2 + 2?"
prompt_ids = build_prompt(prompt, "unicode", tokenizer)
print(f"\n[PROMPT: {prompt}]")
print(f"[PROMPT_IDS shape: {prompt_ids.shape}]")

generated, tok_s = generate(
    model,
    prompt_ids,
    tokenizer,
    "unicode",
    max_new_tokens=64,
    temperature=0.0,  # greedy
)

# Decode
input_len = prompt_ids.shape[1]
text = decode_generation(generated, tokenizer, "unicode", input_len)
print(f"\n[GENERATED]: {text}")
print(f"[tok/s]: {tok_s:.1f}")
