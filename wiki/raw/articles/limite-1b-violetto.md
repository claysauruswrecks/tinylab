---
source_url: https://paradigma.inc/research/limite-1b-violetto/
ingested: 2026-10-06
sha256: placeholder
sha256: dffb1acdb078a42849c0a4b57e14e6ef1df7bab682fa1d6e3eaf5ab35da075dd
---
# Limite 1B-Violetto — Paradigma

**Technical report:** Paradigma. Limite 1B - Violetto. October 2026.  
PDF: https://paradigma.inc/research/limite-1b-violetto.pdf  
Blog: https://paradigma.inc/blog/limite-1b-violetto/  
Model card: https://huggingface.co/paradigma-inc/limite-1b-violetto  
Serving: https://github.com/paradigma-inc/limite-violetto  
Eval harness: `limite-evals` in serving repo  

**Citation:**
```
@techreport{paradigma2026limite,
  title = {{Limite 1B - Violetto}},
  author = {Prignano, Mario and Cirillo, Gabriele and Morosini, Alessio and Cerovaz, Luca and Bartolocci, Alessandro and Rodolà, Emanuele and Starace, Giulio and Pappone, Francesco},
  institution = {Paradigma},
  year = {2026},
  month = oct,
  url = {https://paradigma.inc/research/limite-1b-violetto/}
}
```

## Overview

Limite 1B-Violetto is a 1B-parameter dense decoder-only Transformer released by Paradigma (October 2026) under Apache 2.0. It targets high sample-efficiency mathematical reasoning: pretrained from scratch on 237B tokens from a mathematics-centric corpus (subset of a 346B-token pool), then lightly post-trained, reaching 94.01% on AIME 2026 and 74.25% on BeyondAIME at an estimated 1.71 × 10²¹ FLOPs (pretraining + distillation + SFT; RL excluded).

It is intentionally only lightly instruction-tuned for single-turn mathematical solving and as a fast parallel component inside larger systems, not as a general assistant.

## Architecture

48-layer RMS-pre-norm Transformer, hidden size d = 1280, tied embeddings. Repeating block pattern of three local-attention layers followed by one global-attention layer (12 repetitions).

**Local attention:** Sliding window 1024, Partial RoPE (base 1024).  
**Global attention:** Full context, NoPe.  
**Attention:** Gated grouped-query attention (10 query heads, 2 KV heads) with Exclusive Self-Attention (XSA).

**Exclusive Self-Attention (XSA):** Orthogonalizes the attention output against the self-value vector so that z_i = y_i - (y_i^⊤ v_i / ||v_i||²) v_i, forcing the residual stream to carry the self-information and the attention path to carry only orthogonal context. Compatible with fused attention kernels.

**Gated value embeddings** applied every third layer (ℓ ≡ 1 mod 3).  
**MLP:** SwiGLU, no bias, no activation clamping.  
**Simplified MUDD-style residual mixers** at layers ℓ ∈ {24, 47}. These dynamically mix the initial embedding, a midpoint state, and the current input (adapted from multiway dynamic dense connections that generate position- and stream-dependent weights for query/key/value/residual pathways).

**Logits soft-capped:** z̃ = 23 · σ((z + 5) / 7.5).  
**Context:** Pretrained at 8192 tokens; extended to 131072 during post-training.

**Figure descriptions in the report show:** The block (MUDD mixer at input, gated value embeddings on the value branch, Partial RoPE on local attention) and the 48-layer stack.

### Related prior work

- **MUDDFormer** (Xiao et al., ICML 2025): https://arxiv.org/abs/2502.12170 — multiway dynamic dense connections that improve cross-layer bandwidth with ~0.23% extra parameters; code https://github.com/Caiyun-AI/MUDDFormer.
- **Exclusive Self-Attention** (Zhai, Apple, 2026): orthogonalizes attention output to the self-value; gains grow with sequence length at near-zero cost.
- **Partial RoPE / NoPe patterns and hybrid local-global attention** appear in several speedrun and long-context recipes.
- **Gated attention, QK-norm, value embeddings, and SwiGLU** are standard modern components refined in the modded-nanogpt speedrun lineage (Karpathy llm.c baseline evolved by community records; summaries at https://github.com/KellerJordan/modded-nanogpt and related write-ups).

## Optimizer and Pretraining

Hidden 2-D linear weights (except simplified MUDD and gate linears) use **NorMuon**: Muon's momentum orthogonalization (Newton–Schulz / Polar Express) plus neuron-wise (row-wise) second-moment normalization so that update norms are balanced across neurons while preserving the spectral conditioning benefit. Remaining parameters (embeddings, head, gains/biases, selected layers) use **AdamW**. Cautious weight decay and Nesterov momentum are applied. Peak learning rates differ by group (NorMuon groups around 0.018; Adam groups lower). Batch size ~524k tokens. Training ran ~449k steps on 6 nodes of 8×H100.

**NorMuon reference:** Li et al., "NorMuon: Making Muon more efficient and scalable" (arXiv:2510.05491, ICML 2026 Spotlight). It reports ~21.7% fewer steps than AdamW and ~11% better than plain Muon on 1.1B pretraining; distributed FSDP2 implementation available. Muon itself (orthogonalized momentum via Newton–Schulz) originated in the nanogpt speedrun and was later adopted in larger systems.

**Data:** 237B tokens, ~46% QA (problem-solution), 19% synthetic math documents, 35% filtered web. LLM-verified, lexically and semantically decontaminated, knowledge cutoff ~late 2025. The architecture and data recipe were co-designed for sample efficiency; the base model already scores competitively under few-shot prompting.

## Post-Training

Pipeline (order and interleaving emphasized for exploration/exploitation):

1. **Knowledge distillation** on ~5.5M solutions (~26B tokens) from a larger teacher (VibeThinker-3B referenced).
2. **Offline DPO** (~140 updates, β=5, length-normalized reward).
3. **Targeted SFT mixtures** with checkpoint souping (uniform averaging of runs improves stability and diversity; reported MATH-500 gains).
4. **Three RL stages** using DPPO-style updates (interleaved with SFT). Early stages resemble GRPO baselines with off-policy updates; the final stage introduces a trained value model / critic, GAE (γ=1, λ scaled by length), and context extension from 65k to 131k. Double-buffering overlaps rollout generation and training.

Synthetic data combines procedural generators and LLM-based problem formulation (Qwen-class models cited), with verified gold answers. The report stresses that post-training gains depend on complementary synthetic sources rather than any single method.

DPPO here aligns with recent divergence-constrained or dynamic-pruning policy optimization variants that replace or augment PPO-style clipping with more direct divergence estimates or importance-sampled pruning for stability on large vocabularies (see related work such as Qi et al. on rethinking the trust region, PMLR 2026, and dynamic pruning GRPO accelerations). Value-model credit assignment follows standard GAE practice adapted to long mathematical traces.

## Evaluation

Reported scores (percentages; some external numbers marked as taken from model cards or MathArena and not re-run):

| Benchmark | Score |
|---|---|
| AIME 2026 | 94.01 |
| HMMT February 2026 | 83.62 |
| APEX Shortlist | 50.80 |
| BeyondAIME | 74.25 |
| ArXivMath (May 2026) | 25.08 |

Comparisons place it near or above models 2–30× larger on the newest contest sets while using orders-of-magnitude less estimated training compute (plot of AIME 2026 accuracy vs. 6ND FLOPs shows Violetto at 1.71 × 10²¹).

The full eval suite is released. Recommended sampling: temperature 0.6, top_p 0.95.

**Scope drift:** The model can re-interpret non-math prompts as mathematical tasks. It is not intended for multi-turn chat or general instruction following.

## Implementation Assets

- **Technical report:** https://paradigma.inc/research/limite-1b-violetto/ and PDF https://paradigma.inc/research/limite-1b-violetto.pdf
- **Blog overview:** https://paradigma.inc/blog/limite-1b-violetto/
- **Weights and tokenizer:** https://huggingface.co/paradigma-inc/limite-1b-violetto (includes base and value checkpoints; `trust_remote_code=True` for Transformers)
- **Serving:** https://github.com/paradigma-inc/limite-violetto (vLLM plugin; tested stack Python 3.12, vLLM 0.26.0, PyTorch 2.11 / CUDA 13, Transformers 5.6.2). Hybrid local/global attention requires care with cache implementations (SDPA + StaticCache supported; certain FlashAttention 2 + StaticCache combinations rejected).
- **Eval harness:** Lives in the same repository under `limite-evals`.

## Adaptation Notes for Frontier Implementations

1. **Architecture stack** is a direct composition of publicly described speedrun and 2025–2026 papers (MUDD, XSA, NorMuon/Muon, hybrid local-global + Partial RoPE, value embeddings, SwiGLU, soft-capped logits). Re-implementations can start from the MUDDFormer and NorMuon codebases and the XSA two-line orthogonalization, then match the 3+1 local/global schedule and selective MUDD insertion points.
2. **Optimizer split** (NorMuon on matrix weights, AdamW elsewhere) and neuron-wise normalization after orthogonalization are the main pretraining levers cited for sample efficiency; Polar Express is the orthogonalization variant used.
3. **Post-training recipe is modular:** distillation → preference (DPO) → SFT souping → multi-stage RL with progressive context and a late value model. Synthetic data generation (procedural + LLM) is described as complementary and necessary for the reported gains.
4. **Compute claim** is 6ND-style estimate excluding RL; exact token and step accounting is in the report appendices.
5. **Intended use constrains system design:** single-turn math prompts, high throughput, embeddable as a specialist rather than a chat model. Long-context (131k) is post-training only.
6. **Licensing** permits research and commercial use of weights, value model, and serving plugin. Independent ports (e.g., MLX experiments) exist but have not matched official logits.

All numbers and architectural claims above are taken from the Paradigma technical report, Hugging Face model card, and linked repositories as of the October 2026 release. External benchmark numbers flagged by the authors as not re-evaluated should be treated as such when reproducing.

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
