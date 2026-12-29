---
source_url: https://huggingface.co/LiquidAI/LFM3-1.7B/raw/main/config.json
ingested: 2026-12-28
kind: web-capture
note: verbatim repo file (code/config snippet)
title: "config.json"
sha256: 8c6ae8b8f6d88c87cfb98cf4b5e34e943d0ee07e24215c4121b3159a46e1399d
---
```json
{
  "architectures": [
    "Lfm3ForCausalLM"
  ],
  "auto_map": {
    "AutoConfig": "configuration_lfm3.Lfm3Config",
    "AutoModel": "modeling_lfm3.Lfm3Model",
    "AutoModelForCausalLM": "modeling_lfm3.Lfm3ForCausalLM"
  },
  "bos_token_id": 124894,
  "conv_L_cache": 7,
  "conv_bias": false,
  "dtype": "bfloat16",
  "eos_token_id": 124900,
  "head_dim": 128,
  "hidden_size": 2048,
  "intermediate_size": 7680,
  "layer_types": [
    "conv",
    "conv",
    "full_attention",
    "conv",
    "sliding_attention",
    "conv",
    "full_attention",
    "conv",
    "sliding_attention",
    "conv",
    "full_attention",
    "conv",
    "sliding_attention",
    "conv",
    "full_attention",
    "conv",
    "sliding_attention",
    "conv",
    "full_attention",
    "conv",
    "sliding_attention",
    "conv",
    "full_attention",
    "conv"
  ],
  "max_position_embeddings": 262144,
  "model_type": "lfm3",
  "norm_eps": 1e-05,
  "num_attention_heads": 16,
  "num_hidden_layers": 24,
  "num_key_value_heads": 4,
  "pad_token_id": 124893,
  "rope_parameters": {
    "full_attention": {
      "partial_rotary_factor": 0.5,
      "rope_theta": 1000000.0,
      "rope_type": "default"
    },
    "sliding_attention": {
      "rope_theta": 10000,
      "rope_type": "default"
    }
  },
  "sliding_window": 256,
  "tie_word_embeddings": true,
  "transformers_version": "5.12.1",
  "use_cache": true,
  "use_sandwich_norm": true,
  "vocab_size": 128000
}
```
