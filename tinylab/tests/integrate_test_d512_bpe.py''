#!/usr/bin/env python
"""Test the latest d512 FastSimCoT checkpoint with BPE tokenizer."""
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

# Try loading the tokenizer
try:
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(cfg['data']['tokenizer'], trust_remote_code=True)
    print(f'Tokenizer loaded: {type(tok).__name__}')
    print(f'Vocab size: {tok.vocab_size}')
except Exception as e:
    print(f'Failed to load tokenizer: {e}')
    sys.exit(1)

from tinylab.config import Config
from tinylab.train import build_model
from tinylab.infer import generate
from tinylab.train.snapshot import ids_to_text_amx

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

# Build prompt with BPE tokenizer
text = '<|atom:m2rlab:v0:turn:user|>What is 2 + 2?<|atom:m2rlab:v0:turn:assistant|>'
enc = tok.encode(text)
prompt_ids = torch.tensor([enc], dtype=torch.long)
print(f'Prompt tokens: {len(enc)}')
print(f'Prompt IDs (first 20): {enc[:20]}')

with torch.no_grad():
    generated, tok_s = generate(model, prompt_ids, tok, 'bpe', max_new_tokens=64, temperature=0.7, top_p=0.95)

input_len = prompt_ids.shape[1]
full_text = ids_to_text_amx(generated[0], tok)
new_text = ids_to_text_amx(generated[0, input_len:], tok)

print(f'\n=== FULL OUTPUT ===')
print(full_text[:600])
print(f'\n=== NEW TOKENS ONLY ===')
print(new_text[:400])
print(f'\n=== SPEED ===')
print(f'{tok_s:.1f} tok/s')
