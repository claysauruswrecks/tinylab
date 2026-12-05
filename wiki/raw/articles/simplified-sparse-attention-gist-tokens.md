---
title: Simplified Sparse Attention via Gist Tokens
created: 2026-11-10
ingested: 2026-11-10
sha256: 687c16ed90298e4030cdeb2eefbc5e7464964121c387fcb71252c75c22a1d42b
---
# Simplified Sparse Attention via Gist Tokens (SSA)

**arXiv: 2604.20920v2** [cs.LG], 26 Jun 2026
**Authors:** Yuzhen Mao, Michael Y. Li, Emily B. Fox (Stanford)
**Code:** https://github.com/yuzhenmao/simplified-sparse-attention/

## Abstract

A simpler approach to sparse attention that requires **no architectural changes**. Interleaves gist tokens during continued pretraining, then uses them to perform sparse attention during decoding.

## Mechanism

### Training (continued pretraining):
- Interleave gist tokens at fixed positions in sequences
- Gist tokens use an attention mask restricting what they can attend to
- Standard next-token loss — the model learns to pack each chunk's important info into the gist tokens
- No auxiliary loss, no new parameters, no architectural additions

### Inference (selective unfolding):
1. Query scores all gist tokens (cheap — few gists)
2. Top-k gists selected
3. Corresponding raw chunks **selectively unfolded** (reintroduced)
4. Query attends to unfolded raw tokens

### Hierarchical variant (H-SSA):
- Gists of gists → meta-gist tokens
- Coarse-to-fine selection at decode
- **Log-linear decoding complexity:** $O(\log n)$
- Compression ratios up to 32×

## Results

- On LongBench: consistently outperforms compression and inference-time sparse-attention baselines
- In RAG: outperforms continued-pretrained full-attention model by **+5.7 points**
- **3.37× end-to-end decoding speedup** over Flash-Decoding
- Passkey retrieval: 100% accuracy across all context lengths and positions (up to 50K words on Qwen2-7B, 40K words on Llama3.2-1B)

## Relevance to M2R

- Chunk-local processing + learned mechanism for identifying which earlier regions deserve attention
- Gist tokens could augment M2R's chunked linear attention (which carries state between chunks but has limited capacity)
- Selective unfolding maps naturally to M2R's chunk architecture: gist tokens summarize each chunk, top-k chunks get unfolded for detailed attention
- No architectural changes needed — works with existing models via continued pretraining

## See Also

- [[architecture-search-methodology]]
- [[linear-attention]]
- [[m2r-architecture]]
