#!/usr/bin/env python
"""Quick test of d512 model body output and top-1 predictions."""
import torch, os
import pytest
os.environ.setdefault('OMP_NUM_THREADS', '16')
from tinylab.config import Config
from tinylab.train import build_model
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA

ckpt = None
try:
    ckpt = torch.load('checkpoints/best_fastsimcot__d512__6l512__lr0p0001__uni__1024__20261028_0749.pt', map_location='cpu', weights_only=True)
except FileNotFoundError:
    ckpt = None
if ckpt is None:
    pytest.skip("Checkpoint not found", allow_module_level=True)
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

tokenizer = UnicodeTokenizer(vocab_size=16384)
text = '<|atom:m2rlab:v0:turn:user|>What is 2 + 2?<|atom:m2rlab:v0:turn:assistant|>'
prompt_ids = torch.tensor([tokenizer.encode(text)], dtype=torch.long)

with torch.no_grad():
    body_out = model.body(prompt_ids, None)
    print(f'body() output shape: {body_out.shape}')
    
    if body_out.ndim == 3:
        logits = model.tied_logits(body_out[:, -1, :])
        print(f'tied_logits(last) shape: {logits.shape}')
    else:
        logits = model.tied_logits(body_out)
        print(f'tied_logits shape: {logits.shape}')
    
    pred = logits.argmax(dim=-1)
    print(f'Top prediction at last pos: {pred}')
    
    # Check top-5 predictions at last position
    probs = torch.softmax(logits.squeeze(0), dim=-1)
    top5_vals, top5_ids = torch.topk(probs, 5)
    print(f'Top-5 predictions at last position:')
    for i, (val, tid) in enumerate(zip(top5_vals, top5_ids)):
        print(f'  {i}: ID={tid} ({val:.4f})')
    
    # Check what PUA tokens look like
    print(f'\nPUA special tokens (first 5):')
    for name, pua in list(SPECIAL_TOKEN_PUA.items())[:5]:
        print(f'  {name}: PUA={pua} (0x{pua:05x})')
    
    # Check if any top-5 IDs match PUA values
    pua_values = set(SPECIAL_TOKEN_PUA.values())
    for tid in top5_ids.tolist():
        if tid in pua_values:
            print(f'\n  WARNING: ID {tid} is a PUA special token!')
            # Find which one
            for name, pua in SPECIAL_TOKEN_PUA.items():
                if pua == tid:
                    print(f'    -> {name}')
