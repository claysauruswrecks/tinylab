#!/usr/bin/env python3
"""Test inference for v1 model - check if it generates ANY coherent text."""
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

state_dict = ckpt.get("state_dict", ckpt)
model.load_state_dict(state_dict, strict=False)
model.eval()

# Test 1: Greedy decode (should collapse to single token)
prompt = "What is 15 + 27?"
prompt_ids = build_prompt(prompt, "unicode", tokenizer)

print("=== Test 1: Greedy decode ===")
generated, tok_s = generate(model, prompt_ids, tokenizer, "unicode",
    max_new_tokens=64, temperature=0.0, top_p=1.0)
text = decode_generation(generated, tokenizer, "unicode", prompt_ids.shape[1])
print(f"Text: {text}")
print(f"Speed: {tok_s:.1f} tok/s")

# Test 2: High temperature (should be more diverse but noisy)
print("\n=== Test 2: Temperature 1.0 ===")
generated, tok_s = generate(model, prompt_ids, tokenizer, "unicode",
    max_new_tokens=64, temperature=1.0, top_p=1.0)
text = decode_generation(generated, tokenizer, "unicode", prompt_ids.shape[1])
print(f"Text: {text}")
print(f"Speed: {tok_s:.1f} tok/s")

# Test 3: Check top-5 predictions at first step
print("\n=== Test 3: Top-5 predictions at first step ===")
with torch.no_grad():
    h = model.body(prompt_ids, None)
    logits = model.tied_logits(h)
    probs = torch.softmax(logits[0, -1, :] / 0.8, dim=-1)
    top_probs, top_ids = torch.topk(probs, 10)
    for p, i in zip(top_probs, top_ids):
        print(f"  ID {i.item():5d} (prob={p.item():.4f})")

# Test 4: Check if the model produces meaningful logits at all
print("\n=== Test 4: Logit distribution ===")
print(f"  Min logit: {logits[0, -1, :].min().item():.4f}")
print(f"  Max logit: {logits[0, -1, :].max().item():.4f}")
print(f"  Mean logit: {logits[0, -1, :].mean().item():.4f}")
print(f"  Std logit: {logits[0, -1, :].std().item():.4f}")
print(f"  Non-finite logits: {(~torch.isfinite(logits[0, -1, :])).sum().item()}")
