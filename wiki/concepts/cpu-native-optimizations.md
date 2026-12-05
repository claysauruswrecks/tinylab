---
---
title: CPU-Native Training Optimizations
created: 2026-11-20
updated: 2026-11-20
type: concept
tags: [cpu, training, inference, optimization, torch-compile, simd]
sources: [arxiv.org/abs/2403.01273, arxiv.org/abs/2403.07221, arxiv.org/abs/2608.29539, arxiv.org/abs/2506.06644, arxiv.org/abs/2502.12444, github.com/pytorch/pytorch/issues/161757, blog.ezyang.com/2025/08/state-of-torch-compile-august-2025/]
confidence: high
state: draft
---

# CPU-Native Training Optimizations

## Overview

This page consolidates frontier CPU training and inference optimizations relevant to our goal of developing a faster, smarter CPU-only model. These methods are complementary to the AMX paper's approach and specifically target CPU hardware.

## CPU-Specific Attention Optimizations

### 1. Spark Transformer — arXiv:2506.06644 (NEURIPS 2025)
- **Source:** You et al. (Oct 2025, NeurIPS 2025)
- **Method:** Reactivates activation sparsity in both FFN and attention using top-k masking
- **Key insight:** Lazy neuron phenomenon — vast majority of FFN neurons are inactive per token. Modern Transformers moved away from ReLU (which enables this). Spark re-enables sparsity without degrading quality.
- **How it works:**
  - Top-k masking for explicit sparsity control
  - **Statistical top-k**: linear-time approximate algorithm that avoids costly sorting (fits Gaussian to activation scores, estimates threshold)
  - Reallocates existing FFN parameters and attention key embeddings to form a low-cost predictor for identifying activated entries
  - No extra parameters needed
- **Effect:**
  - Only 8% of FFN neurons activated per token
  - Each token attends to max 256 tokens (out of full context)
  - 2.5x FLOP reduction
  - **1.64-1.79x wall-time speedup on CPU** (prefill/decode)
  - 1.40x speedup on GPU (T4)
  - Competitive with Gemma-2 on standard benchmarks
- **CPU suitability:** EXCELLENT — designed for CPU speedup via activation sparsity
- **Composable with:** All AMX features, SWA-RoPE, NoPE, MoE (sparsity compounds)
- **API:** `spark.enabled`, `spark.ffn_topk`, `spark.attn_topk`, `spark.sparsity`
- **Implementation status:** 🔲 Not implemented — requires Spark FFN (sparsity-aware) and Spark Attention (max 256 tokens)
- **Training compatibility:** Full pretraining with standard recipe — no special training procedure

### 2. SparAMX — arXiv:2502.12444
- **Source:** AbouElhamayed et al. (Feb 2025)
- **Method:** Unstructured sparsity + Intel AMX for compressed LLM inference
- **Key insight:** AMX (Advanced Matrix Extensions) on Intel CPUs combined with unstructured sparsity accelerates memory-bound decoding
- **How it works:**
  - Custom sparse kernels replace all linear layers
  - First demonstration of unstructured sparsity in attention computation
  - Open-source PyTorch integration
- **Effect:**
  - 1.42x end-to-end latency reduction on linear layers
  - 1.14x speedup in attention computation
  - No accuracy loss
- **CPU suitability:** EXCELLENT — specifically targets Intel AMX CPUs
- **Composable with:** torch.compile, all AMX features
- **Implementation status:** 🔲 Not implemented — requires Intel AMX hardware + custom sparse kernels
- **Our constraint:** macOS aarch64 (Apple Silicon) — SparAMX targets Intel AMX, not applicable to our hardware

### 3. NoMAD-Attention — arXiv:2403.01273
- **Source:** Zhang et al. (2024)
- **Method:** Replaces MAD (multiply-add) matrix operations in attention with SIMD register lookups
- **Key insight:** Modern CPUs have SIMD registers that allow ultra-low-latency lookups in batch. NoMAD-Attention uses repeated fast accesses to SIMD registers to compute attention scores
- **Effect:** Up to 2x speedup for 4-bit quantized LLaMA-7B at 16k context
- **CPU suitability:** EXCELLENT — designed specifically for CPU hardware
- **Compatibility:** Works with pre-trained models without finetuning
- **Composable with:** torch.compile, GQA, SWA
- **Implementation status:** 🔲 Not implemented — requires SIMD register access, needs Triton or custom kernel

### 4. Flash Attention for CPU — PyTorch RFC (2025)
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

### 5. LoGo (Token-Level Dynamic Local-Global) — arXiv:2608.29539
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

### 6. LookupFFN — arXiv:2403.07221
- **Source:** Zeng et al. (2024)
- **Method:** Replaces GEMM-based FFNs with memory lookups using Locality Sensitive Hashing (LSH)
- **Key insight:** CPUs offer memory in abundance. LookupFFN recasts FFN operations as lookups, trading compute for memory
- **Effect:** Dramatically reduces FLOP requirements for FFN computation
- **CPU suitability:** EXCELLENT — targets CPU inference specifically
- **Compatibility:** Works with pre-trained models without finetuning
- **Composable with:** All attention types, all MoE configs
- **Implementation status:** 🔲 Not implemented — requires LSH-based FFN replacement

## torch.compile CPU Optimizations

### 7. torch.compile max-autotune on CPU — PyTorch 2.x
- **Source:** PyTorch docs (2025)
- **Method:** Profiles multiple GEMM implementations at compile time and selects the fastest
- **Backend:** C++ template-based GEMM (alternative to ATen/oneDNN/MKL)
- **Config:** `export TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS=CPP`
- **Effect:** Selects best kernel implementation for any matrix size
- **CPU suitability:** EXCELLENT — native torch.compile feature
- **Our usage:** Already using torch.compile for training; max-autotune could improve GEMM performance

### 8. torch.compile Graph Break Reduction — PyTorch 2.x
- **Source:** ezyang's blog (Aug 2025)
- **Key challenge:** Graph breaks disable compilation for portions of the model
- **Solutions:**
  - Use einops for RoPE instead of complex numbers (not supported in torch.compile)
  - Cache frequencies to avoid graph breaks
  - Regional compilation: compile only the Transformer block (compile once, reuse N times)
  - Precompile: ahead-of-time compilation to avoid cluster compilation overhead
- **Effect:** 10-23% MFU improvement for Llama models
- **CPU suitability:** HIGH — applies to all torch.compile users

### 9. Activation Checkpointing — torch.compile
- **Source:** PyTorch blog (2024)
- **Method:** Global optimization of memory-compute tradeoff
- **Effect:** Better than manual activation checkpointing APIs
- **Caveat:** Tuning the hyperparameter can be "quite miserable"
- **CPU suitability:** MEDIUM — reduces memory bandwidth pressure

## KV Cache Optimizations (Inference)

### 10. DuoAttention — arXiv:2410.10819
- **Source:** (2024)
- **Method:** Split heads into Retrieval Heads (full KV cache) and Streaming Heads (constant-length cache)
- **Effect:** 2.55x memory reduction for MHA, 1.67x for GQA; 2.18x decoding speedup
- **CPU suitability:** GOOD for inference — reduces KV cache pressure
- **Composable with:** GQA, SWA, all inference penalties

### 11. H2O (Heavy-Hitter Oracle) — arXiv:2304.04160
- **Source:** Zhang et al. (2024)
- **Method:** Dynamic KV cache eviction based on accumulated attention scores
- **Effect:** 29x throughput improvement over DeepSpeed Zero-Inference
- **CPU suitability:** MEDIUM — requires attention score tracking during decoding

## Implementation Priority for CPU

|| Method | Training | Inference | Cost | Implementation Effort | CPU Relevance |
||--------|----------|-----------|------|----------------------|---------------|
|| torch.compile max-autotune | ✅ | ✅ | Zero | Low (env var) | HIGH |
|| Flash Attention for CPU | ✅ | ✅ | Zero | Medium (PyTorch upgrade) | HIGH |
|| **Spark Transformer** | ✅ | ✅ | Medium | **Medium** | **EXCELLENT** |
|| LookupFFN | ✅ | ✅ | Low | Medium | HIGH |
|| NoMAD-Attention | ❌ | ✅ | Low | High (SIMD kernels) | HIGH |
|| LoGo | ✅ | ✅ | Medium | High (new layer type) | GOOD |
|| DuoAttention | ❌ | ✅ | Low | Medium | MEDIUM |
|| H2O | ❌ | ✅ | Low | Medium | MEDIUM |
|| SparAMX | ❌ | ✅ | Low | Medium | LOW (Intel-only) |

## Related

- [[cpu-native-training]] — existing CPU training wiki page
- [[banded-swa]] — sliding window attention
- [[frontier-repetition-suppression]] — repetition methods
- [[amx-throughput-analysis]] — throughput benchmarks
- [[torch.compile]] — not yet in wiki
