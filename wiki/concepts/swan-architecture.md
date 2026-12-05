---
title: SWAN Architecture
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, no-positional-encoding, length-extrapolation, emnlp-2025, hybrid-architecture]
sources: [raw/articles/swan-nope-swa-interleaving.md]
related: [sliding-window-attention, no-positional-encoding, m2r-architecture, hybrid-model, context-window-extension]
state: current
---
---
# SWAN Architecture

A decoder-only Transformer that interleaves NoPE (no positional encoding, global attention) and SWA-RoPE (sliding window + rotary positional encodings) layers to achieve robust length extrapolation without long-context training.

## Architecture pattern

1 NoPE layer + 3 SWA-RoPE layers, repeated throughout the network.

- **NoPE layers:** Unrestricted global attention, no positional encodings. Develop implicit positional awareness through the causal mask.
- **SWA-RoPE layers:** Fixed window of 512 tokens with RoPE. Bounded inter-token distances = bounded rotation angles = inherently robust to arbitrary sequence lengths.

## Results

- Trained on 1,024-token sequences
- NIAH scores at **16× training length** without any long-context training
- Robust at **32× training length** with logarithmic attention scaling
- Computationally efficient: lower training cost, higher throughput than standard Transformer
- Adaptable to existing pretrained models with minimal continued training

## Dynamic attention scaling

Logarithmic scaling function `log_a(a + n)` applied to NoPE layer attention logits during inference. Improves NIAH from 0.171→0.957 at 8K context (Llama-3.1-8B base).

## Source

EMNLP 2025, main track. ACL anthology 2025.emnlp-main.123.

## Relevance to M2R

SWAN formalizes the interleaving principle: local positional structure (SWA-RoPE) + global context integration (NoPE) is the winning pattern. M2R's hybrid (3 SWA + 3 Linear) already follows this pattern, with Linear layers serving the same role as NoPE layers (position-agnostic, unrestricted context).

## Additional Research (2026-11-04)

### NoPE Still Learns Positional Information

- **Haviv et al. (EMNLP 2022):** "Transformer Language Models without Positional Encodings Still Learn Positional Information." Causal transformers learn positional info from the causal mask alone, without explicit PE. Probing shows NoPos models acquire absolute position awareness comparable to learned embeddings by mid-layer.

- **Kazemnejad et al. (NeurIPS 2023):** "The Impact of Positional Encoding on Length Generalization in Transformers." Systematic comparison of 5 PE schemes. NoPE outperforms ALiBi, Rotary, and APE on length generalization tasks. Explicit PEs are not essential for decoder-only Transformers.

### How Hybrid NoPE Encodes Position

- **Dawes et al. (arXiv:2609.38109, Sep 2026):** "How Local Mixing Encodes Relative Position in Global NoPE Attention." Theoretical and empirical proof that SWA + NoPE global attention layers form a hybrid that implicitly encodes position via recency bias in the residual stream. This recency bias persists across long sequences, unlike the weak implicit signal from causal masks alone.

- **Zyphra Hybrid NoPE Models:** Combines SWA (local mixing) with NoPE global attention for natural extrapolation beyond training length. The position encoding is implicit, relative, and anchored to a length-independent local operation rather than to absolute sequence length.

### M2R's Hybrid NoPE Design

Our implementation places NoPE layers at the beginning of the layer stack (before SWA layers) in all model builders (Codi, Composition, SimCoT). This follows SWAN's 1:3 NoPE:SWA pattern but places NoPE first rather than interleaved. The rationale:
- NoPE at the start captures global structure early
- SWA layers refine local positional structure on top
- The residual stream accumulates both global (from NoPE) and local (from SWA) positional signals
- This matches the hybrid NoPE pattern validated by Dawes et al.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
