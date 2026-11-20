---
title: CPU-Native Training Optimizations
created: 2026-11-20
updated: 2026-11-20
type: concept
tags: [cpu, training, inference, optimization, torch-compile, simd]
sources: [arxiv.org/abs/2403.01273, arxiv.org/abs/2403.07221, arxiv.org/abs/2608.29539, github.com/pytorch/pytorch/issues/161757, blog.ezyang.com/2025/08/state-of-torch-compile-august-2025/]
confidence: high
state: draft
---

# CPU-Native Training Optimizations

## Overview

This page consolidates frontier CPU training and inference optimizations relevant to our goal of developing a faster, smarter CPU-only model. These methods are complementary to the AMX paper's approach and specifically target CPU hardware.

## CPU-Specific Attention Optimizations

### 1. NoMAD-Attention — arXiv:2403.01273
- **Source:** Zhang et al. (2024)
- **Method:** Replaces MAD (multiply-add) matrix operations in attention with SIMD register lookups
- **Key insight:** Modern CPUs have SIMD registers that allow ultra-low-latency lookups in batch. NoMAD-Attention uses repeated fast accesses to SIMD registers to compute attention scores
- **Effect:** Up to 2x speedup for 4-bit quantized LLaMA-7B at 16k context
- **CPU suitability:** EXCELLENT — designed specifically for CPU hardware
- **Compatibility:** Works with pre-trained models without finetuning
- **Composable with:** torch.compile, GQA, SWA
- **Implementation status:** 🔲 Not implemented — requires SIMD register access, needs Triton or custom kernel

### 2. Flash Attention for CPU — PyTorch RFC (2025)
- **Source:** PyTorch RFC-0025, submitted for PT 2.1
- **Method:** Fused SDPA (Flash Attention) implementation for CPU backend
- **Implementation:**
  - Forward and backward paths for float32 and bfloat16
  - Blocking on query length and KV length dimensions
  - Fusion of GEMM + softmax update + GEMM per block
  - Early termination for causal masks (only lower triangular blocks computed)
  - Automatic SDPA selection (flash attention prioritized over unfused)
- **Effect:** Up to 3.27x speedup on training (float32, causal), 2.08x on inference (float32, causal)
- **CPU suitability:** EXCELLENT — native PyTorch CPU support
- **Implementation status:** 🔲 In PyTorch upstream (PT 2.1+), not yet available in all PyTorch versions

### 3. LoGo (Token-Level Dynamic Local-Global) — arXiv:2608.29539
- **Source:** Pan et al. (Aug 2026)
- **Method:** Token-level dynamic local-global attention with query-sparse kernels
- **How it works:**
  - Each layer has coupled local (window=128) and global (full context) branches
  - Learned gate predicts each token's preference for global span
  - Threshold-based budget controller maintains target global ratio (ρ=0.5)
  - Unselected tokens bypass global branch — pure local attention
  - Progressive masking schedule stabilizes training before sparse routing
- **Effect:**
  - Preserves Transformer scaling behavior (200M → 3.3B parameters)
  - Improves over full-attention and static local-global hybrids at matched FLOPs
  - 1.99x speedup at 64k seq length with 0.5 global ratio
  - Clear gains on long-range retrieval
- **CPU suitability:** GOOD — local branch is cheap O(Tw), global only for selected tokens
- **Composable with:** SWA-RoPE (local branch), NoPE (global branch), all AMX features
- **API:** `logos.enabled`, `logos.global_ratio`, `logos.window`
- **Implementation status:** 🔲 Not implemented — requires new layer type with local+global branches

### 4. LookupFFN — arXiv:2403.07221
- **Source:** Zeng et al. (2024)
- **Method:** Replaces GEMM-based FFNs with memory lookups using Locality Sensitive Hashing (LSH)
- **Key insight:** CPUs offer memory in abundance. LookupFFN recasts FFN operations as lookups, trading compute for memory
- **Effect:** Dramatically reduces FLOP requirements for FFN computation
- **CPU suitability:** EXCELLENT — targets CPU inference specifically
- **Compatibility:** Works with pre-trained models without finetuning
- **Composable with:** All attention types, all MoE configs
- **Implementation status:** 🔲 Not implemented — requires LSH-based FFN replacement

## torch.compile CPU Optimizations

### 5. torch.compile max-autotune on CPU — PyTorch 2.x
- **Source:** PyTorch docs (2025)
- **Method:** Profiles multiple GEMM implementations at compile time and selects the fastest
- **Backend:** C++ template-based GEMM (alternative to ATen/oneDNN/MKL)
- **Config:** `export TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS=CPP`
- **Effect:** Selects best kernel implementation for any matrix size
- **CPU suitability:** EXCELLENT — native torch.compile feature
- **Our usage:** Already using torch.compile for training; max-autotune could improve GEMM performance

### 6. torch.compile Graph Break Reduction — PyTorch 2.x
- **Source:** ezyang's blog (Aug 2025)
- **Key challenge:** Graph breaks disable compilation for portions of the model
- **Solutions:**
  - Use einops for RoPE instead of complex numbers (not supported in torch.compile)
  - Cache frequencies to avoid graph breaks
  - Regional compilation: compile only the Transformer block (compile once, reuse N times)
  - Precompile: ahead-of-time compilation to avoid cluster compilation overhead
- **Effect:** 10-23% MFU improvement for Llama models
- **CPU suitability:** HIGH — applies to all torch.compile users

### 7. Activation Checkpointing — torch.compile
- **Source:** PyTorch blog (2024)
- **Method:** Global optimization of memory-compute tradeoff
- **Effect:** Better than manual activation checkpointing APIs
- **Caveat:** Tuning the hyperparameter can be "quite miserable"
- **CPU suitability:** MEDIUM — reduces memory bandwidth pressure

## KV Cache Optimizations (Inference)

### 8. DuoAttention — arXiv:2410.10819
- **Source:** (2024)
- **Method:** Split heads into Retrieval Heads (full KV cache) and Streaming Heads (constant-length cache)
- **Effect:** 2.55x memory reduction for MHA, 1.67x for GQA; 2.18x decoding speedup
- **CPU suitability:** GOOD for inference — reduces KV cache pressure
- **Composable with:** GQA, SWA, all inference penalties

### 9. H2O (Heavy-Hitter Oracle) — arXiv:2304.04160
- **Source:** Zhang et al. (2024)
- **Method:** Dynamic KV cache eviction based on accumulated attention scores
- **Effect:** 29x throughput improvement over DeepSpeed Zero-Inference
- **CPU suitability:** MEDIUM — requires attention score tracking during decoding

## Implementation Priority for CPU

| Method | Training | Inference | Cost | Implementation Effort |
|--------|----------|-----------|------|----------------------|
| torch.compile max-autotune | ✅ | ✅ | Zero | Low (env var) |
| Flash Attention for CPU | ✅ | ✅ | Zero | Medium (PyTorch upgrade) |
| LookupFFN | ✅ | ✅ | Low | Medium |
| NoMAD-Attention | ❌ | ✅ | Low | High (SIMD kernels) |
| LoGo | ✅ | ✅ | Medium | High (new layer type) |
| DuoAttention | ❌ | ✅ | Low | Medium |
| H2O | ❌ | ✅ | Low | Medium |

## Related

- [[cpu-native-training]] — existing CPU training wiki page
- [[banded-swa]] — sliding window attention
- [[frontier-repetition-suppression]] — repetition methods
- [[amx-throughput-analysis]] — throughput benchmarks
- [[torch.compile]] — not yet in wiki
