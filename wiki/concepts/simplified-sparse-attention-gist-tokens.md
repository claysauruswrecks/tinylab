---
title: Simplified Sparse Attention via Gist Tokens (SSA)
created: 2026-11-10
updated: 2026-11-10
type: concept
tags: [sparse-attention, gist-tokens, chunked, long-context, stanford-2026, no-architectural-changes]
sources: [raw/articles/simplified-sparse-attention-gist-tokens.md]
confidence: medium
state: current
---
---
# Simplified Sparse Attention via Gist Tokens (SSA)

A sparse attention method that requires **no architectural changes**. Uses interleaved gist tokens for selective chunk unfolding during decoding.

## Mechanism

### Training:
- Interleave gist tokens at fixed positions in sequences
- Gist tokens attend only through preceding chunk gists (causal mask)
- Standard next-token loss — model learns to pack chunk info into gists
- No auxiliary loss, no new parameters, no architectural additions

### Inference:
1. Query scores all gist tokens (cheap — few gists)
2. Top-k gists selected
3. Corresponding raw chunks **selectively unfolded**
4. Query attends to unfolded raw tokens

### Hierarchical variant (H-SSA):
- Gists of gists → meta-gist tokens
- Coarse-to-fine selection at decode
- **Log-linear decoding complexity:** $O(\log n)$
- Compression ratios up to 32×

## Results

- Outperforms compression and inference-time sparse-attention baselines on LongBench
- Outperforms continued-pretrained full-attention model by **+5.7 points** in RAG
- **3.37× end-to-end decoding speedup** over Flash-Decoding
- 100% passkey retrieval accuracy at all context lengths and positions

## Relevance to M2R

Maps naturally to M2R's chunked architecture:
- Gist tokens summarize each chunk
- Top-k chunks get unfolded for detailed attention
- No architectural changes — works via continued pretraining
- Could augment M2R's linear attention (which carries state between chunks but has limited capacity)

## Caveats

- Inference-time mechanism (not a training-time layer replacement)
- Requires continued pretraining with gist tokens
- GPU-focused evaluation; CPU performance not reported

## Related

- [[linear-attention]] — M2R's current cross-chunk mechanism
- [[doc-isolation]] — state leakage across documents
- [[gated-deltanet-2]] — recurrent alternative for cross-chunk info
- [[sliding-window-attention]] — local mixing; SSA handles the global part
