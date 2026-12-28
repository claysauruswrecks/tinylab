---
source_url: local ingest (no URL recorded)
ingested: 2026-11-27
sha256: 3f1931b31f2d80f0bbcee198639f4e56aa725f84f438b92e7b8ddd9f6aed7e9a
---
# ProLong: How to Train Long-Context Language Models (Effectively)

Source: arXiv 2410.02660 (Oct 2024), published ACL 2025 main track as "How to Train Long-Context Language Models (Effectively)"

Authors: Tianyu Gao, Alexander Wettig, Howard Yen, Danqi Chen — Princeton Language and Intelligence

## Recipe

- **Stage-1:** 20B tokens at 64K sequence length, initialized from Llama-3-8B-Instruct
- **Stage-2:** 20B tokens at 512K sequence length
- **RoPE base:** 8×10⁶ (64K) → 1.28×10⁸ (512K) — reset between stages
- **LR schedule:** Reset at each stage boundary (1e-5 with 10% warmup, cosine decay to 1e-6)
- **Data mixture:** 30% code repos, 30% books, 3% textbooks, 37% ShortMix (27% FineWeb-Edu, 27% FineWeb, 11% Wikipedia, 11% StackExchange, 8% Tulu-v2, 8% OpenWebMath, 8% ArXiv)
- **Stage-2 data mixing:** Code repos split 50% at 512K/50% at 64K; Books split 17% at 512K/83% at 64K; Textbooks at 512K only
- **Batch size:** 4M tokens (stage-1), 8M tokens (stage-2)
- **SFT:** UltraChat, 1B tokens, LR=2e-5, batch=4M
- **Disable cross-document attention** — improves both short and long context performance
- **Final model:** ProLong-8B (128K eval) and ProLong-8B-512K (512K eval)

## Key Findings

1. **Training longer than target helps:** Training at 512K improved 64K eval on every metric (Recall 98.5 vs 95.0, RAG 56.9 vs 56.4, Re-rank 32.9 vs 28.0, ICL 79.2 vs 78.8).
2. **RoPE base tuning is critical:** Using the original Llama-3 base (5×10⁵) degrades performance. Dynamic NTK suggests 4×10⁶ for 64K, but 8×10⁶ is better. For 512K, Dynamic NTK suggests 64×10⁶, but 128×10⁶ and 256×10⁶ are also good.
3. **Only-long-data hurts:** Training only on long-context data degrades both long and short context performance. Optimal mix: 60% long data + 40% short data.
4. **Short SFT data is enough:** Using only short instruction datasets for SFT yields strong long-context performance.
5. **Hypothesis for why longer helps:** A document of length n×d has (n-1)(d-1) more dependencies of distance d than n documents of length d.

## RoPE Base Ablation (64K training)

| RoPE Base (×10⁶) | Recall | RAG | Re-rank | ICL | QA | Summ. | Avg LC | Avg SC |
|---|---|---|---|---|---|---|---|---|
| 0.5 | 25.8 | 37.0 | 4.4 | 73.8 | 17.5 | 16.3 | 29.1 | 65.0 |
| 4.0 | 81.3 | 47.8 | 18.2 | 76.5 | 31.8 | 36.3 | 48.7 | 65.3 |
| 8.0 | 96.0 | 54.9 | 29.4 | 73.9 | 35.7 | 37.9 | 54.6 | 65.5 |

## RoPE Base Ablation (512K training)

| RoPE Base (×10⁶) | Recall | RAG | Re-rank | ICL | QA | Summ. | Avg LC | Avg SC |
|---|---|---|---|---|---|---|---|---|
| 64 | 98.8 | 57.8 | 30.4 | 82.2 | 38.2 | 38.3 | 57.6 | 68.3 |
| 128 | 98.8 | 57.4 | 30.7 | 80.0 | 40.4 | 38.8 | 57.7 | 68.6 |
| 256 | 98.8 | 56.8 | 33.8 | 79.8 | 37.9 | 39.7 | 57.8 | 68.4 |

## Relevance to M2R

ProLong is the definitive reference for staged context extension training. Our current training config is missing all three critical elements:

1. **No RoPE base reset** between stages (we keep rope_base=10000)
2. **No LR schedule reset** between stages
3. **No short data mixing** in long stages

The ProLong paper shows that training at progressively longer sequences with a **reset RoPE base** and **reset LR schedule** is the standard recipe. They train at 512K to improve 64K eval — suggesting our 8k→16k→32k ramp should use increasing RoPE bases at each stage.

The RoPE base scaling follows: for a target length L, use base ≈ 10⁶ × (L / 64K). So for 8K: ~1.25×10⁶, for 16K: ~2.5×10⁶, for 32K: ~5×10⁶, for 64K: ~10×10⁶.

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
