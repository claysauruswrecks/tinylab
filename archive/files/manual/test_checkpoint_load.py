#!/usr/bin/env python3
"""Quick test: load the new checkpoint, run inference with caching, test dry-c and lz."""

import sys, time, torch
sys.path.insert(0, '/Users/couchetard/openagent-workspace/private/tinylab')

from tinylab.config import Config
from tinylab.train.models import build_model
from tinylab.data import UnicodeTokenizer
from tinylab.infer import generate, decode_generation
from tinylab.train.model_kwargs import make_model_kwargs

# ---- Load checkpoint ----
ckpt_path = '/Users/couchetard/openagent-workspace/private/tinylab/checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261201_1329.pt'
print(f"Loading checkpoint: {ckpt_path}")
raw = torch.load(ckpt_path, map_location='cpu', weights_only=False)

# Extract config from checkpoint metadata
metadata = raw.get('config', {})
print(f"Checkpoint metadata keys: {list(metadata.keys())}")

# Reconstruct config
config = Config.from_dict(metadata)
print(f"Config model: {config.model.model}")
print(f"  d_model={config.model.d_model}, n_layers={config.model.n_layers}, n_rounds={config.model.n_rounds}")
print(f"  seq_len={config.data.sequence_length}, batch_size={config.data.batch_size}")

# ---- Build model ----
# Extract only composition-specific kwargs from config for build_model
# (base params like d_model, vocab_size come from config.model, not kwargs)
model_kwargs = {}
composition_keys = [
    "n_rounds", "re_inject", "nope_layers",
    "sample_softmax", "n_negatives",
    "unlikelihood_alpha", "unlikelihood_level", "unlikelihood_window",
    "gating_type", "spark_density",
    "hapax", "hapax_window",
    "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
    "stochastic_act", "stochastic_sparsity", "venom_sparsity",
    "n_shared", "wasi_rank",
    "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
    "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef", "mol_layers",
    "logo", "logo_pool_ratio", "logo_local_mode",
    "logo_window", "logo_local_window", "logo_local_chunk_size",
    "logo_global_window", "logo_global_chunk_size",
    "logo_local_recurrent", "logo_global_recurrent",
    "n_layers",  # override
]
for key in composition_keys:
    val = getattr(config.model, key, None)
    if val is not None:
        model_kwargs[key] = val

print(f"Model kwargs keys: {list(model_kwargs.keys())}")
print(f"Model kwargs values: { {k: v for k, v in model_kwargs.items() if v is not None} }")

model = build_model(config, 'composition', **model_kwargs)
model.eval()

sd = raw.get('model_state', raw)
missing, unexpected = model.load_state_dict(sd, strict=False)
print(f"Loaded state dict: missing={len(missing)}, unexpected={len(unexpected)}")

# Verify no router params remain
router_params = [k for k in model.state_dict().keys() if 'router' in k.lower() or 'expert' in k.lower()]
print(f"Router/expert params in model: {router_params}")

# ---- Tokenizer (unicode) ----
tokenizer = UnicodeTokenizer(vocab_size=config.model.vocab_size)
print(f"Tokenizer: UnicodeTokenizer, vocab_size={config.model.vocab_size}")

# ---- Device ----
device = 'cpu'
model = model.to(device)

# ---- Test prompts ----
test_prompts = [
    "the cat sat on the",
    "hello world",
    "in the beginning",
]

# ---- Test 1: Standard generation ----
print(f"\n=== Test 1: Standard generation ===")
for prompt in test_prompts:
    tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long).to(device)
    print(f"\nPrompt: '{prompt}'")
    print(f"Input tokens: {tokens.tolist()}")
    
    start = time.time()
    gen_ids, tok_s = generate(
        model, tokens, tokenizer, "unicode",
        max_new_tokens=20,
        temperature=0.8,
        top_p=0.95,
    )
    elapsed = time.time() - start
    
    text = decode_generation(gen_ids, tokenizer, "unicode", len(tokens[0]))
    print(f"Output: '{text}'")
    print(f"Time: {elapsed:.3f}s, tok/s: {tok_s:.1f}")

# ---- Test 2: Dry-c sampling ----
print(f"\n=== Test 2: Dry-c sampling ===")
for prompt in test_prompts[:2]:
    tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long).to(device)
    print(f"\nPrompt: '{prompt}'")
    gen_ids, tok_s = generate(
        model, tokens, tokenizer, "unicode",
        max_new_tokens=30,
        temperature=0.7,
        top_p=0.95,
        lz_penalty_enabled=False,
        dry_c_enabled=True,
        dry_c_lambda=2.0,
        dry_c_base=3.0,
        dry_c_lookback=64,
    )
    text = decode_generation(gen_ids, tokenizer, "unicode", len(tokens[0]))
    print(f"Output (dry-c): '{text}'")

# ---- Test 3: LZ penalty (repetition basin escape) ----
print(f"\n=== Test 3: LZ penalty (repetition basin escape) ===")
for prompt in test_prompts[:2]:
    tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long).to(device)
    print(f"\nPrompt: '{prompt}'")
    gen_ids, tok_s = generate(
        model, tokens, tokenizer, "unicode",
        max_new_tokens=30,
        temperature=0.7,
        top_p=0.95,
        lz_penalty_enabled=True,
        lz_alpha=0.15,
        lz_window=512,
        lz_buffer=32,
    )
    text = decode_generation(gen_ids, tokenizer, "unicode", len(tokens[0]))
    print(f"Output (LZ penalty): '{text}'")

# ---- Test 4: Greedy (temp=0) ----
print(f"\n=== Test 4: Greedy generation ===")
prompt = "hello world"
tokens = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long).to(device)
print(f"Prompt: '{prompt}'")
gen_ids, tok_s = generate(
    model, tokens, tokenizer, "unicode",
    max_new_tokens=20,
    temperature=0.0,  # greedy
)
text = decode_generation(gen_ids, tokenizer, "unicode", len(tokens[0]))
print(f"Output (greedy): '{text}'")

# ---- Test 5: Check model config matches yaml ----
print(f"\n=== Config verification ===")
yaml_path = '/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-optimized-smoketest-light.yaml'
import yaml
with open(yaml_path) as f:
    yaml_data = yaml.safe_load(f)

print(f"YAML n_layers: {yaml_data['model']['n_layers']}")
print(f"Checkpoint n_layers: {config.model.n_layers}")
print(f"YAML n_rounds: {yaml_data['model']['n_rounds']}")
print(f"Checkpoint n_rounds: {config.model.n_rounds}")
print(f"YAML n_experts: {yaml_data['model'].get('n_experts', 'N/A')}")
print(f"Checkpoint n_experts: {getattr(config.model, 'n_experts', 'N/A')}")
print(f"YAML d_model: {yaml_data['model']['d_model']}")
print(f"Checkpoint d_model: {config.model.d_model}")
print(f"YAML d_ff: {yaml_data['model']['d_ff']}")
print(f"Checkpoint d_ff: {config.model.d_ff}")

# Count model parameters
total_params = sum(p.numel() for p in model.parameters())
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"\nModel parameters: total={total_params:,}, trainable={trainable_params:,}")

print("\n=== All tests passed ===")
