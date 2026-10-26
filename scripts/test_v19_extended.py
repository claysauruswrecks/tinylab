#!/usr/bin/env python3
"""Test V19 with longer prompts and higher temperature."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/littlemachines')

import torch
from m2r.config import ModelConfig
from m2r.model.fast_simcot_model import FastSimCoTModel
from m2r.data.tokenizer import UnicodeTokenizer
from collections import Counter

ckpt = '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261025_1829.pt'
model = FastSimCoTModel(ModelConfig())
state = torch.load(ckpt, map_location='cpu', weights_only=False)
state_dict = {k: v for k, v in state.items() 
              if not k.endswith('_mem_buf') and not k.endswith('_aux')}
model.load_state_dict(state_dict, strict=False)
model.eval()
model.banned_tokens = tuple(range(256, 16384))
tokenizer = UnicodeTokenizer(vocab_size=16384)

# Test with different prompts
prompts = [
    ('Simple math', '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'),
    ('Longer prompt', '\xf3\xb0\x80\x80\nWhat is 1 + 1?\n\nAnswer:\n\xf3\xb0\x80\x81'),
    ('No special tokens', '\xf3\xb0\x80\x80\nhello world\n\xf3\xb0\x80\x81'),
]

for name, prompt in prompts:
    print(f'\n=== {name} ===')
    token_list = tokenizer([prompt])['input_ids'][0]
    tokens = torch.tensor(token_list, dtype=torch.long)
    print(f'Prompt: {repr(prompt[:50])}')
    
    for temp in [0.7, 1.0, 1.5, 2.0]:
        generated = []
        with torch.no_grad():
            for i in range(200):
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
                probs = torch.softmax(logits / temp, dim=-1)
                next_tok = torch.multinomial(probs, 1).item()
                generated.append(next_tok)
        
        raw_bytes = bytes([t % 256 for t in generated])
        c = Counter(generated)
        unique_ascii = sum(1 for t in generated if 32 <= t < 127)
        first_50 = [chr(t) if 32 <= t < 127 else f'\\x{t:02x}' for t in generated[:50]]
        print(f'  temp={temp:4.1f}: ascii={unique_ascii:3d}/{len(generated)} collapse={c.most_common(1)[0][1]/len(generated):.0%} first50={"".join(first_50)}')
