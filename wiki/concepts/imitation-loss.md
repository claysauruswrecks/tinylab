---
title: Imitation Loss (DySI)
created: 2026-11-19
updated: 2026-12-28
type: concept
tags: [training, exposure-bias, imitation, cpu-native]
sources: [arxiv.org/abs/2301.13753, raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Imitation Loss (DySI)

## Overview
Dynamic Scheduled Sampling with Imitation Loss (DySI) — a unified approach to exposure bias mitigation that combines curriculum-based scheduled sampling with an imitation loss that makes the self-generated decoder behave indistinguishably from the teacher-forced decoder.

## Source
**Dynamic Scheduled Sampling with Imitation Loss for Neural Text Generation** (Lin, Jwalapuram, Joty, 2023, arXiv:2301.13753)

## How It Works

### 1. Two Modes, Same Parameters
The decoder runs in two modes with shared parameters θ:
- **Teacher-forced (TF) mode**: Input = ground truth tokens y<t. Output = expert distribution P_θtf(yt|y<t, x)
- **Operative (OP) mode**: Input = mixed tokens ŷ<t (ground truth + teacher predictions). Output = learner distribution P_θop(yt|ŷ<t, x)

### 2. Dynamic Scheduler (Accuracy-Based, Not Step-Based)
Instead of decaying ε based on training steps, DySI computes schedule per-instance:
1. Run TF mode on target sequence y
2. Greedily sample predictions ỹ = argmax P_θtf(yt|y<t, x)
3. Compute training-time accuracy: Acc(y, ỹ) = (Σ 1(yt = ỹt)) / T
4. Sample N positions to replace: N ~ β·U(0, Acc(y, ỹ)·T)
   - β ∈ [0,1] controls sampling strength
   - Random uniform selection (not high-confidence) avoids confirmation bias
5. Replace N random positions with ỹt tokens → mixed input ŷ<t

### 3. Two Loss Terms
```
L(θ) = L_MLE + α · L_imitation

L_MLE = -Σ_t log P_θop(yt|ŷ<t, x)          # Standard MLE on mixed input
L_imitation = Σ_t D_KL(P_θtf(yt|y<t, x) || P_θop(yt|ŷ<t, x))  # KL divergence between TF and OP distributions
```
Where α controls the relative weight of imitation loss.

### 4. Key Properties
- **θ_tf = θ_op**: Same parameters for teacher and learner (not a separate teacher network)
- **Soft supervision**: KL divergence uses full output distributions, not just token-level one-hot targets
- **Behavior cloning**: The operative decoder learns to match the teacher-forced decoder's behavior regardless of input source
- **Parallel training**: All decoding steps trained in parallel (masked autoregressive), no autoregressive sampling during training

## Why It Matters for Tiny LMs
1. **Exposure bias is catastrophic at small scale**: The AMX v1 base model enters a repetition basin within ~5 free-running tokens. At 3M active params, the model has no capacity to "recover" from its own mistakes.
2. **Soft distribution matching > hard token matching**: The teacher-forced decoder assigns higher probability to plausible tokens (synonyms, related concepts) even when it predicts the wrong exact token. The KL divergence captures this richer signal.
3. **Dynamic schedule adapts to learning progress**: Easy examples get more self-generated tokens early; hard examples stay teacher-forced longer. No manual ε decay schedule needed.

## Our Implementation (`CompositionModel.imitation_loss`)
```python
def imitation_loss(self, x, t, route_stat=None, use_hidden_mse=False):
    # Teacher-forced pass (full sequence)
    h_tf, logits_tf = self.body_with_hidden(x, None)
    dist_tf = F.log_softmax(logits_tf, dim=-1)  # P_θtf(yt|y<t, x)
    
    # Operative pass with teacher predictions as input
    y_pred = logits_tf.argmax(dim=-1)  # ỹ = argmax P_θtf
    h_op, logits_op = self.body_with_hidden(y_pred, None)
    dist_op = F.log_softmax(logits_op, dim=-1)  # P_θop(yt|ŷ<t, x)
    
    # KL divergence: D_KL(P_θtf || P_θop)
    imitation = F.kl_div(dist_op, dist_tf, reduction='batchmean')
    
    # Optional hidden-state MSE alignment
    if use_hidden_mse:
        hidden_mse = F.mse_loss(h_op, h_tf)
        return imitation, hidden_mse
    
    return imitation
```

## Open Problems
- **Hidden-state MSE**: Not in the original DySI paper. Inspired by recent work on representational alignment (Hidden-Align, Teacher-Student Alignment). Adds a second regularization term: MSE between TF and OP hidden states.
- **Route stat consistency**: When `route_stat='prefix'` or `'windowed'`, the MoRRouter may produce different routing decisions for TF vs OP passes. Need to verify routing is deterministic given the same input.
- **Alpha scheduling**: The original paper uses fixed α. Should α decay as training progresses (more self-generated tokens → less need for imitation)?
- **Computational cost**: Imitation loss requires two forward passes per step (TF + OP), roughly 4x slowdown. **Not suitable for high-throughput training**. The original AMX paper did NOT use imitation loss — it used sampled softmax + SFT.
- **Throughput impact**: Benchmarked at B=1, T=8192: baseline 25,164 tok/s → KL-only 6,529 tok/s (74% drop). To meet 20k tok/s target, disable imitation loss (`imitation_lambda: 0.0`).

## Related
- [[scheduled-sampling]] — the curriculum learning approach DySI builds on
- [[exposure-bias-literature-review]] — the train-test discrepancy DySI addresses
- [[repetition-basin]] — the pathology DySI aims to prevent
- [[adaptive-softmax]] — another fix for vocabulary issues
- [[routing-statistics]] — routing decisions affect TF vs OP consistency
