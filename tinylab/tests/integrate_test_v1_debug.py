#!/usr/bin/env python3
"""Debug v1 model loading and predictions."""
import sys
import pytest
sys.path.insert(0, '.')

import torch
from tinylab.infer import build_prompt, _pad_sequence, _get_swa_window
from tinylab.train import build_model
from tinylab.config import Config

ckpt_path = "checkpoints/best_v1__d256__6l256__lr0p0001__uni__1024__20261029_0432.pt"
ckpt = None
try:
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=True)
except FileNotFoundError:
    ckpt = None
if ckpt is None:
    pytest.skip("Checkpoint not found", allow_module_level=True)

# Check structure
print("Checkpoint keys:", list(ckpt.keys()))

# Try different load paths
for key in ['model_state', 'state_dict', 'model']:
    if key in ckpt:
        print(f"Found '{key}' with {len(ckpt[key])} keys")
        sample_keys = list(ckpt[key].keys())[:5]
        for k in sample_keys:
            if isinstance(ckpt[key][k], torch.Tensor):
                print(f"  {k}: {ckpt[key][k].shape}")
            else:
                print(f"  {k}: {type(ckpt[key][k])}")
        break

# Build model
config = Config()
object.__setattr__(config.model, "d_model", 256)
object.__setattr__(config.model, "n_layers", 6)
object.__setattr__(config.model, "vocab_size", 16384)
model = build_model(config, "v1")

# Load with model_state key
for key in ['model_state', 'state_dict', 'model']:
    if key in ckpt:
        model.load_state_dict(ckpt[key], strict=False)
        print(f"\nLoaded from '{key}'")
        break

model.eval()

# Check embedding matrix
print(f"\nEmbedding shape: {model.emb.shape}")
print(f"Embedding min: {model.emb.min().item():.4f}, max: {model.emb.max().item():.4f}")
print(f"Embedding std: {model.emb.std().item():.4f}")

# Check if the model has learned anything
# Compare with random initialization
print(f"\nRandom init std would be: {(16384**-0.5):.4f}")

# Build prompt and check output
prompt_ids = build_prompt("What is 15 + 27?", "unicode", None)
swa_window = _get_swa_window(model)
padded = _pad_sequence(prompt_ids, swa_window)

print(f"\nPrompt length: {prompt_ids.shape[1]}, padded: {padded.shape[1]}")

with torch.no_grad():
    # Check body output
    h = model.body(padded, None)
    print(f"Body output shape: {h.shape}")
    print(f"Body output min: {h.min().item():.4f}, max: {h.max().item():.4f}")
    print(f"Body output std: {h.std().item():.4f}")
    
    # Check logits
    logits = model.tied_logits(h)
    print(f"Logits shape: {logits.shape}")
    print(f"Logits min: {logits[0, -1, :].min().item():.4f}, max: {logits[0, -1, :].max().item():.4f}")
    
    # Check if any token has high probability
    probs = torch.softmax(logits[0, -1, :], dim=-1)
    top_probs, top_ids = torch.topk(probs, 10)
    print("\nTop 10 predictions:")
    for p, i in zip(top_probs, top_ids):
        print(f"  ID {i.item():5d} (prob={p.item():.6f})")
    
    # Check entropy
    entropy = -torch.sum(probs * torch.log(probs + 1e-10))
    print(f"\nEntropy: {entropy.item():.4f} bits (max for 16k vocab: {torch.log2(torch.tensor(16384)).item():.4f})")
    
    # Check if the model is predicting something specific
    byte_probs = probs[:256].sum().item()
    print(f"Probability mass on byte tokens (0-255): {byte_probs:.4f}")
