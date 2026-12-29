---
source_url: https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/raw/main/training_config.yaml
ingested: 2026-12-28
kind: web-capture
note: verbatim repo file (code/config snippet)
sha256: 6cc810d103009d9ce2fe1a7a29c59171b0f6a1ea75714f390c875a0707db99f1
---
```yaml
model:
  d_model: 256
  n_layers: 6
  layer_types:
  - lin
  - swa
  - swa
  - lin
  - swa
  - lin
  q_heads: 2
  d_head: 32
  kv_heads: 1
  window: 256
  d_state: 32
  d_ff: 640
  vocab_size: 16384
  head_levels:
  - 16
  - 32
  - 32
  rms_eps: 1.0e-06
  rope_base: 10000.0
  n_experts: 0
  k_experts: 4
  d_ff_e: 0
  route_block: 1024
  moe_layers: []
  balance_coef: 0.01
  act: relu2
  route_stat: prefix
  gate: softmax
  gate_margin: false
  e_start: 0
  grow_by: 0.6
  router_noise: 0.0
  n_shared: 0
  freeze_moe_norm: false
  readout: tied
  logit_bias: none
data:
  mix: data/mix-v0-16k-qa-sft-v2.yaml
  sequence_length: 4096
optim:
  lr: 0.00015
  min_lr_ratio: 0.1
  warmup_steps: 2000
  weight_decay: 0.1
  decay_norms: false
  beta1: 0.9
  beta2: 0.95
  grad_clip: 1.0
train:
  tokens_per_step: 4096
  total_tokens: 250000000
  dtype: bfloat16
  compile: true
  seed: 0
  log_every: 50
  ckpt_every: 20000
  val_every: 4000
  val_tokens: 1048576
  loss: sampled
  full_positions: 4096
  full_chunk: 512
  n_negatives: 128
  negatives: unigram
  recluster_every: 500
  pool_every: 50
  n_random_negatives: 0
  pool_clusters: 32
  pool_size: 2048
  fit_head: false
  val_flat_tokens: 16384
  cache_limit_gb: 0.5
```
