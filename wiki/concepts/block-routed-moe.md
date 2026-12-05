---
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

### Current Implementation (`tinylab/model/mor_router.py`)
- **Token-level routing**: one routing decision per token (not block-level yet)
- **Discrete depths**: argmax over n_levels heads → selects depth from DEPTHS[:n_levels]
- **Continuous scale**: sigmoid on extra head → scale factor in [0.0, 1.0]
- **Two routing modes**: "prefix" (mean of all previous hidden states) or "windowed" (sliding window of recent states)
- **Single head**: both depth and scale computed in one `head(x)` call

### AMX Paper's Block Routing (conceptual)
- **Block routing**: one routing decision per block (e.g., 1024 tokens)
- **Prefix routing**: route over prefix of sequence, not per-token
- Reduces number of expert GEMM dispatches vs. 128 tiny expert GEMMs per token

### Our Gap
We implement **token-level routing** (correct for MoRRouter paper) but have not yet implemented **block routing** (correct for AMX CPU throughput). These are orthogonal:
- Token-level: correct per MoRRouter paper (Bae et al., arXiv:2507.10524)
- Block-level: AMX innovation for CPU dispatch reduction
- Can be combined: token-level depth within block-level routing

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

## DeepSeekMoE: Shared Experts + Normalized Sigmoid Gating (arXiv:2505.10860)

DeepSeekMoE (used in DeepSeek-V2 and V3) has two distinguishing features with proven statistical benefits:

### 1. Shared Expert Strategy
- Experts are split into two sets: **shared** (always active, captures common knowledge) and **routed** (sparse, captures specialization)
- Theoretical proof: shared experts have **significantly faster convergence rates** than routed experts
- Shared experts reduce sample complexity — fewer training tokens needed to reach the same accuracy
- Empirical: DeepSeek-V2/V3 reach Vanilla SMoE final performance in 70-80% of training steps

### 2. Normalized Sigmoid Gating
- DeepSeek-V3 replaced softmax gating with **normalized sigmoid gating**
- Theoretical proof: convergence rates no longer depend on solving polynomial equations
- Provides faster convergence than softmax gating for routed experts
- More stable routing, better expert utilization

### Our Implementation Gap
Our current MoE uses:
- Only routed experts (no shared expert)
- Softmax gating (not normalized sigmoid)
- Block routing (one decision per 1024 tokens) — this is correct for CPU

### Recommended Upgrade Path
1. Add shared expert: always-active MLP branch alongside routed experts
2. Switch to normalized sigmoid gating: `alpha * sigmoid(gate_logits)` instead of `softmax(gate_logits)`
3. Keep block routing — it is optimal for CPU

## Related Small-MoE Literature
- [[cosmos-moe]] — Meta on-device MoE (200M / 1.4B active)
- DeepSeekMoE (DeepSeek-V2/V3) — shared experts + normalized sigmoid gating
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
