---
title: Gradient Death Fix — 2026-12-07
created: 2026-12-07
status: verified
---

# Gradient Death Fix — 2026-12-07

## Problem

Checkpoint 2140 (step 1400, 104M tokens) suffered 89.9% dead gradients in the looped blocks. Training could not resume.

## Root Causes (3 cascading)

### 1. Re-inject mechanism (PRIMARY)
The mean-pooled re-inject (`x + sigmoid(gate) * proj(mean(e))`) creates a gradient path that kills looped blocks. The `reinject_proj` weights adapted to the old direct-addition method. Disabling re-inject reduces dead gradients from 89.9% to 15.4% — same as a fresh model.

### 2. Layer 0 activation explosion (AMPLIFIER)
Layer 0 output has std=1040, which overwhelms the looped blocks. But this is secondary — disabling re-inject alone fixes the problem even with the exploding layer0.

### 3. Trained looped block weights (SECONDARY)
The looped block weights adapted to the broken computational graph. They are partially salvageable if layer0 and reinject are freshened.

## Test Results

| Test | Dead % | Explanation |
|------|--------|-------------|
| Original checkpoint 2140 | 89.9% | Baseline — all gradients dead |
| Disable re-inject | 15.4% | Same as fresh model |
| Fresh model | 15.2% | Baseline — only structural dead |
| Fresh layer0 + trained looped | 25.3% | Trained looped blocks partially broken |
| Fresh layer0 + reinject + trained looped | 15.2% | Identical to fresh — fully healthy |

## The Fix

Replace layer0 and reinject weights with fresh weights, keep trained looped blocks:

```python
# Load checkpoint
sd = checkpoint['model_state']

# Get fresh layer0 + reinject weights
fresh = CompositionModel(c, n_rounds=2, re_inject=True, logo=True)
fresh_sd = fresh.state_dict()

# Replace only layer0 and reinject
for k in fresh_sd:
    if k.startswith('layer0.') or k.startswith('reinject'):
        sd[k].copy_(fresh_sd[k])
```

Result: 15.2% dead — identical to fresh model. All looped blocks have gradients flowing. Training is resume-able.

## What Does NOT Work

- **p=0.0125 → p=0.50**: p has no effect on dead gradient %. Both fresh and checkpoint show identical dead % across all p values. The wiki's theory about p being the root cause is wrong for this architecture.
- **Freezing layer0**: Doesn't help — 25.3% dead. The trained looped blocks are still broken.
- **Disabling re-inject**: Works (15.4% dead) but loses the anchor signal. Not ideal for long-term training.

## Long-Term Fix

Replace the mean-pooled re-inject with **Attention Injection** from the Fully Looped Transformer (arXiv:2605.18797). This is the research-backed solution that prevents gradient death through softmax normalization of the injected signal. See `input-reinjection.md` for details.
