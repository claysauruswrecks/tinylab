---
source_url: https://huggingface.co/WeiboAI/VibeThinker-3B/raw/main/config.json
ingested: 2026-12-28
kind: web-capture
note: verbatim repo file (code/config snippet)
title: "config.json"
sha256: 753ce309c0be4df3f3786239f1f66d135a08e98236f0e2bfa744b65f3246900f
---
```json
{
  "architectures": [
    "Qwen2ForCausalLM"
  ],
  "attention_dropout": 0.0,
  "bos_token_id": 151643,
  "eos_token_id": 151643,
  "hidden_act": "silu",
  "hidden_size": 2048,
  "initializer_range": 0.02,
  "intermediate_size": 11008,
  "max_position_embeddings": 131072,
  "max_window_layers": 36,
  "model_type": "qwen2",
  "num_attention_heads": 16,
  "num_hidden_layers": 36,
  "num_key_value_heads": 2,
  "rms_norm_eps": 1e-06,
  "rope_scaling": null,
  "rope_theta": 1000000.0,
  "sliding_window": 32768,
  "tie_word_embeddings": true,
  "torch_dtype": "bfloat16",
  "transformers_version": "4.51.3",
  "use_cache": false,
  "use_sliding_window": false,
  "vocab_size": 151936
}
```
