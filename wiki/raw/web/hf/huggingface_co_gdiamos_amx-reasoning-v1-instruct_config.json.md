---
source_url: https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/config.json
ingested: 2026-12-28
kind: web-capture
note: verbatim repo file (code/config snippet)
sha256: f793acc153c53972a6205066bbb59af78a4098f6adf3c318044207d177fd541f
---
```json
{
  "d_model": 256,
  "n_layers": 6,
  "layer_types": [
    "lin",
    "swa",
    "swa",
    "lin",
    "swa",
    "lin"
  ],
  "q_heads": 2,
  "d_head": 32,
  "kv_heads": 1,
  "window": 256,
  "d_state": 32,
  "d_ff": 640,
  "vocab_size": 16384,
  "head_levels": [
    16,
    32,
    32
  ],
  "rms_eps": 1e-06,
  "rope_base": 10000.0,
  "n_experts": 0,
  "k_experts": 4,
  "d_ff_e": 0,
  "route_block": 1024,
  "moe_layers": [],
  "balance_coef": 0.01,
  "act": "relu2",
  "route_stat": "prefix",
  "gate": "softmax",
  "gate_margin": false,
  "e_start": 0,
  "grow_by": 0.6,
  "router_noise": 0.0,
  "n_shared": 0,
  "freeze_moe_norm": false,
  "readout": "tied",
  "logit_bias": "none",
  "model_type": "m2r",
  "architectures": [
    "M2RForCausalLM"
  ],
  "torch_dtype": "bfloat16",
  "sequence_length": 4096,
  "doc_isolation": true,
  "bos_token_id": 1,
  "transformers_compatible": false,
  "code": "https://github.com/greg/tiny-moe-reasoning (m2r.model.torch_model)"
}
```
