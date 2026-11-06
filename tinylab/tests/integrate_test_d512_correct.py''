#!/usr/bin/env python
"""Test the latest d512 FastSimCoT checkpoint with correct UnicodeTokenizer."""
import torch, os, sys
import pytest
os.environ.setdefault('OMP_NUM_THREADS', '16')

ckpt_path = 'checkpoints/best_fastsimcot__d512__6l512__lr0p0001__uni__1024__20261028_0749.pt'
ckpt = None
try:
    ckpt = torch.load(ckpt_path, map_location='cpu', weights_only=True)
except FileNotFoundError:
    ckpt = None
if ckpt is None:
    pytest.skip("Checkpoint not found", allow_module_level=True)
cfg = ckpt['config']
print(f'Trained vocab_size: {cfg["model"]["vocab_size"]}')
print(f'Trained tokenizer: {cfg["data"]["tokenizer"]}')

from tinylab.config import Config
from tinylab.train import build_model
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.train.snapshot import ids_to_text_unicode

config = Config()
object.__setattr__(config.data, 'sequence_length', 1024)
object.__setattr__(config.data, 'data_source', 'local')
object.__setattr__(config.data, 'data_file', '/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet')
object.__setattr__(config.model, 'd_model', 512)
object.__setattr__(config.model, 'n_layers', 6)
object.__setattr__(config.model, 'd_ff', 1024)
object.__setattr__(config.model, 'vocab_size', 16384)

model = build_model(config, 'fastsimcot', n_layers=6, d_mem=512, sequence_loss=False, gru_sequence_loss=True)
model.load_state_dict(ckpt, strict=False)
model.eval()

# Use correct tokenizer
tokenizer = UnicodeTokenizer(vocab_size=16384)
text = '<|atom:m2rlab:v0:turn:user|>What is 2 + 2?<|atom:m2rlab:v0:turn:assistant|>'
prompt_ids = torch.tensor([tokenizer.encode(text)], dtype=torch.long)
print(f'Prompt tokens: {len(tokenizer.encode(text))}')
print(f'Prompt IDs (first 20): {tokenizer.encode(text)[:20]}')

# Generate using the same loop as infer.py generate()
with torch.no_grad():
    generated = prompt_ids.clone()
    for _ in range(64):
        h = model.body(generated, None)
        if h.ndim == 3:
            logits = model.tied_logits(h)[:, -1, :]  # [1, V]
        else:
            logits = model.tied_logits(h)  # [1, V]
        # Sample with temperature
        logits = logits / 0.7
        probs = torch.softmax(logits, dim=-1)
        # Top-p sampling (squeeze to 1D first)
        last_logits = logits.squeeze(0)
        last_probs = torch.softmax(last_logits / 0.7, dim=-1)
        sorted_probs, sorted_indices = torch.sort(last_probs, descending=True)
        cum_probs = torch.cumsum(sorted_probs, dim=-1)
        cutoff_idx = torch.searchsorted(cum_probs, 0.95, right=True)
        top_p_indices = sorted_indices[:cutoff_idx + 1]
        top_p_probs = last_probs[top_p_indices]
        top_p_probs = top_p_probs / top_p_probs.sum()
        next_token = torch.multinomial(top_p_probs, 1).unsqueeze(0)
        generated = torch.cat([generated, next_token], dim=1)

input_len = prompt_ids.shape[1]
full_text = ids_to_text_unicode(generated[0])
new_text = ids_to_text_unicode(generated[0, input_len:])

print(f'\n=== FULL OUTPUT ===')
print(full_text[:600])
print(f'\n=== NEW TOKENS ONLY ===')
print(new_text[:400])

# Count token types
all_ids = generated[0].tolist()
ascii_ids = [i for i in all_ids if i < 128]
byte_ids = [i for i in all_ids if 128 <= i < 256]
pua_ids = [i for i in all_ids if 256 <= i < 16384]
print(f'\n=== TOKEN DISTRIBUTION ===')
print(f'Total: {len(all_ids)}')
print(f'ASCII (<128): {len(ascii_ids)} ({100*len(ascii_ids)/len(all_ids):.0f}%)')
print(f'Non-ASCII byte (128-255): {len(byte_ids)} ({100*len(byte_ids)/len(all_ids):.0f}%)')
print(f'Special (>=256): {len(pua_ids)} ({100*len(pua_ids)/len(all_ids):.0f}%)')
