---
source_url: local ingest (no URL recorded)
ingested: 2026-11-27
sha256: 7565d16a4eed76eead0a9275b8f6c230c32900c09b0bf3c951d13b339dcd38e4
---
# GrowLength: Accelerating LLMs Pretraining by Progressively Growing Training Length

Source: arXiv 2310.00576 (Oct 2023), submitted to ICLR 2024

Authors: Hongye Jin, Xiaotian Han, Jingfeng Yang, Zhimeng Jiang, Chia-Yuan Chang, Xia Hu

## Method

Progressively increases the training length throughout the pretraining phase:

- Starts with a sequence length of 128 tokens
- Progressively grows to 1024 tokens (or target length)
- Maintains a constant total token count across all settings
- The length grows continuously throughout pretraining (not staged)

## Results

Training time per step scales with sequence length:
- seq=128: 0.18 seconds per step
- seq=1024: 0.60 seconds per step (3.3x slower)

GrowLength requires significantly less total training time than training at fixed 1024 for the same number of tokens, while achieving comparable or better performance.

## Key Insight

Pretraining LLMs with shorter sequences is much faster than training with longer sequences. Transitioning from shorter to longer sequences does not induce a loss jump and preserves the degradation trend. The efficiency gain comes from training with shorter sequences optimizing resource utilization.

## Relevance to M2R

GrowLength is the simplest form of sequence length scheduling — continuous growth during pretraining. Our staged training (8K→16K→32K) is a hard-switch variant.

GrowLength's key contribution: **no RoPE base adjustment** — they train at the same RoPE base throughout, relying on the model's ability to adapt to longer contexts. This is the same approach we use.

The paper shows this works for small models (transformer-based LLMs). For our composition model, the question is whether continuous growth or staged hard-switch gives better results.

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
