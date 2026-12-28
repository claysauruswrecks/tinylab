---
source_url: local ingest (no URL recorded)
ingested: 2026-11-27
sha256: 22530d5df5dc94bf0085a56157356501be9521c9786c8ec59d59fd3ad6cad0e0
---
# SSD Attention and RoPE — Research Summary

## Overview

This article documents the research on how RoPE (Rotary Positional Encoding) and YaRN (context extension) interact with SSD (Structured State Space Duality) attention, the Mamba-2 chunkwise algorithm used in our model's LoGo global branch.

## SSD Architecture Primer

SSD (Transformers are SSMs, Dao & Gu 2024, arXiv:2405.21060) reformulates a selective SSM as a quadratic attention-like form:

```
M = L ∘ (C B^T)    where    L_ij = a_i × ... × a_{j+1}    for i >= j
```

The two key differences from standard attention:
1. No softmax normalization
2. A data-dependent mask `L` (decay factors) replaces positional encoding

The **SSD algorithm** splits the sequence into chunks:
- **Intra-chunk**: full quadratic attention within each chunk (O(C²) per chunk)
- **Inter-chunk**: SSM state passing between chunks (O(N²) per step)

The mask `L` acts as a **data-dependent positional encoding** — the decay factor `a_{i:j}` encodes relative position between tokens. This is the core insight: **SSD doesn't need RoPE by itself** because the decay mask already provides position-awareness.

## Research Findings on RoPE in Hybrid Models

### Nemotron-H (NVIDIA, 8B/56B)

- 4 attention layers out of 52 (7.7%) among 56 total
- 24 Mamba-2 layers, 28 MLP layers
- **Explicitly tested RoPE vs. NoPE** with attention layer ratio of 8%
- Results (840M parameter model, 4K→16K extension):

| Seq | RoPE | RoPE Base | WinoGrande | PIQA | HellaSwag | ARC-E | ARC-C | Avg |
|-----|------|-----------|------------|------|-----------|-------|-------|-----|
| 4K   | no   | —         | 56.2       | 70.84| 52.13     | 55.01 | 26.79 | 52.19|
| 4K   | yes  | 10K       | 55.8       | 71.71| 52.30     | 55.43 | 26.71 | 52.39|
| 16K  | no   | —         | 56.83      | 72.31| 53.86     | 56.52 | 27.65 | 53.43|
| 16K  | yes  | 10K       | 54.62      | 71.49| 53.17     | 56.23 | 27.56 | 52.61|
| 16K  | yes  | 500K      | 54.7       | 71.38| 50.42     | 54.29 | 26.79 | 51.52|

**Conclusion**: "Hybrid models do not need position embeddings, and may perform better without them on long contexts." They went with **NoPE**.

### Jamba 1.5 (AI21)

- Originally had no RoPE (Mamba layers carried position information)
- Later added RoPE to attention layers for better long-context generalization
- This was a refinement based on long-context evaluation

### Kimi Linear

- Sets `rope=none` on its MLA (Multi-Latent Attention) layers
- Rationale: SSM layers supply position information

### "Hybrid Architectures for Language Models" (2025)

- Confirms "explicit positional information is redundant in hybrids"
- Recommends **NoPE** when a SSM layer comes first in the architecture
- Cites Park et al. (2024), Lieber et al. (2024), Waleffe et al. (2024)

### TransXSSM (arXiv:2506.09507)

- Proposes **Unified RoPE** for hybrid Transformer+SSM models
- Applies the same rotation to Q,K (attention) and C,B (SSM)
- Goal: consistent positional encoding across both module types
- Shows that RoPE can be applied to SSM layers without sacrificing linear-time inference

## SSD Intra-Chunk RoPE

Our model uses a **high attention ratio** (not just 7% sparse attention like Nemotron-H). The SWA and LoGo layers are the primary positional mechanism. So RoPE is needed here.

### How SSD Intra-Chunk RoPE Works

In the SSD chunkwise algorithm:
1. The sequence is split into chunks of size C (default 64)
2. **Intra-chunk**: Q/K/V are projected and RoPE is applied within each chunk
3. **Inter-chunk**: SSM state passing connects chunks — no RoPE needed here

The positions used for intra-chunk RoPE are `0..C-1` (relative within the chunk), not absolute positions. This is always in-distribution because:
- The chunk size C (64) is much smaller than any training context
- Intra-chunk attention never sees positions beyond the chunk boundary
- Inter-chunk position information flows through the SSM state (the `L` mask decay)

### Implications for YaRN/NTK

**YaRN/NTK extrapolation is NOT needed for the SSD intra-chunk branch** because:
- Intra-chunk positions are always `0..C-1` (well within training context)
- The chunk size (64) is the effective "context" for intra-chunk attention
- No extrapolation beyond training length occurs within a chunk

**However, the `rope_base` value still matters** because:
- The SWA local branch uses absolute positions and needs extrapolation support
- Consistent `rope_base` across all attention layers ensures uniform positional semantics
- The model learns positional representations that span both branches

## Our Implementation

### LoGoAttention

The LoGoAttention block has two branches:
- **Local (SWA)**: Standard chunked sliding window attention with RoPE. Uses config's `rope_base`, YaRN, and NTK routing.
- **Global (SSD)**: Mamba-2 chunkwise attention. Uses config's `rope_base` with **plain RoPE** (no YaRN/NTK).

The SSD branch applies RoPE to Q/K within each chunk using positions `0..C-1`. The `rope_base` is read from the config (`self._c.rope_base`), not hardcoded.

### Key Code Path

```python
# In LoGoAttention._ssd_forward():
rope_base = 10000.0
if self._c is not None:
    rope_base = getattr(self._c, "rope_base", 10000.0)
q_c_rope = self._rope_single(q_c, q_pos, rope_base)
k_c_rope = self._rope_single(k_c, q_pos, rope_base)
```

### Standalone SSD Class

The standalone `SSD` class in `ssd.py` also reads `rope_base` from config and supports YaRN/NTK routing (for cases where it might be used directly). It uses `_should_apply_yarn()` to decide whether to apply YaRN based on `extension_mode`.

## Recommendations

1. **Keep `rope_base` from config** in both SWA and SSD branches — this ensures consistent positional semantics.
2. **No YaRN/NTK on SSD intra-chunk** — positions are always within chunk boundary.
3. **YaRN/NTK on SWA branch** — needed for extrapolation beyond training context.
4. **For 128K training**: Use `rope_base = 5,000,000` (matching Amazon's Mamba2-primed models) because our SWA layers carry the full positional burden.
5. **Consider NoPE for future hybrids** if we increase the Mamba-2 layer ratio above 40-50%.

## References

- SSD / Mamba-2: arXiv:2405.21060 (Dao & Gu, 2024)
- Nemotron-H: arXiv:2501.13503 (NVIDIA, 2025)
- YaRN: arXiv:2309.00071 (Peng et al., 2023)
- TransXSSM: arXiv:2506.09507 (2025)
- Hybrid Architecture Study: arXiv:2510.04800 (2025)
- "An Empirical Study of Mamba-based Language Models": arXiv:2406.07887

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
