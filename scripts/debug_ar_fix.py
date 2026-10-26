#!/usr/bin/env python3
"""Debug: Fix the autoregressive generation to not pad at the end."""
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

# Clear any existing memory buffer
if hasattr(model, '_mem_buf'):
    del model._mem_buf

prompt = '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'
token_list = tokenizer([prompt])['input_ids'][0]
tokens = torch.tensor(token_list, dtype=torch.long)

print(f'Prompt tokens ({len(tokens)}): {tokens.tolist()}')

# The key insight: we must NOT pad at the END of the sequence.
# Instead, we should build the sequence incrementally and only pad
# when the total length is not a multiple of 128.
# The padding should come AFTER the generated tokens.

# Better approach: generate in chunks of 128 (the SWA window size)
# Or: don't pad at all — just pass the exact sequence length

# Actually, the issue is that encode() processes the full sequence including
# padding zeros. The last position is always a zero, so the GRU always
# sees the same "last token" (zero-padded). This means the GRU never
# updates meaningfully.

# Fix: Don't pad. Just pass the exact sequence.
# The SWA blocks require T % 128 == 0, so we need to handle this differently.

# Alternative: pad with the LAST valid token (not zeros)
# This way the "last position" is always a real token

generated = []
with torch.no_grad():
    for step in range(50):
        seq = torch.cat([tokens, torch.tensor(generated, dtype=torch.long)], dim=0)
        T = seq.shape[0]
        W = 128
        
        # Pad at the END with the last generated token (not zeros)
        # This ensures the "last position" is always a real token
        pad_needed = W - (T % W)
        if pad_needed < W and pad_needed > 0:
            last_tok = seq[-1] if len(generated) > 0 else tokens[-1]
            pad_seq = torch.cat([seq, torch.full((pad_needed,), last_tok.item(), dtype=torch.long)])
        else:
            pad_seq = seq
        
        mask = torch.tril(torch.ones(len(pad_seq), len(pad_seq)))
        h = model.body(pad_seq.unsqueeze(0), mask)
        logits = model.tied_logits(h)
        probs = torch.softmax(logits / 1.0, dim=-1)
        next_tok = torch.multinomial(probs, 1).item()
        generated.append(next_tok)
        
        ch = chr(next_tok) if 32 <= next_tok < 127 else f'\\x{next_tok:02x}'
        print(f'Step {step}: token={next_tok} ({ch})')

raw_bytes = bytes([t % 256 for t in generated])
c = Counter(generated)
print(f'\nGenerated {len(generated)} tokens')
print(f'Unique: {len(c)}')
print(f'Top 10: {c.most_common(10)}')
print(f'First 50 bytes: {repr(raw_bytes[:50])}')

# Check if logits change between steps
print('\n=== Logit consistency check ===')
# Reset
if hasattr(model, '_mem_buf'):
    del model._mem_buf

seq1 = tokens
mask1 = torch.tril(torch.ones(len(seq1), len(seq1)))
h1 = model.body(seq1.unsqueeze(0), mask1)
logits1 = model.tied_logits(h1)

seq2 = torch.cat([tokens, torch.tensor([42, 43, 44], dtype=torch.long)])
mask2 = torch.tril(torch.ones(len(seq2), len(seq2)))
h2 = model.body(seq2.unsqueeze(0), mask2)
logits2 = model.tied_logits(h2)

print(f'Logits same after adding 3 tokens? {torch.allclose(logits1, logits2)}')
print(f'Max diff: {(logits1 - logits2).abs().max().item():.6f}')
