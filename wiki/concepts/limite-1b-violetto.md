---
title: Limite 1B-Violetto — Sample-Efficient Math Reasoning Transformer
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [math-reasoning, sample-efficiency, nor-muon, exclusive-self-attention, mudd, hybrid-attention, partial-rope, dpso, checkpoint-souping]
sources: [raw/articles/limite-1b-violetto.md]
related: [exclusive-self-attention, mudd-former, nor-muon, hybrid-attention, partial-rope, checkpoint-souping, modded-nanogpt, fp8-training, swiglu-mlp]
state: current
---
---
# Limite 1B-Violetto — Sample-Efficient Math Reasoning Transformer

Limite 1B-Violetto is a 1B-parameter dense decoder-only Transformer released by Paradigma (October 2026) under Apache 2.0. Targets high sample-efficiency mathematical reasoning: pretrained from scratch on 237B math-centric tokens, reaching 94.01% on AIME 2026 and 74.25% on BeyondAIME at 1.71 × 10²¹ FLOPs (pretraining + distillation + SFT; RL excluded).

Intentionally only lightly instruction-tuned for single-turn mathematical solving and as a fast parallel component inside larger systems, not as a general assistant. Uses NorMuon (orthogonalized momentum + neuron-wise normalization) for pretraining and DPO preference tuning in post-training.

## Architecture

48-layer RMS-pre-norm Transformer, hidden size d = 1280, tied embeddings. Repeating block pattern: **3 local-attention layers + 1 global-attention layer** (12 repetitions).

### Exclusive Self-Attention (XSA)

Orthogonalizes the attention output against the self-value vector:

z_i = y_i - (y_i^⊤ v_i / ||v_i||²) v_i

Forces the residual stream to carry self-information and the attention path to carry only orthogonal context. Near-zero cost; gains grow with sequence length. Compatible with fused attention kernels.

### Attention layers

| Type | Window | PE | Heads |
|---|---|---|---|
| Local | 1024 sliding | Partial RoPE (base 1024) | Gated GQA (10Q, 2KV) |
| Global | Full context | NoPe | Gated GQA (10Q, 2KV) |

### Other components

- **Gated value embeddings** every third layer (ℓ ≡ 1 mod 3)
- **MLP:** SwiGLU, no bias, no activation clamping
- **MUDD-style residual mixers** at layers ℓ ∈ {24, 47}: dynamically mix initial embedding, midpoint state, and current input
- **Logits soft-capped:** z̃ = 23 · σ((z + 5) / 7.5)
- **Context:** 8192 tokens pretraining → 131072 post-training

## Optimizer: NorMuon + AdamW split

**NorMuon** (Li et al., arXiv:2510.05491, ICML 2026 Spotlight): Muon's momentum orthogonalization (Newton–Schulz / Polar Express) + neuron-wise (row-wise) second-moment normalization. Balanced update norms across neurons while preserving spectral conditioning benefit. ~21.7% fewer steps than AdamW, ~11% better than plain Muon on 1.1B pretraining.

**AdamW** for remaining parameters (embeddings, head, gains/biases, selected layers). Cautious weight decay and Nesterov momentum. Peak LR: NorMuon ~0.018, Adam groups lower.

**Training:** ~524k token batch, ~449k steps on 6 nodes of 8×H100.

## Data

237B tokens: ~46% QA (problem-solution), 19% synthetic math documents, 35% filtered web. LLM-verified, lexically and semantically decontaminated, knowledge cutoff ~late 2025. Architecture and data recipe co-designed for sample efficiency; base model already scores competitively under few-shot prompting.

## Post-Training Pipeline

1. **Knowledge distillation** on ~5.5M solutions (~26B tokens) from larger teacher (VibeThinker-3B)
2. **Offline DPO** (~140 updates, β=5, length-normalized reward)
3. **Targeted SFT mixtures** with checkpoint souping (uniform averaging improves stability and diversity)
4. **Three RL stages** using DPPO-style updates (interleaved with SFT):
   - Early stages: GRPO-like with off-policy updates
   - Final stage: trained value model / critic, GAE (γ=1, λ scaled by length), context extension 65k→131k
   - Double-buffering overlaps rollout generation and training

Synthetic data combines procedural generators and LLM-based problem formulation (Qwen-class models), with verified gold answers. Post-training gains depend on complementary synthetic sources rather than any single method.

## Evaluation

| Benchmark | Score |
|---|---|
| AIME 2026 | 94.01 |
| HMMT Feb 2026 | 83.62 |
| APEX Shortlist | 50.80 |
| BeyondAIME | 74.25 |
| ArXivMath (May 2026) | 25.08 |

Near or above models 2–30× larger on newest contest sets at 1.71 × 10²¹ FLOPs (6ND estimate excluding RL).

**Sampling:** Temperature 0.6, top_p 0.95.

**Scope drift:** Model can re-interpret non-math prompts as mathematical tasks. Not intended for multi-turn chat or general instruction following.

## Key architectural ingredients (composable)

- **MUDDFormer** (Xiao et al., ICML 2025): multiway dynamic dense connections, ~0.23% extra params
- **Exclusive Self-Attention** (Zhai, Apple 2026): orthogonalization to self-value
- **Hybrid local-global attention** with Partial RoPE / NoPe
- **Gated attention, QK-norm, value embeddings, SwiGLU**: standard modern components from modded-nanogpt speedrun lineage
- **NorMuon**: orthogonalized momentum + neuron-wise normalization
- **Logits soft-capping**: 23 · σ((z + 5) / 7.5)

## Implementation notes

1. Start from MUDDFormer and NorMuon codebases + XSA two-line orthogonalization
2. Match 3+1 local/global schedule and selective MUDD insertion at ℓ ∈ {24, 47}
3. Optimizer split: NorMuon on matrix weights, AdamW elsewhere; Polar Express orthogonalization
4. Post-training: distillation → DPO → SFT souping → multi-stage RL with progressive context
5. Intended use: single-turn math prompts, high throughput, specialist not chat model
6. Serving: vLLM plugin; SDPA + StaticCache supported; some FA2 + StaticCache combinations rejected
7. License: Apache 2.0 (research and commercial use permitted)

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
