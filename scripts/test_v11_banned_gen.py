#!/usr/bin/env python3
"""Test V11 checkpoint with banned tokens applied."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/littlemachines')

import torch
from m2r.config import ModelConfig
from m2r.model.fast_simcot_model import FastSimCoTModel
from m2r.data.tokenizer import UnicodeTokenizer
from collections import Counter

ckpt = '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261024_1718.pt'

model = FastSimCoTModel(ModelConfig())
state = torch.load(ckpt, map_location='cpu', weights_only=False)
model.load_state_dict(state, strict=False)
model.eval()

# Apply banned tokens: all tokens > 255
model.banned_tokens = tuple(range(256, 16384))

tokenizer = UnicodeTokenizer(vocab_size=16384)

# Prompt: turn:user + "2 + 2 =" + turn:assistant
prompt = '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'
token_list = tokenizer([prompt])['input_ids'][0]
tokens = torch.tensor(token_list, dtype=torch.long)
print(f'Prompt tokens ({len(tokens)}): {tokens.tolist()}')

# Test greedy vs sampled
for temp, label in [(0.0, "greedy"), (1.0, "sampled")]:
    generated = []
    with torch.no_grad():
        for i in range(50):
            seq = torch.cat([tokens, torch.tensor(generated, dtype=torch.long)], dim=0)
            T = seq.shape[0]
            W = 128
            pad_needed = W - (T % W)
            if pad_needed < W:
                pad_seq = torch.cat([seq, torch.zeros(pad_needed, dtype=torch.long)])
            else:
                pad_seq = seq
            mask = torch.tril(torch.ones(len(pad_seq), len(pad_seq)))
            h = model.body(pad_seq.unsqueeze(0), mask)
            logits = model.tied_logits(h)
            if temp == 0.0:
                next_tok = torch.argmax(logits, dim=-1).item()
            else:
                probs = torch.softmax(logits / temp, dim=-1)
                next_tok = torch.multinomial(probs, 1).item()
            generated.append(next_tok)
    
    raw_bytes = bytes([t % 256 for t in generated])
    c = Counter(generated)
    print(f'\n{label} (temp={temp}):')
    print(f'  Tokens: {generated[:20]}...')
    print(f'  Bytes: {repr(raw_bytes[:50])}')
    print(f'  Unique: {len(c)}, Total: {len(generated)}')
    print(f'  Top 5: {c.most_common(5)}')
