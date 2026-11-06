#!/usr/bin/env python3
"""Test the fixed generate() function with V11 checkpoint."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/tinylab')

import torch
from tinylab.infer import generate, build_prompt, decode_generation, load_tokenizer, _get_swa_window
from tinylab.config import Config
from tinylab.train import build_model

ckpt = '/Users/couchetard/openagent-workspace/private/tinylab/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261025_1829.pt'

# Build model
config = Config()
model = build_model(config, 'fastsimcot')
state = torch.load(ckpt, map_location='cpu', weights_only=False)
state_dict = {k: v for k, v in state.items()
              if not k.endswith('_mem_buf') and not k.endswith('_aux')}
model.load_state_dict(state_dict, strict=False)
model.banned_tokens = tuple(range(256, 16384))

# Build prompt
tokenizer, tokenizer_type = load_tokenizer('unicode')
prompt_text = '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'
prompt_ids = build_prompt(prompt_text, tokenizer_type, tokenizer)
print(f'Prompt: {repr(prompt_text)}')
print(f'Prompt tokens ({len(prompt_ids[0])}): {prompt_ids.tolist()}')

# Generate with greedy
print('\n=== Greedy (temp=0.0) ===')
gen, tok_s = generate(model, prompt_ids, tokenizer, tokenizer_type,
                      max_new_tokens=50, temperature=0.0,
                      banned_tokens=tuple(range(256, 16384)))
gen_text = decode_generation(gen, tokenizer, tokenizer_type, prompt_ids.shape[1])
print(f'Output: {repr(gen_text[:200])}')
print(f'Speed: {tok_s:.1f} tok/s')

# Generate with sampled
print('\n=== Sampled (temp=1.0) ===')
gen2, tok_s2 = generate(model, prompt_ids, tokenizer, tokenizer_type,
                        max_new_tokens=50, temperature=1.0,
                        banned_tokens=tuple(range(256, 16384)))
gen_text2 = decode_generation(gen2, tokenizer, tokenizer_type, prompt_ids.shape[1])
print(f'Output: {repr(gen_text2[:200])}')
print(f'Speed: {tok_s2:.1f} tok/s')

# Count unique tokens
from collections import Counter
gen_tokens = gen2[0].tolist()
prompt_tokens = prompt_ids[0].tolist()
gen_only = gen_tokens[len(prompt_tokens):]
c = Counter(gen_only)
print(f'\nGenerated {len(gen_only)} tokens, {len(c)} unique')
print(f'Top 10: {c.most_common(10)}')

# Check: are the logits changing between steps?
# If yes, the fix is working. If no, the model still sees the same last position.
print('\n=== Logit consistency check ===')
model.eval()
with torch.no_grad():
    # Step 1: prompt only
    seq1 = prompt_ids.clone()
    W = _get_swa_window(model)
    from tinylab.infer import _pad_sequence
    seq1_pad = _pad_sequence(seq1, W, int(prompt_ids[0, -1].item()))
    h1 = model.body(seq1_pad, None)
    l1 = model.tied_logits(h1)
    
    # Step 2: prompt + one generated token
    seq2 = torch.cat([prompt_ids, torch.tensor([[42]], dtype=torch.long)])
    seq2_pad = _pad_sequence(seq2, W, 42)
    h2 = model.body(seq2_pad, None)
    l2 = model.tied_logits(h2)
    
    # Step 3: prompt + two generated tokens
    seq3 = torch.cat([prompt_ids, torch.tensor([[42, 43]], dtype=torch.long)])
    seq3_pad = _pad_sequence(seq3, W, 43)
    h3 = model.body(seq3_pad, None)
    l3 = model.tied_logits(h3)

print(f'Logits identical at all steps? {torch.allclose(l1, l2) and torch.allclose(l2, l3)}')
print(f'Max diff (l1 vs l2): {(l1 - l2).abs().max().item():.6f}')
print(f'Max diff (l2 vs l3): {(l2 - l3).abs().max().item():.6f}')
