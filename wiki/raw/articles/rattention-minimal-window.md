---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: 294f3c5b7287182aeed278d1b0ddf4018dd8d9157716c6e1eee929c2b6198701
---
# RATTENTION: Minimal Sliding Window Size with Residual Linear Attention

Source: arXiv 2506.15545, 2025

## Key insight

The performance degradation when reducing SWA window size stems from an intrinsic limitation: ensuring `number_of_layers × window_size ≥ context_length` is an inadequate heuristic. RATTENTION addresses this by integrating a **Residual Linear Attention (RLA)** module to capture information from out-of-window tokens.

## Architecture

- **SWA layer:** Standard sliding window attention with configurable window size (tested down to w=512).
- **RLA module:** Specialized linear attention model that captures "residual tokens" beyond the immediate SWA window.

The RLA module provides two advantages:
1. Preserves the constant-memory property crucial for efficient decoding with SWA.
2. Lessens over-reliance on positional embeddings for length extrapolation, yielding markedly better zero-shot length generalization vs SWA alone.

## Results

- Pretraining at 3B and 12B scales
- Window size of **just 512** consistently matches full-attention model performance across diverse settings
- Superior Pareto tradeoff between performance and efficiency vs current models (Gemma-2, Mistral use conservative w=4096)
- Enhanced long-context performance on RULER benchmark
- Specialized Pallas kernel implementation maintains training speeds comparable to SOTA approaches
- Open-sourced Pallas kernels and model code

## Relevance to M2R

RATTENTION shows that a small window (512) can match full attention when paired with the right residual mechanism. For M2R, this suggests the SWA layers could use smaller windows (current w=256) if paired with a residual linear component, potentially freeing more capacity for the Linear attention layers.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
