#!/usr/bin/env python3
"""Test V11 and V19 checkpoints with banned tokens at various temperatures."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/littlemachines')

import torch
from m2r.config import ModelConfig
from m2r.model.fast_simcot_model import FastSimCoTModel
from m2r.data.tokenizer import UnicodeTokenizer
from collections import Counter

def test_ckpt(ckpt_path, name, num_tokens=100):
    model = FastSimCoTModel(ModelConfig())
    state = torch.load(ckpt_path, map_location='cpu', weights_only=False)
    model.load_state_dict(state, strict=False)
    model.eval()
    model.banned_tokens = tuple(range(256, 16384))
    
    tokenizer = UnicodeTokenizer(vocab_size=16384)
    prompt = '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'
    token_list = tokenizer([prompt])['input_ids'][0]
    tokens = torch.tensor(token_list, dtype=torch.long)
    
    print(f'\n=== {name} ({ckpt_path.split("/")[-1][:40]}) ===')
    for temp in [0.0, 0.3, 0.5, 0.7, 1.0]:
        generated = []
        with torch.no_grad():
            for i in range(num_tokens):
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
        collapse_rate = c.most_common(1)[0][1] / len(generated)
        first_20 = [chr(t) if 32 <= t < 127 else f'\\x{t:02x}' for t in generated[:20]]
        print(f'  temp={temp:4.1f}: unique={len(c):3d}/{len(generated)} collapse={collapse_rate:.1%} first20={"".join(first_20)}')

# Test V11 and V19
v11 = '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/final/best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261024_1718_clean.pt'
v19_candidates = [
    '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__3966__20261025_0820_clean.pt',
]

test_ckpt(v11, 'V11')
for v in v19_candidates:
    try:
        test_ckpt(v, 'V19')
    except FileNotFoundError:
        print(f'V19 checkpoint not found: {v}')
