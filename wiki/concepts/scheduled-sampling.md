---
title: Scheduled Sampling
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [training, exposure-bias, curriculum-design]
sources: [analysis/exposure-bias-literature-review.md, concepts/imitation-loss.md]
related: [exposure-bias-literature-review, imitation-loss, repetition-basin]
confidence: high
state: current
---

# Scheduled Sampling

## Overview

Scheduled Sampling (Bengio et al. 2015, arXiv:1506.03099) is a curriculum-learning method that mitigates **exposure bias** — the mismatch between training on ground-truth tokens (teacher forcing) and inference on self-generated tokens. It gradually transitions the model from teacher-forced inputs to its own predictions during training.

## Core idea

At each timestep, feed the ground-truth token with probability `epsilon` and the model's own prediction with probability `1 - epsilon`. `epsilon` decays from 1.0 toward a minimum over training steps:

- `epsilon = 1.0` → standard teacher forcing.
- `epsilon = minimum` → approximates free-running training.

Key insights from the paper:
- Flipping the coin **per-token** beats per-sequence (consecutive errors amplify early in training).
- Linear, exponential, and inverse-sigmoid decay schedules all work.

## Variants

- **Professor Forcing** (Goyal et al. 2016, arXiv:1610.09038): adversarial domain adaptation that makes hidden states indistinguishable between teacher-forced and free-running modes. Targets the root cause (hidden-state shift), not just the input token.
- **DySI** (Lin & Joty 2023, arXiv:2301.13753): dynamic scheduled sampling with an **imitation loss**. The schedule is based on training *accuracy*, not steps, and a KL term makes the self-generated decoder imitate the teacher-forced decoder. See [[imitation-loss]].
- **Flipped Classroom** (2022, arXiv:2210.08959): the *opposite* curriculum — start at 0% teacher forcing and increase it. Outperformed scheduled sampling on six chaotic dynamical systems.

## Why it matters for tiny LMs

Exposure bias is catastrophic at small scale. The AMX v1 base model enters a **repetition basin** within ~5 free-running tokens — at 3M active params there is no capacity to recover from its own mistakes. Scheduled sampling (and its successors) is the standard training-time countermeasure. See [[repetition-basin]].

## What happened in tinylab (V34/V35)

tinylab implemented scheduled sampling at 10%→50% (epsilon 0.9→0.5) in FastSimCoT V34/V35. **It did not solve collapse.** The GRU reached val loss 0.8208 (best of all experiments) but still collapsed to raw byte IDs during autoregressive inference.

Why it failed: the minimum epsilon of 0.5 means the model saw ground truth half the time to the end, so it never learned to recover from its own errors on the majority of timesteps. The literature suggests the minimum should go toward 0. This is documented in [[gru-sequence-loss-collapse-analysis]] and [[exposure-bias-literature-review]].

## Deriving an implementation

```python
def scheduled_sampling_input(targets, model_logits, epsilon):
    """Per-token mix of ground truth and model prediction.
    targets: [B, T] ground-truth ids; model_logits: [B, T, V]."""
    pred = model_logits.argmax(dim=-1)                 # model's own choice
    use_gt = torch.rand(targets.shape, device=targets.device) < epsilon
    inputs = torch.where(use_gt, targets, pred)        # per-token coin flip
    return inputs                                       # shift right + embed
```

The decay schedule for `epsilon` (linear / exponential / inverse-sigmoid) is the main hyperparameter. DySI removes it by tying the schedule to accuracy instead of steps.

## See Also

- [[exposure-bias-literature-review]] — full literature review: Bengio, Professor Forcing, DySI, Flipped Classroom
- [[imitation-loss]] — DySI's imitation-loss extension of scheduled sampling
- [[repetition-basin]] — the collapse pathology these methods prevent
- [[gru-sequence-loss-collapse-analysis]] — tinylab's scheduled-sampling experiment