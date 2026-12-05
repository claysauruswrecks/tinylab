---
---
title: Huginn-0125
created: 2026-09-24
updated: 2026-09-24
type: entity
tags: [model, looped-transformer, recurrent-depth, cpu-native]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Huginn-0125

**Paper:** Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach (Geiping et al., arXiv:2502.05171, 2025)
**Code:** https://github.com/seal-rg/recurrent-pretraining
**Model:** https://huggingface.co/tomg-group-umd/huginn-0125

## Architecture

3.5B parameter looped Transformer using the sandwich pattern:
- **Prelude:** 2 unique layers
- **Core:** 4 shared blocks, looped R times
- **Coda:** 2 unique layers

## Training

- Trained on ~800B tokens on Frontier cluster
- R sampled from heavy-tailed log-normal–Poisson distribution (mean ~32)
- Truncated BPTT through depth
- Input re-injection at every loop step

## Test-Time Compute

At inference, R can exceed the training mean up to 64, giving effective depth ~100–130 unique-block applications.

## Early Exit

Adaptive early exit via second-order step-size criterion (Pappone et al., arXiv:2509.23314). KL-based exiting is noisy; second-order is more stable.

## System Notes

- Synchronize one R per microbatch so workers do not idle
- Treat low-R as a speculative draft and continue the same state into high-R verification
- Share KV across recurrence because the weights are the same

## See Also

- [[sandwich-looping]] — the architecture pattern
- [[looped-transformer]] — the broader concept
- [[test-time-compute]] — inference scaling
- [[input-reinjection]] — essential design detail
