#!/usr/bin/env python3
"""Test V11 checkpoint with a simple math prompt."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/littlemachines')

import torch
from m2r.config import ModelConfig
from m2r.model.fast_simcot_model import FastSimCoTModel
from m2r.data.tokenizer import UnicodeTokenizer

ckpt = '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261024_1718.pt'

model = FastSimCoTModel(ModelConfig())
state = torch.load(ckpt, map_location='cpu', weights_only=False)
model.load_state_dict(state, strict=False)
model.eval()

tokenizer = UnicodeTokenizer(vocab_size=16384)

# Prompt: turn:user + "2 + 2 =" + turn:assistant
prompt = '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'

tokens = torch.tensor(tokenizer([prompt])['input_ids'][0], dtype=torch.long)
print(f'Prompt tokens ({len(tokens)}): {tokens[:20].tolist()}')

with torch.no_grad():
    x = tokens.unsqueeze(0)
    T = x.shape[1]
    # Build causal mask
    mask = torch.tril(torch.ones(T, T))
    for i in range(30):
        h = model.body(x, mask)  # [1, T, d_model]
        h_last = h[:, -1:, :]     # [1, 1, d_model]
        logits = model.tied_logits(h_last.reshape(-1, h_last.shape[-1]))  # [1, vocab]
        probs = torch.softmax(logits / 1.5, dim=-1)
        next_tok = torch.multinomial(probs, 1)
        x = torch.cat([x, next_tok], dim=1)
        mask = torch.cat([mask, torch.ones(x.shape[1] - mask.shape[0], mask.shape[0])], dim=0)
        mask = torch.tril(mask)
        tok_id = int(next_tok.item())
        ch = chr(tok_id) if 32 <= tok_id < 127 else '?'
        print(f'Step {i}: token={tok_id} ({ch})', end=' ')
        if tok_id == 10:
            print()
        else:
            print(end='')
    print()
    # Decode full output using byte decoding
    raw_bytes = bytes([t % 256 for t in x[0].tolist()])
    print('Full decoded output:')
    print(repr(raw_bytes[:300]))
