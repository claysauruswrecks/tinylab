#!/usr/bin/env python3
"""Compare V11, V19, V18, V16 with fixed generate()."""
import sys
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/littlemachines')

import torch
from m2r.infer import generate, build_prompt, decode_generation, load_tokenizer, _get_swa_window
from m2r.config import Config
from m2r.train import build_model
from collections import Counter

checkpoints = [
    ('V11 (banned>255)', '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261024_1718.pt'),
    ('V19 (pua-safe)', '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__3966__20261025_0820.pt'),
    ('V18 (orthogonal)', '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__4041__20261025_0510.pt'),
    ('V16 (xavier)', '/Users/couchetard/openagent-workspace/private/littlemachines/checkpoints/best_fastsimcot__d256__6l256__lr1e-05__uni__4120__20261024_2307.pt'),
]

tokenizer, tokenizer_type = load_tokenizer('unicode')
prompt_text = '\xf3\xb0\x80\x80\n2 + 2 =\n\xf3\xb0\x80\x81'
prompt_ids = build_prompt(prompt_text, tokenizer_type, tokenizer)
banned = tuple(range(256, 16384))

print(f'Prompt: {repr(prompt_text)}\n')

for name, ckpt_path in checkpoints:
    try:
        config = Config()
        model = build_model(config, 'fastsimcot')
        state = torch.load(ckpt_path, map_location='cpu', weights_only=False)
        state_dict = {k: v for k, v in state.items()
                      if not k.endswith('_mem_buf') and not k.endswith('_aux')}
        model.load_state_dict(state_dict, strict=False)
        model.banned_tokens = banned
        model.eval()
        
        # Generate with sampled (temp=1.0)
        gen, tok_s = generate(model, prompt_ids, tokenizer, tokenizer_type,
                              max_new_tokens=50, temperature=1.0,
                              banned_tokens=banned)
        
        gen_tokens = gen[0].tolist()
        prompt_len = prompt_ids.shape[1]
        gen_only = gen_tokens[prompt_len:]
        c = Counter(gen_only)
        unique = len(c)
        collapse_pct = round(100 * c.most_common(1)[0][1] / len(gen_only), 1) if gen_only else 0
        
        print(f'{name}:')
        print(f'  Unique: {unique}/{len(gen_only)}, Collapse: {collapse_pct}%')
        print(f'  Top 5: {c.most_common(5)}')
        print(f'  Speed: {tok_s:.1f} tok/s')
        print()
    except Exception as e:
        print(f'{name}: ERROR — {e}\n')
