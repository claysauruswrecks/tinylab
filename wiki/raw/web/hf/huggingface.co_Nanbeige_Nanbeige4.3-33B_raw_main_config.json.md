---
source_url: https://huggingface.co/Nanbeige/Nanbeige4.3-33B/raw/main/config.json
ingested: 2026-12-28
kind: web-capture
note: verbatim repo file (code/config snippet)
title: "config.json"
sha256: 29e79eca831543bcfe3ed87c1f268d69ae346a0cd680ca48a11e01664f8fa87b
---
```json
{
  "architectures": [
    "LlamaForCausalLM"
  ],
  "attention_bias": false,
  "attention_dropout": 0.0,
  "bos_token_id": 166100,
  "embd_pdrop": 0.0,
  "eos_token_id": 166101,
  "ffn_hidden_size": 22016,
  "head_dim": 128,
  "hidden_act": "silu",
  "hidden_size": 7168,
  "initializer_range": 0.02,
  "intermediate_size": 22016,
  "kv_channels": 128,
  "max_position_embeddings": 524288,
  "mlp_bias": false,
  "model_type": "llama",
  "num_attention_heads": 56,
  "num_hidden_layers": 52,
  "num_key_value_heads": 8,
  "num_query_groups": 8,
  "pad_token_id": 0,
  "pretraining_tp": 1,
  "resid_pdrop": 0.0,
  "rms_norm_eps": 1e-05,
  "rope_scaling": null,
  "rope_theta": 120000000,
  "rotary_base": 120000000,
  "seq_length": 524288,
  "tie_word_embeddings": false,
  "torch_dtype": "bfloat16",
  "transformers_version": "4.51.1",
  "use_cache": false,
  "vocab_size": 166912
}
```
