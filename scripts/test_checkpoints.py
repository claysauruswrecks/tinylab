#!/usr/bin/env python3
"""Test multiple checkpoints with banned tokens."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/littlemachines')

import torch
from m2r.config import ModelConfig
from m2r.model.fast_simcot_model import FastSimCoTModel
from m2r.data.tokenizer import UnicodeTokenizer
from collections import Counter

def test_ckpt(ckpt_path, name, num_tokens=100):
    try:
        model = FastSimCoTModel(ModelConfig())
        state = torch.load(ckpt_path, map_location='cpu', weights_only=False)
        # Filter out training-only buffers
        state_dict = {k: v for k, v in state.items() 
                      if not k.endswith('_mem_buf') and not k.endswith('_aux')}
        model.load_state_dict(state_dict, strict=False)
        model.eval()
        model.banned_tokens = tuple(range(256, 16384))
        
        tokenizer = UnicodeTokenizer(vocab_size=16384)
        prompt = '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'
        token_list = tokenizer([prompt])['input_ids'][0]
        tokens = torch.tensor(token_list, dtype=torch.long)
        
        print(f'\n=== {name} ===')
        for temp in [0.0, 0.5, 1.0]:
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
            unique_ascii = sum(1 for t in generated if 32 <= t < 127)
            first_20 = [chr(t) if 32 <= t < 127 else f'\\x{t:02x}' for t in generated[:20]]
            print(f'  temp={temp:4.1f}: unique={len(c):3d}/{len(generated)} collapse={collapse_rate:.1%} ascii={unique_ascii:3d}/{len(generated)} first20={"".join(first_20)}')
    except Exception as e:
        print(f'\n=== {name} ERROR: {e} ===')

# Test the best checkpoints
checkpoints = [
    ('best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261024_1718.pt', 'V11 (banned>255)'),
    ('best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261025_1838.pt', 'V20 (latest)'),
    ('best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261025_1829.pt', 'V19 (pua-safe)'),
    ('best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261025_1809.pt', 'V18 (orthogonal)'),
    ('best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261025_1728.pt', 'V16 (xavier)'),
]

base = '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/'
for ckpt, name in checkpoints:
    test_ckpt(base + ckpt, name)
