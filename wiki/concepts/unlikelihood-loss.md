---
---
title: Unlikelihood Loss for Repetition Suppression
created: 2026-11-20
updated: 2026-11-20
type: concept
tags: [training, repetition-suppression, loss-function, cpu-native]
sources: [arxiv.org/abs/2304.10611, arxiv.org/abs/2409.19877, arxiv.org/abs/2504.20131]
confidence: high
state: draft
---

# Unlikelihood Loss for Repetition Suppression

## Overview

Unlikelihood training (UL) is a training-time method for suppressing repetition in language models by applying higher loss to tokens that have already appeared in the context. Unlike post-hoc penalties (repetition penalty, LZ penalty), UL modifies the model parameters directly during training.

## How It Works (Welleck et al. / Li et al.)

Standard likelihood training minimizes:

    L_Likelihood = -log p(x_t | x_<t)

Unlikelihood training adds a penalty for negative candidate tokens:

    L_Unlikelihood = -alpha * sum_c log(1 - p(c | x_<t)) - log p(x_t | x_<t)

where:
- `alpha` controls the strength of the unlikelihood penalty
- `C` is the set of negative candidate tokens

### Token-level UL

Negative candidates are previous tokens within the ground truth:

    C^t = {x_1, ..., x_{t-1}} \ {x_t}

This penalizes the model for re-generating any token it has already produced in the sequence.

### Sequence-level UL

Negative candidates are duplicate n-grams that appear earlier in the sequence:

    C^t = {x_t} if (x_{t-i}, ..., x_{t+j}) appeared before position t-i

This targets multi-token repetition patterns (e.g., repeating "the the the" or entire paragraphs).

## Performance (from arXiv:2304.10611)

| Metric | Baseline | Token-level UL | Seq-level UL |
|--------|----------|----------------|--------------|
| Repeated Word Ratio | 40.55 | 34.46 | 39.17 |
| Repeated 4-Word Ratio | 0.017 | 0.013 | 0.013 |
| BLEURT | 0.501 | 0.512 | 0.509 |
| rep-128 | 0.795 | 0.390 | 0.366 |
| wrep-128 | 0.586 | 0.182 | 0.168 |

Token-level UL cuts token repetition by 51% with minimal quality impact. Sequence-level UL further cuts n-gram repetition by 90% but is 29x slower to compute (iterative n-gram checks).

## Training Cost

- Token-level UL: same cost as baseline (25s/100 steps vs 25s/100s)
- Sequence-level UL: 29x slower (729s/100 steps) due to iterative n-gram checks
- Block loss (generalization): 530s/100 steps

## Frontier: LZ Penalty (arXiv:2504.20131)

The LZ Penalty is an **inference-time** method (not training-time) that uses LZ77 compression codelengths to modulate logits. It achieves effectively zero degenerate repetitions with only 0.03-0.55% throughput slowdown on GPU.

Key insight: LZ penalty is surgical — it penalizes based on n-gram match length and recency, not just token frequency. This avoids the "common but essential token" problem that breaks frequency penalty on long generations.

**For our CPU training use case**: LZ penalty is relevant as an inference-time complement to training-time UL. It can be added as an optional post-processing step after sampling. Recommended hyperparameters: alpha=0.15, window=512, buffer=32. These work across models with minimal tuning.

## Contrastive Token Learning with Similarity Decay (CTSD)

arXiv:2409.19877 proposes a contrastive approach that modulates suppression based on attention weights and inter-token distances. Implemented at full traffic on Alibaba.com (8 multilingual sites).

## Relationship to AMX Paper

AMX used sampled softmax + SFT to handle repetition. Unlikelihood loss is a **better complement** to sampled softmax because:

1. It directly addresses the root cause (model assigns high probability to previously-seen tokens)
2. Token-level UL has no throughput overhead vs baseline
3. It can be combined with sampled softmax (different mechanisms: sampled softmax handles ghost tokens, UL handles repetition)

## Implementation Plan (Optional + Composable)

```yaml
# Optional UL config (all flags composable)
unlikelihood:
  enabled: false          # toggle UL on/off
  level: "token"          # "token" or "sequence" or "both"
  alpha: 0.1              # UL weight (same scale as imitation_lambda)
  window: 128             # lookback window for token-level UL
  ngram_range: [2, 4]     # n-gram range for sequence-level UL
  apply_during: "sft"     # "pretrain", "sft", or "both"
```

### Design Decisions

- **Token-level only** for CPU throughput (sequence-level is 29x slower)
- **Optional window**: limit UL to last N tokens to bound compute
- **SFT-only by default**: matches AMX recipe (SFT fixes repetition)
- **Composable with sampled softmax**: UL handles repetition, sampled softmax handles ghost tokens
- **Composable with imitation loss**: all three can run together for maximum quality (at cost)

## Implementation Status

✅ **Implemented in `composition_model.py::unlikelihood_loss`**

The method computes CE over all positions + token-level UL penalty. For each position t, it penalizes predicting tokens from the lookback window. Zero overhead: same forward+backward as baseline CE.

**API:**
```python
loss = model.unlikelihood_loss(
    idx, tgt, mask,
    unlikelihood_alpha=0.1,
    unlikelihood_level="token",
    unlikelihood_window=128,
)
```

**Config:**
```yaml
unlikelihood:
  enabled: false
  alpha: 0.1
  level: "token"
  window: 128
```

## Open Problems

- No empirical comparison of UL vs imitation loss for repetition suppression on CPU
- Token-level UL may interact poorly with sampled softmax (both modify logits)
- Sequence-level UL is too expensive for CPU training; needs optimized implementation
- No benchmark of UL + AMX vs AMX-only on our composition model

## Related

- [[sampled-softmax]] — AMX's primary repetition solution
- [[imitation-loss]] — DySI KL divergence for quality improvement
- [[adaptive-softmax]] — trains all vocab rows, eliminates ghost tokens
- [[l2-resident]] — why MoE routing matters on CPU
- [[repetition-basin]] — the phenomenon we are trying to escape
