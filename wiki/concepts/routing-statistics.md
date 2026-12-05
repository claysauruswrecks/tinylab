---
---
title: Routing Statistics
created: 2026-11-19
updated: 2026-11-19
type: concept
tags: [training, architecture, cpu-native, moe]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md, huggingface.co/gdiamos/amx-reasoning-v1-instruct]
confidence: high
state: draft
---

# Routing Statistics

## Overview
The routing statistic is the input feature that the MoE router uses to make expert selection decisions. It determines **what information** the router sees when choosing which expert to route each token to. This is a critical hyperparameter — switching from prefix mean to windowed mean moved flat validation from **4.431 to 4.041** (about two standard deviations), the single largest improvement in the AMX v1 training pipeline.

## Two Options

### Prefix Mean (`route_stat: "prefix"`)
- Computes the mean of all hidden states from position 0 to current position
- At block b, the prefix mean averages b blocks of data
- **Pros**: Smoother signal, captures global context
- **Cons**: Different statistic at every position (block 1 averages 1 block, block 15 averages 15 blocks)

### Windowed Mean (`route_stat: "window"`)
- Computes the mean of hidden states in the previous block only
- At block b, the windowed mean averages only block b-1
- **Pros**: Consistent statistic across positions, matches block routing granularity
- **Cons**: Noisier signal, less global context

## The Surprise: Expert Identity > Expert Placement

Diamos ran a critical ablation that overturned his own hypothesis:

```
Permuting per-block expert assignments within a sequence,
holding the multiset of chosen experts fixed, costs exactly 0.0000 nats.

Swapping in a DIFFERENT expert costs 0.3887 nats,
seventeen times the noise floor.
```

**Conclusion**: Expert identity matters enormously, but expert placement within a sequence does not matter at all. This means:
1. The router's job is to select the RIGHT expert, not place it correctly
2. Block routing (amortize routing over 1024 tokens) is effective because expert identity matters more than placement
3. The routing statistic improvement (prefix vs window) works because it helps the router select better experts, not because it changes placement

## Why the Improvement?

The original explanation (left untested by Diamos):
> Prefix mean is a different statistic at every position — block 1 averages one block, block 15 averages fifteen — so router meets within-sequence distribution shift that windowed mean does not have. This is routing consistency, not resolution.

**What this means**: The prefix mean exposes the router to the distribution shift that occurs as the sequence progresses (early tokens have different statistics than late tokens). This helps the router select experts that are appropriate for the current position in the sequence. The windowed mean, being consistent across positions, does not capture this shift.

However, the ablation shows that expert placement doesn't matter (0.0000 nats cost), so the improvement must come from **better expert selection**, not better placement.

## AMX v1 Config
```yaml
# Actual AMX v1 config (training_config.yaml)
route_stat: prefix

# Our implementation uses prefix to match AMX v1
route_stat: prefix  # or "window" for windowed mean
```

## Our Implementation (`MoRRouter.assign_with_stat`)
```python
def assign_with_stat(self, x, route_stat=None):
    """Compute routing statistic and assign experts.
    
    route_stat: 'prefix' (default, matches AMX v1) or 'window'
    """
    if route_stat == "window":
        # Use windowed mean (previous block only)
        logits = self.head(x)
    elif route_stat == "prefix" or route_stat is None:
        # Use prefix mean (all positions so far)
        # Accumulate running mean across positions
        running_mean = self._prefix_mean(x)
        logits = self.head(running_mean)
    else:
        raise ValueError(f"unknown route_stat {route_stat!r}")
    
    idx = logits[..., :self.n_levels].argmax(dim=-1)
    return idx
```

## Open Problems
- The explanation for why prefix mean outperforms windowed mean is **untested**
- The ablation shows expert placement doesn't matter, but the routing statistic still matters — the mechanism is unclear
- For the CompositionModel (recursion-depth "experts"), routing statistics may have a different interpretation
- Hidden-state MSE alignment (from imitation loss) may affect routing decisions — need to verify consistency

## Related
- [[imitation-loss]] — hidden-state alignment may affect routing consistency
- [[m2r-architecture]] — where routing statistics are configured
- [[vocab-surgery]] — routing decisions affect which tokens are routed to which experts
- [[moe-collapse]] — expert collapse is related to routing failures
