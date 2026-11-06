#!/usr/bin/env python
"""Test d512 with patched body() that matches gru_sequence_loss training.

The body() method now processes ALL encoder states through the GRU
sequentially, exactly like _gru_sequence_loss does during training.
This should make inference consistent with training.
"""
import torch, os
import pytest
os.environ.setdefault('OMP_NUM_THREADS', '16')
from tinylab.config import Config
from tinylab.train import build_model
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.train.snapshot import ids_to_text_unicode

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
print(f'Prompt length: {prompt_ids.shape[1]} tokens')

# Test body() output
with torch.no_grad():
    body_out = model.body(prompt_ids, None)
    print(f'Body output shape: {body_out.shape}')
    logits = model.tied_logits(body_out)
    print(f'Logits shape: {logits.shape}')
    probs = torch.softmax(logits.squeeze(0), dim=-1)
    top5_vals, top5_ids = torch.topk(probs, 5)
    print(f'Top-5 predictions:')
    for i, (val, tid) in enumerate(zip(top5_vals, top5_ids)):
        print(f'  {i}: ID={tid} ({val:.4f})')
    
    # Now try autoregressive generation
    print(f'\n=== Autoregressive generation (16 tokens) ===')
    generated = prompt_ids.clone()
    for gen_step in range(16):
        with torch.no_grad():
            body_out = model.body(generated, None)
            logits = model.tied_logits(body_out)
            # Top-p sampling
            logits = logits.squeeze(0) / 0.7
            probs = torch.softmax(logits, dim=-1)
            sorted_probs, sorted_indices = torch.sort(probs, descending=True)
            cum_probs = torch.cumsum(sorted_probs, dim=-1)
            cutoff_idx = torch.searchsorted(cum_probs, 0.95, right=True)
            top_p_indices = sorted_indices[:cutoff_idx + 1]
            top_p_probs = probs[top_p_indices]
            top_p_probs = top_p_probs / top_p_probs.sum()
            next_token = torch.multinomial(top_p_probs, 1).unsqueeze(0)
            generated = torch.cat([generated, next_token], dim=1)
        
        if gen_step < 5 or gen_step % 4 == 0:
            print(f'Step {gen_step}: ID={next_token.item()}')
    
    input_len = prompt_ids.shape[1]
    full_text = ids_to_text_unicode(generated[0])
    new_text = ids_to_text_unicode(generated[0, input_len:])
    print(f'\n=== NEW TOKENS (first 200 chars) ===')
    print(repr(new_text[:200]))
