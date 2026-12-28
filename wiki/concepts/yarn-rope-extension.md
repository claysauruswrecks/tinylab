---
title: YaRN RoPE Extension
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [architecture, attention, context-window, long-context]
sources: [concepts/context-window-extension.md, raw/articles/randomized-yarn.md, raw/articles/resonance-rope.md]
related: [context-window-extension, no-positional-encoding, sliding-window-attention, banded-swa]
confidence: high
state: current
---

# YaRN RoPE Extension

## Overview

YaRN (**Ya**rn **R**oPE **E**xtensio**N**, Peng et al. 2023, ICLR 2024) is the most widely adopted method for extending a model's context window beyond its training length. It combines **NTK-by-parts** frequency rescaling with an **attention temperature** factor to counteract the distribution shift caused by long inputs. Used in LLaMA 3.1.

## Core mechanism

YaRN applies a dimension-wise ramp across RoPE frequencies:

- **Low dims (high frequency):** no interpolation — preserve local positional precision.
- **High dims (low frequency):** full position interpolation — extend the range.
- **Middle dims:** linear ramp between the two.

On top of the rescaling, YaRN multiplies attention logits by a temperature to keep the softmax entropy stable at longer lengths:

```
sqrt(1/t) = 0.1 * ln(s) + 1
```

where `s = target_length / train_length` is the extension factor.

## Key results

- Extended LLaMA 7B from its training length to **128K** with **10× fewer tokens** than prior methods.
- Most widely adopted extension method (LLaMA 3.1).
- Requires fine-tuning for best results; the training-free variant is Dynamic NTK.

## Relation to other methods

| Method | Training free | Max extension | Short-context retention |
|--------|--------------|---------------|------------------------|
| PI | yes | ~8× | n/a |
| Dynamic NTK | yes | ~16× | ~90% |
| **YaRN** | no | 32× | ~79% |
| LongRoPE2 | no | 64× | 98.5% |

YaRN sits between Dynamic NTK (training-free, weaker) and LongRoPE2 (stronger retention, more compute). See [[context-window-extension]] for the full comparison table.

## M2R implementation

M2R routes YaRN through the `extension_mode` config field in `ModelConfig`:

- `auto` (default): applies only if `yarn_factor > 1.0`.
- `both`: applies at training and inference (matches YaRN, GeNE, CLEX, Resonance RoPE).
- `inference`: applies only at inference — equivalent to YaRN's **Dynamic Scaling** (Section 3.3), which recomputes `s = max(1, l'/L)` per forward pass.

The `_should_apply_yarn()` helper in `tinylab/model/swa.py` routes based on mode and `torch.is_grad_enabled()`. The NTK-by-parts ramp itself is `rope_with_ntk_by_parts()` in `tinylab/model/rope.py` (GPT-OSS / Torchtitan reference, `beta_slow=1.0, beta_fast=32.0`, computed in log-space).

## Deriving an implementation

```python
import math

def yarn_ramp(dim, d_model, s, beta_slow=1.0, beta_fast=32.0):
    """Per-dimension interpolation factor for YaRN / NTK-by-parts.
    Returns scale w in [0,1]; 1 = full interpolation, 0 = keep original."""
    # wavelength of this dimension relative to context
    wavelen = 2 * math.pi / base_theta(dim, d_model)
    # ramp between beta_fast (keep) and beta_slow (interpolate)
    if wavelen < 2 * math.pi * beta_fast:
        return 0.0            # high freq: preserve
    if wavelen > 2 * math.pi * beta_slow:
        return 1.0            # low freq: full interpolation
    return (wavelen / (2*math.pi) - beta_fast) / (beta_slow - beta_fast)

def yarn_rescale(pos, d_model, s, temp=None):
    """Apply YaRN rescaling to positions, optional attention temperature."""
    scale = torch.tensor([yarn_ramp(d, d_model, s) for d in range(d_model // 2)])
    # interpolate positions toward 1.0 for the ramped dimensions
    pos_new = pos / (1 + scale * (s - 1))
    if temp is not None:
        pass  # multiply attention logits by 1/temp before softmax
    return pos_new
```

## Improvements from recent work

- **Randomized YaRN** (EMNLP 2026): combines YaRN with randomized position sampling and a length curriculum. See [[randomized-yarn]].
- **Resonance RoPE** (ACL 2024 Findings): refines interpolation for out-of-distribution positions during training. See [[resonance-rope]].
- **Batch-wise Random Scaling** (GeNE): sample the scale factor from `[1, yarn_factor]` per batch to expose the model to a range of extrapolation ratios.

## See Also

- [[context-window-extension]] — the parent page: PI, NTK, Dynamic NTK, LongRoPE, and more
- [[no-positional-encoding]] — the competing mask-only approach (SWAN)
- [[sliding-window-attention]] — bounded local attention that pairs with RoPE extension
- [[banded-swa]] — M2R's single-SDPA sliding window implementation