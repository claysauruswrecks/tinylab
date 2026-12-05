---
---
title: M2R Mode Collapse Analysis
created: 2026-10-21
updated: 2026-10-21
type: concept
tags: [mode-collapse, training-diagnosis, amx-comparison, experiment-design, tiny-models]
sources: [tinylab/model/codi_model.py, tinylab/model/coconut_model.py, tinylab/model/core.py, tinylab/data/tokenizer.py, tinylab/data/dataset.py, tinylab/train/loop.py, tinylab/train/snapshot.py, tinylab/training/next_token.py, tinylab/config.py, wiki/entities/amx-reasoning-v1-instruct.md, wiki/raw/articles/outrageously-small-amx-lm-wiki-brief.md, wiki/concepts/reasoning-architecture-research-plan.md, wiki/concepts/coconut-latent-cot.md, wiki/concepts/tiny-lm-reasoning.md, wiki/concepts/greg-tiny-moe-reasoning.md, wiki/concepts/token-cues-for-reasoning.md]
confidence: high
state: current
---

# M2R Mode Collapse Analysis

## The Problem

The `grid-codi-base` model (d_model=256, n_layers=1, codi architecture) collapses to repeating a single high-value token `[12782]` at loss ~0.5, instead of learning meaningful next-token prediction.

## Root Cause

The model has insufficient capacity for the task. With only ~1.2M parameters (embedding + 1 encoder block + 1 decoder block + discovery head), it hits a representational ceiling and collapses to the simplest low-loss strategy: predict one token consistently.

### What is token `[12782]`?

It is a valid token ID in the 16,384-vocab model. It represents a PUA (Private Use Area) byte sequence >=256 that is invalid UTF-8. The tokenizer maps multi-byte sequences to PUA code points (0xF0000+), clamped to `[0xF0000, 0xF0000+511]`. Token `[12782]` is one of these high-value byte sequences.

### Why does it collapse?

With a 16,384-token vocab, random prediction loss = `log(16384) ~ 9.7`. At collapse, the model predicts one token with near-100% confidence, so loss = `log(2) ~ 0.69` (or lower if it gets lucky on the first few tokens in a sequence). The 0.5 loss means the model is very confident.

## Comparison with AMX

### What AMX did differently

Greg Diamos's AMX model (7.49M stored / 3.32M active params, d_model=256, 6 layers) achieved:
- Teacher-forced top-1: 43.4% after 4.91B tokens
- In-context copying: 93% at 259M tokens
- Positional shift: 90% at 259M tokens
- Two-digit addition: 47% at 259M tokens

### Key differences

1. **Architecture**: AMX uses 6 interleaved layers (lin/swa/swa/lin/swa/lin) with both sliding-window attention AND linear attention. Our `grid-codi-base` uses 1 encoder + 1 decoder block of SWA only. The AMX architecture has ~2.3x more layers and ~2x more active parameters.

2. **Training data**: AMX trained on 4.91B Nemotron tokens (curated, distilled from LLMs). We train on LittleCurriculum (79,543 sequences, 325M tokens per epoch, 5 epochs = 1.6B tokens). The data quality difference is enormous.

3. **Training tokens**: AMX trained 1,481 tokens per active parameter (overtrained by design). Our model trained ~20M total tokens with ~1.2M params = ~16 tokens per param. This is massively undertrained.

4. **Sampled softmax**: AMX used sampled softmax with unigram negatives, which is load-bearing for small vocab training. We use exact softmax.

5. **Three-stage training**: AMX pretrains (4.91B), then instruction SFT (250M), then QA SFT (250M). We do single-stage pretraining. The staging matters: pretrain learns representations, SFT teaches generation behavior.

### Why AMX works and we collapse

The AMX model has:
- More layers (6 vs 1+1)
- More active parameters (3.32M vs ~1.2M)
- Much more training data (4.91B vs 1.6B)
- Much higher tokens-per-parameter (1,481 vs ~16)
- Skill-isolated data mix (task_add, task_induct, task_shift as first-class components)
- Three-stage training pipeline

Our model collapses because it cannot represent the mapping from input to output with its current capacity. It is not a bug in the loss calculation or token presentation — those are correct. The model simply does not have enough parameters to learn the task.

## Why Coconut/CODI architectures need more capacity

Coconut and CODI architectures add latent token looping on top of a base encoder. The latent tokens are continuous thoughts that the model generates autoregressively. This adds:
- A decoder body (separate weights from encoder)
- Multiple latent steps (each is a full forward pass through decoder)
- Discovery head (in CODI)

The latent loop is powerful but requires the encoder to produce a good initial hidden state. A 1-layer encoder cannot produce a rich enough hidden state for the decoder to work with. This is why AMX's 6-layer hybrid (SWA + linear) is more effective than our 2-layer SWA-only encoder+decoder.

## Solution

### Immediate fix: increase model capacity

The minimum fix is to use the full AMX architecture:
- 6 layers, interleaved lin/swa
- d_model=256 (keep for AMX compatibility)
- n_layers=6
- window=256
- d_state=32 (for linear attention)
- Use the hybrid architecture (3 SWA + 3 linear)

This will give us ~3.32M active parameters, matching the AMX model's capacity.

### Long-term: curriculum learning + better data

1. Start with simpler tasks (induction, copying) before moving to arithmetic
2. Use skill-isolated data mix (task_add, task_induct, task_shift as first-class components)
3. Consider three-stage training: pretrain → instruction SFT → task-specific SFT
4. Use sampled softmax to handle the 16k vocab tail

### Experiment design

See the companion document: `m2r-mode-collapse-experiment-design.md`

## See Also

- [[m2r-mode-collapse-experiment-design]] — Experiment design to confirm hypotheses
- [[amx-reasoning-v1-instruct]] — AMX model card and architecture
- AMX paper analysis (no wiki page exists for outrageously-small-amx-lm)
- [[coconut-latent-cot]] — Coconut latent-CoT architecture
- [[tiny-lm-reasoning]] — Tiny LM reasoning constraints
- [[reasoning-architecture-research-plan]] — Full research plan for reasoning architecture
- [[token-cues-for-reasoning]] — Token cues for reasoning elicitation
