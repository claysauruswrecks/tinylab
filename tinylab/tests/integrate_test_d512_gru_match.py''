#!/usr/bin/env python
"""Test d512 model with proper GRU-sequence-matching inference.

The model was trained with _gru_sequence_loss which:
1. Encodes the full sequence once -> [B, T, d]
2. Feeds each encoder state to GRU sequentially
3. Uses GRU output to predict next token

For inference to work, we need to:
1. Encode the prompt -> [B, T_prompt, d]
2. Feed each encoder state to GRU sequentially (like training)
3. After processing all prompt tokens, use the final GRU state
4. For each new token: append to sequence, re-encode, feed new state to GRU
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

# Proper inference: encode full sequence, feed each state to GRU
with torch.no_grad():
    # Encode prompt
    doc = None
    x = model._emb[prompt_ids]  # [1, T, d]
    for block in model.blocks:
        x = block(x, None, doc)  # [1, T, d]
    
    T = x.shape[1]
    print(f'Encoded shape: {x.shape}')
    
    # Initialize GRU memory
    m = torch.zeros(1, model.d_mem, dtype=x.dtype, device=x.device)
    
    # Process each encoder state through GRU
    for t in range(T):
        h_t = x[:, t, :]  # [1, d]
        concat = torch.cat([h_t, m], dim=-1)
        z = torch.sigmoid(model.gru.gru_wz(concat))
        r = torch.sigmoid(model.gru.gru_wr(concat))
        n = torch.tanh(model.gru.gru_wn(concat))
        r_exp = r.repeat_interleave(model.c.d_model // model.d_mem, dim=-1)
        x_gated = h_t * r_exp
        n_gated = torch.tanh(model.gru.gru_wn(torch.cat([x_gated, m], dim=-1)))
        m = (1 - z) * m + z * n_gated
        h_out = model.gru.gru_wo(m)
        combined = torch.cat([h_out, m], dim=-1)
        h_read = model.readout(combined)
        h_read = h_read + h_t
        h_norm = model.nf(h_read)
        logits_t = h_read @ model._emb.t()  # [1, vocab]
    
    # After processing all prompt tokens, get the final GRU state
    print(f'Final GRU memory: {m.shape}')
    
    # Predict next token from final GRU state
    print(f'Top-5 predictions:')
    probs = torch.softmax(logits_t.squeeze(0), dim=-1)
    top5_vals, top5_ids = torch.topk(probs, 5)
    for i, (val, tid) in enumerate(zip(top5_vals, top5_ids)):
        print(f'  {i}: ID={tid} ({val:.4f})')
    
    # Now try autoregressive generation: append tokens and re-encode
    print(f'\n=== Autoregressive generation ===')
    generated = prompt_ids.clone()
    for gen_step in range(16):
        # Encode full sequence
        x = model._emb[generated]
        for block in model.blocks:
            x = block(x, None, doc)
        
        # Process through GRU
        T = x.shape[1]
        m = torch.zeros(1, model.d_mem, dtype=x.dtype, device=x.device)
        for t in range(T):
            h_t = x[:, t, :]
            concat = torch.cat([h_t, m], dim=-1)
            z = torch.sigmoid(model.gru.gru_wz(concat))
            r = torch.sigmoid(model.gru.gru_wr(concat))
            n = torch.tanh(model.gru.gru_wn(concat))
            r_exp = r.repeat_interleave(model.c.d_model // model.d_mem, dim=-1)
            x_gated = h_t * r_exp
            n_gated = torch.tanh(model.gru.gru_wn(torch.cat([x_gated, m], dim=-1)))
            m = (1 - z) * m + z * n_gated
            h_out = model.gru.gru_wo(m)
            combined = torch.cat([h_out, m], dim=-1)
            h_read = model.readout(combined)
            h_read = h_read + h_t
            h_norm = model.nf(h_read)
            logits_t = h_read @ model._emb.t()
        
        # Sample next token
        logits = logits_t.squeeze(0) / 0.7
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
    print(new_text[:200])
