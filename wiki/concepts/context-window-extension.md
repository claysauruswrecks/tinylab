---
title: Context Window Extension Methods
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [context-window, rope, position-encoding, long-context, scaling]
sources: [tinylab/model/rope.py, tinylab/model/swa.py, raw/articles/outrageously-small-amx-lm-wiki-brief.md]
related: [sliding-window-attention, banded-swa, rope, m2r-architecture]
state: current
---
---

# Context Window Extension Methods

## Overview

Context window extension enables pre-trained language models to handle sequences longer than their training context. This is critical for tasks like document summarization, long-form QA, and codebase analysis.

## M2R Implementation

The M2R codebase has two mechanisms for controlling context:

### 1. Sliding Window Attention (`window`)

Controls the **receptive field** — how far back each token can attend. Implemented in `tinylab/model/swa.py` and `tinylab/model/banded_swa.py`.

- Values: 64, 128, 256
- `window=64` means each position sees only 64 tokens back
- The actual attention computation is O(T × window), not O(T²)
- With `window=64`, the model sees only 64 tokens back regardless of sequence length

### 2. Cyclic RoPE (`rope_window`)

Controls **positional encoding cycling**. Implemented in `tinylab/model/rope.py`.

```python
if rope_window is not None:
    pos = pos % rope_window  # positions cycle: [0,1,...,255,0,1,...,255,...]
```

**Key insight:** `rope_window` does NOT extend receptive field. It only affects positional encoding. Positions that wrap to the same angle are treated as equivalent by the attention mechanism.

**Trade-off:** With `rope_window=256`, a model can technically handle sequences longer than 256, but positions 256 and 512 are indistinguishable. This is the opposite of extending context — it collapses the position space.

### M2R Default Config

From `tinylab/config.py` and the AMX paper:
- `window=256` (sliding window attention)
- `sequence_length=4096` (max training context)
- `rope_base=10000.0` (standard RoPE)
- `rope_window=None` (no cycling — standard RoPE)

## Why Cyclic RoPE Is Not True Extension

True context extension methods (below) modify the RoPE frequency formula so that positions beyond the training length get **meaningful, unique** positional embeddings. Cyclic RoPE makes positions beyond the window size get **duplicate** embeddings.

For example:
- **True extension (NTK/YaRN):** position 4097 gets a unique rotation angle different from position 0
- **Cyclic RoPE:** position 4097 gets the same rotation angle as position 1 (4097 % 256 = 1)

## RoPE Frequency Rescaling Methods

These methods modify the RoPE frequency formula to handle positions beyond training length.

### Position Interpolation (PI)

- **Paper:** Chen et al. 2023
- **Idea:** Scale all RoPE dimensions equally: `pos / s` where `s = target_length / train_length`
- **Pros:** Simple, easy to implement
- **Cons:** Destroys high-frequency positional info. Caps at ~8× extension before degradation
- **Formula:** `pos_new = pos_old / s`

### NTK-Aware Interpolation

- **Source:** bloc97 (2023)
- **Idea:** Adjust the RoPE base frequency instead of positions. Uses NTK theory: high-frequency dimensions (low RoPE indices) get less interpolation, low-frequency dimensions get more
- **Pros:** Can extrapolate 4K→128K
- **Cons:** Requires fine-tuning
- **Used in:** Code Llama
- **Formula:** `θ_ntk = θ_base ^ log_{L_train/2π}(L_target/2π)`

### Dynamic NTK

- **Source:** emozilla (2023)
- **Idea:** Same as NTK but adapts the scale factor dynamically at inference time based on current sequence length
- **Pros:** Works **without fine-tuning** on pre-trained models. Best training-free method per controlled study (Fu et al. 2024)
- **Cons:** Still requires NTK formula adjustment

### NTK-by-parts

- **Source:** bloc97 (2023), Peng et al. YaRN (ICLR 2024)
- **Idea:** Hybrid: applies NTK to some dimensions, PI to others, via a dimension-wise ramp
- **M2R implementation:** `rope_with_ntk_by_parts()` in `tinylab/model/rope.py` — matches GPT-OSS / PyTorch Torchtitan reference:
  - Computes correction dimensions `low` and `high` from context length and base frequency
  - Low dims (below `low`): fully rescaled (frequency divided by `s`)
  - High dims (above `high`): preserved (original frequency)
  - Middle band: linear interpolation between rescaled and original
  - Works in **log-space** for numerical stability
  - Uses `beta_slow=1.0, beta_fast=32.0` (GPT-OSS defaults)
- **Pros:** Best performance when fine-tuned on a small long-context dataset
- **Cons:** Requires fine-tuning

### YaRN (Yet another RoPE extensioN)

- **Paper:** Peng et al. 2023
- **Idea:** Combines NTK-by-parts with a **temperature factor** on attention logits to counteract distribution shift from long inputs
- **Mechanism:** Uses a ramp function across dimensions:
  - Low dims (high frequency): no interpolation (preserve positional info)
  - High dims (low frequency): full PI (extend range)
  - Middle dims: linear ramp between
- **Pros:** Extended LLaMA 7B→128K with 10× fewer tokens than prior methods. Most widely adopted method
- **Cons:** Requires fine-tuning
- **Used in:** LLaMA 3.1
- **Temperature formula:** `sqrt(1/t) = 0.1 * ln(s) + 1`

### LongRoPE

- **Paper:** Ding et al. 2024 (ICML 2024)
- **Idea:** Uses **evolutionary search** guided by perplexity to find per-dimension scaling factors
- **Pros:** Extended LLaMA 2 to **2M+ tokens**. Used in Microsoft Phi-3
- **Cons:** Loses short-context performance. Requires fine-tuning
- **Code:** https://github.com/microsoft/LongRoPE

### LongRoPE2

- **Paper:** Shang et al. 2025 (ICML 2025)
- **Improvement over LongRoPE:**
  - Hypothesis: insufficient training in higher RoPE dimensions causes OOD issues
  - Uses **needle-driven perplexity** (focuses on answer tokens, not average PPL) for evolutionary search
  - **Mixed context window training:** trains long-context with rescaled RoPE + short-context with original RoPE simultaneously
- **Results:** Extends LLaMA3-8B to **128K** while retaining **98.5%** of short-context performance (vs ~79% for YaRN)
- **Efficiency:** Uses only **10B tokens** — 80× fewer than Meta's LLaMA 3.1 approach
- **Code:** https://github.com/microsoft/LongRoPE

## Architecture Change Methods

These methods modify the attention mechanism itself.

### CLiNE

- **Paper:** Zhang et al. 2024
- **Idea:** Uses **linear attention** with sliding window + global linear mixing
- **Pros:** Handles 1M+ context with linear memory
- **Cons:** Requires architecture changes. May lose some attention quality

### Infini-Transformer

- **Paper:** Fu et al. 2024
- **Idea:** **Compressive memory** + masked local attention + long-term linear attention in each block
- **Pros:** Bounded memory, handles 1M+ sequences
- **Cons:** Requires architecture changes

### LongLoRA

- **Paper:** Chen et al. 2024 (ICLR 2024)
- **Idea:** Efficient fine-tuning using **shifted sparse attention (S²-Attn)** during training, full attention at inference
- **Pros:** Extends LLaMA2 7B→100K on single 8×A100. Compatible with FlashAttention2
- **Cons:** Requires fine-tuning

### Cascading KV Cache

- **Paper:** Willette et al. 2024
- **Idea:** **Training-free** linear attention modification to sliding window. Cascading sub-cache buffers selectively retain important tokens
- **Pros:** No fine-tuning needed. 12% improvement on LongBench at 1M tokens
- **Cons:** May lose some retrieval accuracy at extreme lengths

### ALiBi (Attention with Linear Biases)

- **Paper:** Press et al. 2022
- **Idea:** Replaces RoPE with **linear attention bias** (negative causal bias proportional to token distance)
- **Pros:** Naturally extrapolates to unseen lengths without fine-tuning
- **Cons:** May lose some positional precision vs RoPE

## Training-Time Methods

### GrowLength

- **Paper:** Jin et al. 2023
- **Idea:** Incrementally extends training length during pretraining rather than extending after training
- **Pros:** More efficient than full retraining
- **Cons:** Requires training from scratch or continued pretraining

### Continual Fine-tuning

- **Finding:** Controlled study (Fu et al. 2024) found that **continual fine-tuning with exact attention** works best overall, especially with Dynamic NTK
- **Pros:** Good performance within extended context length
- **Cons:** Requires training compute

## ODE-based Methods

### CLex

- **Paper:** Chen et al. 2024
- **Idea:** Uses **ordinary differential equations** to model continuous dynamics with length scaling
- **Pros:** Overcomes discrete scaling constraints of traditional methods
- **Cons:** Less widely tested than RoPE rescaling methods

## Comparison Summary

| Method | Training Free | Max Extension | Short Context Retention | Fine-tuning Needed |
|--------|--------------|---------------|------------------------|-------------------|
| PI | Yes | ~8× | N/A | No |
| NTK-Aware | No | 32× | ~85% | Yes |
| Dynamic NTK | Yes | ~16× | ~90% | No |
| YaRN | No | 32× | ~79% | Yes |
| LongRoPE | No | 1024× | ~60% | Yes |
| LongRoPE2 | No | 64× | 98.5% | Yes |
| CLiNE | N/A | 256× | N/A | Yes (arch) |
| Infini-Transformer | N/A | ∞ | N/A | Yes (arch) |
| LongLoRA | No | 25× | ~95% | Yes |
| Cascading KV Cache | Yes | 16× | ~95% | No |
| ALiBi | Yes | ∞ | ~90% | No |

## What Works Best (Ranked)

1. **LongRoPE2** — Best balance: 128K extension, 98.5% short-context retention, 80× fewer tokens than LLaMA 3.1
2. **YaRN** — Most widely adopted (LLaMA 3.1). Strong performance, good fine-tuning efficiency
3. **Dynamic NTK** — Best training-free method. No fine-tuning needed
4. **LongRoPE** — Extended to 2M+ tokens, but loses short-context performance
5. **CLiNE/Infini-Transformer** — Best for extreme lengths (1M+), but requires architecture changes

## Implementation Notes for M2R

To implement true context extension in M2R models:

1. Replace cyclic RoPE (`rope_window`) with NTK-aware scaling or YaRN
2. The `rope()` function in `tinylab/model/rope.py` would need to accept a scaling factor and apply per-dimension rescaling
3. The SWA blocks in `tinylab/model/swa.py` apply RoPE to both Q and K positions — the scaling must be applied consistently
4. Fine-tuning on long-context data is still required for best results (except for training-free methods like Dynamic NTK)
5. The `window` parameter (sliding window attention) still controls the receptive field independently of RoPE

## Training-Time Extension (Experimental)

Added 2026-11-04. The `extension_mode` config field in `ModelConfig` controls when RoPE extensions (YaRN/NTK-by-parts/NoPE) are applied:

- **`auto` (default):** Config-driven. Only applies if `yarn_factor > 1.0`. Preserves backward compatibility.
- **`training`:** Forces extension during training (`torch.enable_grad()`), skips during inference. Novel approach — trains the model to adapt to denser RoPE embeddings, then reverts to standard RoPE at inference for KV-cache and FlashAttention compatibility. Not directly in literature; worth experimental validation.
- **`inference`:** Skips during training, applies only during inference (`torch.no_grad()`). This is equivalent to **Dynamic Scaling** (YaRN Section 3.3). The YaRN paper says Dynamic NTK "works exceptionally well on models pretrained on L without any finetuning."
- **`both`:** Always applies extension at both training and inference. Matches all existing methods (YaRN, GeNE, CLEX, Resonance RoPE). This is the standard, well-supported approach.

### Implementation

- `_should_apply_yarn()` helper in `tinylab/model/swa.py` routes YaRN based on mode and `torch.is_grad_enabled()`
- `--extension-mode` CLI arg in `tinylab/train/cli.py` with choices: `auto`, `training`, `inference`, `both`
- Override in `tinylab/train/config.py` with warning log
- 18 new tests in `TestExtensionMode` class (66 total in `test_context_window_extensions.py`)

### Research Validation

**`extension_mode='both'`** — Fully supported by literature:
- **YaRN (ICLR 2024):** "zero overhead during both inference and training"
- **GeNE (ACL 2024):** trains with NTK-by-parts interpolation at both stages
- **CLEX (arXiv:2310.16450):** trains with randomly sampled scaling factors during fine-tuning
- **Resonance RoPE (ACL 2024 Findings):** refines interpolation for OOD positions during training — [[resonance-rope]]
- **Scaling Laws of RoPE (arXiv:2310.05209):** adjusts RoPE base during training
- **ProLong (ACL 2025):** staged training at progressively longer sequences with RoPE base reset — [[prolong-long-context-training]]
- **Randomized YaRN (EMNLP 2026):** combines YaRN with randomized position sampling and length curriculum — [[randomized-yarn]]
- **GeNE (ACL 2024 Findings):** batch-wise random scaling of extrapolation ratio — [[gene-extrapolation-scale]]
- **GrowLength (ICLR 2024):** progressive length growth during pretraining — [[growlength]]

**`extension_mode='inference'`** — Matches Dynamic Scaling:
- **YaRN Section 3.3:** Dynamic NTK "works exceptionally well on models pretrained on L without any finetuning"
- Recomputes s = max(1, l'/L) per forward pass at inference
- Requires caching kv-embeddings before RoPE for correct KV-cache behavior

**`extension_mode='training'`** — Novel, not directly in literature:
- Reverts to standard RoPE at inference for KV-cache compatibility
- May underperform `both` since attention weights are tuned to modified RoPE
- Worth experimental validation for serving environments with strict cache constraints

### Potential Improvements (from research)

1. **Random scaling during training** — GeNE and CLEX show randomizing scaling factor across batches improves extrapolation. Consider adding `yarn_random_scale` flag.
2. **Dynamic scaling at inference** — YaRN's Dynamic Scaling recomputes s per forward pass. Current implementation uses fixed factor. Worth adding.
3. **Automatic temperature** — YaRN recommends √(1/t) = 0.1·ln(s) + 1. Currently uses fixed `yarn_temp`. Could auto-compute from `yarn_factor`.
4. **Batch-wise Random Scaling (BRS)** — GeNE's key innovation: randomly sample scale factor from [1, yarn_factor] per batch. Exposes model to range of extrapolation ratios during training.

## Related

- [[sliding-window-attention]] — the `window` parameter in M2R models
- [[banded-swa]] — Banded Sliding Window Attention implementation
- [[sliding-window-attention]] — KV cache for sliding window attention
- [[m2r-architecture]] — M2R model architecture overview
- **RoPE** (Rotary Position Embedding) — half-split, cyclic window support
- **[[ssd-rope-research-summary]]** — SSD (Mamba-2) attention and RoPE interaction, intra-chunk vs inter-chunk positional encoding
