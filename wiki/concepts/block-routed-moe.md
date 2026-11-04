---
title: Block-Routed Mixture of Experts
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [moe, architecture, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: medium
state: draft
---

# Block-Routed Mixture of Experts

## Overview
An MoE routing scheme designed for CPU deployment. Instead of token-wise top-k routing (GPU-batch friendly, CPU-dispatch hostile), uses block routing + prefix routing to amortize routing decisions.

## How It Works
- **Block routing:** one routing decision per block (e.g., 1024 tokens)
- **Prefix routing:** route over prefix of sequence, not per-token
- Reduces number of expert GEMM dispatches vs. 128 tiny expert GEMMs per token

## Config from [[amx-reasoning-v1-instruct]]
```
n_experts=128  (not set in this ckpt; described in thread/paper)
route_block: 1024
gate: softmax
balance_coef: 0.01
route_stat: prefix
grow_by: 0.6
e_start: 0
```

## Why Block Route on CPU?
- Compare to token-wise top-k MoE (Mixtral, DeepSeek) — GPU-batch friendly, CPU-dispatch hostile
- One routing decision per 1024 tokens = massive dispatch savings
- Expert affinity keeps experts sticky per block

## Related Small-MoE Literature
- [[cosmos-moe]] — Meta on-device MoE (200M / 1.4B active)
- DeepSeek-style expert grouping
- MoX routing on direct-connect

## Note
The shipped instruct checkpoint (`amx-reasoning-v1-instruct`) is dense, not MoE. The MoE variant exists in pretrain experiments described in the blog post/paper but weights not published. Publishing the MoE pretrain checkpoint is listed as a high-value next experiment.

## MoE Collapse Failure (from blog post)
The 128-expert MoE pretrain collapsed into one function — 0% residual stream contribution despite plausible loss curve. RMSNorm participation ratio = 1.0/384 for every MoE layer. Router input was constant, all experts saw same rank-one input.

**Permutation ablation**: randomly reassign experts, watch loss not move (std = 0.0000). Catches collapse in minutes. Would have caught on day one. Loss curve would not have.

**Root cause**: budget problem. Each expert gets Nk/E tokens. At E=128 needed 2.07B tokens, got 259M. Rule: E <= Nk/(tau*Pe) where tau ~ 502. E = k^2 trains each param as well as dense model.

## See Also
- [[m2r-architecture]] — the model family
- [[cpu-native-training]] — where this is deployed
- [[l2-resident]] — why MoE routing matters on CPU
