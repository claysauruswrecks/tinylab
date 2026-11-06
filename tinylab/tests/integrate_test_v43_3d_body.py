#!/usr/bin/env python
"""Test V43 inference with corrected 3D body()."""
import torch, os
import pytest
os.environ.setdefault('OMP_NUM_THREADS', '16')
from tinylab.config import Config
from tinylab.train import build_model
from tinylab.infer import build_prompt, generate, decode_generation, load_tokenizer

ckpt = None
try:
    ckpt = torch.load('checkpoints/best_fastsimcot__d512__6l512__lr0p0001__uni__1024__20261029_0343.pt', map_location='cpu', weights_only=True)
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

model = build_model(config, 'fastsimcot', n_layers=6, d_mem=512, sequence_loss=False, gru_sequence_loss=False)
model.load_state_dict(ckpt, strict=False)
model.eval()

tokenizer, tokenizer_type = load_tokenizer('unicode')
text = 'What is 2 + 2?'
prompt_ids = build_prompt(text, tokenizer_type, tokenizer)
print(f'Prompt IDs shape: {prompt_ids.shape}')
print(f'Prompt IDs: {prompt_ids}')

# Test body output shape
with torch.no_grad():
    body_out = model.body(prompt_ids, None)
    print(f'Body output shape: {body_out.shape}')

# Use tinylab.infer.generate
with torch.no_grad():
    generated, tok_s = generate(
        model,
        prompt_ids,
        tokenizer,
        tokenizer_type,
        max_new_tokens=32,
        temperature=0.7,
        top_p=0.95,
    )
    input_len = prompt_ids.shape[1]
    gen_text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
    print(f'Generated text: {repr(gen_text[:200])}')
    print(f'Speed: {tok_s:.1f} tok/s')
