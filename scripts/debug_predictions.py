#!/usr/bin/env python3
"""Debug: Check what the model actually predicts vs what it generates."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/littlemachines')

import torch
from m2r.config import ModelConfig
from m2r.model.fast_simcot_model import FastSimCoTModel
from m2r.data.tokenizer import UnicodeTokenizer

ckpt = '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261025_1829.pt'
model = FastSimCoTModel(ModelConfig())
state = torch.load(ckpt, map_location='cpu', weights_only=False)
state_dict = {k: v for k, v in state.items() 
              if not k.endswith('_mem_buf') and not k.endswith('_aux')}
model.load_state_dict(state_dict, strict=False)
model.eval()
model.banned_tokens = tuple(range(256, 16384))
tokenizer = UnicodeTokenizer(vocab_size=16384)

# Test with a simple prompt
prompt = '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'
token_list = tokenizer([prompt])['input_ids'][0]
tokens = torch.tensor(token_list, dtype=torch.long)

# Check the top-5 logits for the first few generation steps
print("Top-5 logits for first 10 generation steps:")
with torch.no_grad():
    for step in range(10):
        seq = torch.cat([tokens, torch.tensor([], dtype=torch.long)], dim=0)
        # Pad to multiple of 128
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
        
        # Get top-5
        probs = torch.softmax(logits, dim=-1)
        top5_val, top5_idx = torch.topk(probs[0], 5)
        
        print(f'\nStep {step}:')
        for i, (val, idx) in enumerate(zip(top5_val, top5_idx)):
            ch = chr(idx.item()) if 32 <= idx.item() < 127 else f'\\x{idx.item():02x}'
            print(f'  {i}: token={idx.item():5d} ({ch}) prob={val.item():.4f}')

# Also check: what does the model predict for the training data?
print("\n\n=== Training data prediction test ===")
# Load a sample from the dataset
from m2r.data.dataset import TokenizedDataset
from m2r.data.tokenizer import UnicodeTokenizer

dataset = TokenizedDataset(
    '/Users/couchetard/openagent-workspace/private/littlemachines/data/littlelearner-chat/math.parquet',
    tokenizer_type='unicode',
    seq_len_cap=128,
)
sample = dataset[0]
idx = sample['input_ids'].unsqueeze(0)
mask = sample['attention_mask'].unsqueeze(0)
loss_mask = sample.get('loss_mask', torch.ones_like(sample['attention_mask'])).unsqueeze(0)

print(f'Input shape: {idx.shape}')
print(f'Input tokens (first 30): {idx[0, :30].tolist()}')

# Decode the target
with torch.no_grad():
    h = model.body(idx, mask)
    logits = model.tied_logits(h)
    pred = torch.argmax(logits, dim=-1).item()
    target = idx[0, -1].item()
    
    ch_pred = chr(pred) if 32 <= pred < 127 else f'\\x{pred:02x}'
    ch_target = chr(target) if 32 <= target < 127 else f'\\x{target:02x}'
    print(f'Predicted: token={pred} ({ch_pred})')
    print(f'Target:    token={target} ({ch_target})')
    print(f'Correct: {pred == target}')
    
    # Show top-5
    probs = torch.softmax(logits, dim=-1)
    top5_val, top5_idx = torch.topk(probs[0], 5)
    print(f'Top-5: {list(zip(top5_idx.tolist(), top5_val.tolist()))}')
