---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: 075917f58668ff6e13a7a4ec0e83705ce72f4283cf04ca133526b6034b1bbd0a
---
# SWAA: Sliding Window Attention Adaptation for FA-Pretrained Models

Source: arXiv 2025, published EMNLP 2026

Authors: ACL anthology 2026.emnlp-main.2275 (related, see also SWAA main paper)

## Problem

Naively applying SWA to models pretrained with full attention (FA) causes catastrophic long-context performance collapse due to training-inference mismatch. No single strategy recovers performance; synergistic combinations are required.

## Five strategies (synergistic combinations)

1. **FA Decode (temporal selection):** Apply SWA only during prefilling, switch to full attention during autoregressive decoding. Inspired by "read casually, think carefully" — humans scan passages quickly then think deeply to formulate answers.

2. **Keep first k tokens (sink preservation):** Retain attention to the first k tokens (attention sinks). Extends StreamingLLM — retains KV cache of sink tokens during decoding AND customizes FlashAttention-2 kernel to accelerate prefilling via SWA mask (not just cache-level).

3. **Interleave FA/SWA layers (spatial selection):** Mix full-attention and SWA layers (e.g., SWA on layers [1,3,5,...]). Gemma-2 uses SWA on odd layers; Gemma-3 uses SWA on layers [5,11,17,...].

4. **Chain-of-Thought (CoT):** Extended generation ("thinking") during decoding compensates for insufficient contextual information gathered during SWA-constrained prefilling. Particularly synergistic with FA Decode.

5. **Fine-tuning with SWA:** Lightweight SWA-aware supervised fine-tuning on long-context data.

## Key finding

Individual methods are **insufficient** — only specific synergistic combinations effectively recover long-context performance. The paper identifies optimal SWAA configurations for diverse scenarios achieving **30–100% inference speedups** with acceptable quality retention.

## SWAA vs SWA alone

SWAA is a toolkit for adapting FA-pretrained models to SWA. It requires neither costly retraining nor architectural modifications. It is a plug-and-play set of recipes.

## Relevance to M2R

SWAA's FA Decode strategy (SWA prefill, FA decode) could be explored for M2R's SWA layers — the SWA layers handle prefill efficiently, then the Linear layers (position-agnostic) handle decode with full effective context.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
