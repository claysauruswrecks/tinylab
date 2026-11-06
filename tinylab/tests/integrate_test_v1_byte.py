#!/usr/bin/env python3
"""Test v1 model with correct byte encoding."""
import sys
import pytest
sys.path.insert(0, '.')

import torch
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.infer import build_prompt, generate, decode_generation, _pad_sequence, _get_swa_window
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

# Build prompt with correct byte encoding
prompt = "What is 15 + 27?"
prompt_ids = build_prompt(prompt, "unicode", tokenizer)
print(f"Prompt: {prompt}")
print(f"Prompt IDs (first 20): {prompt_ids[0, :20].tolist()}")
print(f"Prompt length: {prompt_ids.shape[1]} tokens")

# Check top predictions with padding
swa_window = _get_swa_window(model)
padded = _pad_sequence(prompt_ids, swa_window)
print(f"Padded length: {padded.shape[1]} tokens")

with torch.no_grad():
    h = model.body(padded, None)
    logits = model.tied_logits(h)
    # Use the last position of the original prompt (not padding)
    orig_last = prompt_ids.shape[1] - 1
    probs = torch.softmax(logits[0, orig_last, :] / 0.5, dim=-1)
    top_probs, top_ids = torch.topk(probs, 20)
    
    print("\nTop 20 predictions (at last prompt position):")
    byte_count = 0
    for p, i in zip(top_probs, top_ids):
        tid = i.item()
        if tid < 256:
            byte_count += 1
            try:
                char = bytes([tid]).decode('utf-8')
                display = repr(char)
            except:
                display = f"[{tid}]"
        else:
            display = f"[{tid}]"
        print(f"  ID {tid:5d} (prob={p.item():.4f}) -> {display}")
    
    print(f"\nByte tokens (< 256) in top-20: {byte_count}/20")
    
    # Check logit distribution
    print(f"\nLogit stats: min={logits[0, orig_last, :].min().item():.4f}, max={logits[0, orig_last, :].max().item():.4f}, "
          f"mean={logits[0, orig_last, :].mean().item():.4f}, std={logits[0, orig_last, :].std().item():.4f}")

# Generate
print("\n--- Generation (temperature=0.5) ---")
generated, tok_s = generate(model, prompt_ids, tokenizer, "unicode",
    max_new_tokens=64, temperature=0.5, top_p=0.95)
text = decode_generation(generated, tokenizer, "unicode", prompt_ids.shape[1])
print(f"Generated text:\n{text}")
print(f"Speed: {tok_s:.1f} tok/s")
