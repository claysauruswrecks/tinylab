---
title: Training NaN Debugging
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [training, stability, optimization, mixed-precision]
sources: [concepts/l3-cache-optimization.md, queries/6m-klpo-littlecurriculum-playbook.md, research-logs/final-composition-checkpoint-inspection.md]
related: [l3-cache-optimization, looped-transformer, mixed-precision, cpu-native-training]
confidence: medium
state: draft
---

# Training NaN Debugging

## Overview

A systematic procedure for finding and fixing NaN (and Inf) losses and gradients during training. NaNs are the most common hard training failure: the loss becomes `nan`, gradients stop flowing, and the run is wasted unless caught early. This page collects the concrete NaN observations and remedies from tinylab runs.

## Where NaNs come from in tinylab

1. **Low-precision underflow.** fp16 training produced NaN loss from unstable gradient underflow (L3-cache optimization work). fp32 and bf16 avoided it. See [[l3-cache-optimization]].
2. **Deep unrolled loops.** Looped / weight-shared transformers unroll the same block K times. Gradients through a long unrolled chain can explode or vanish, producing NaN — especially when training for depths beyond the stable regime. This is why [[depth-generalization]] and [[fixed-point-convergence]] link here: halting and depth extrapolation change the effective loop depth and thus the gradient path.
3. **RL / MC estimators.** In KLPO-style training, a NaN loss can come from stale or degenerate Monte-Carlo records.

## Remedies observed

| Symptom | Remedy | Source |
|---------|--------|--------|
| Loss NaN in KLPO | refresh MC records, raise beta to 0.2, clip grads | [[6m-klpo-littlecurriculum-playbook]] |
| fp16 NaN loss | switch to bf16/fp32, or reduce LR / add grad clip | [[l3-cache-optimization]] |
| Suspected dead gradients | audit gradient flow per block | [[2026-12-13-final-composition-checkpoint-inspection]] |

## A debugging ladder

1. **Confirm it is real.** Print `loss.item()` and check `torch.isnan(loss)` / `torch.isinf(loss)` every step for the first few hundred steps.
2. **Localize the first NaN.** Register backward hooks (or use `torch.autograd.set_detect_anomaly(True)`) to find the first op that emits NaN/Inf. Anomaly mode is slow — use it only to localize, then disable.
3. **Check the forward pass.** NaN in the forward usually means overflow in an activation (exp, softmax, division by ~0) or a bad init. Check for `inf` in logits before the softmax.
4. **Check the precision.** If fp16, try bf16 (wider exponent) or fp32. Underflow in fp16 is a leading cause.
5. **Clip gradients.** `torch.nn.utils.clip_grad_norm_(params, max_norm)` before the optimizer step caps exploding gradients from deep loops.
6. **Check the loop depth.** For looped models, confirm the unroll count K and that the halting threshold (`fp_thresh`) is not pushing the model into an unstable deep regime. See [[fixed-point-convergence]].
7. **Audit gradient flow.** Verify every block receives nonzero gradients; dead gradients upstream of a NaN are a different bug (structural), not a precision one.

## Deriving a NaN guard

```python
def train_step(model, batch, optimizer, scaler=None):
    optimizer.zero_grad(set_to_none=True)
    loss = model(**batch)
    if not torch.isfinite(loss):
        # skip the update, log the step, and optionally lower LR / refresh buffers
        log_nonfinite(step, loss.item())
        return None
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
    optimizer.step()
    return loss
```

Skipping non-finite updates prevents a single bad batch from poisoning the weights, but a *rising* rate of non-finite steps means the root cause (precision, LR, or loop depth) is still unfixed.

## Related tinylab evidence

- **Gradient-flow audit:** the final composition checkpoint inspection reported 0 NaN gradients and confirmed all blocks receive gradients — the healthy baseline to compare against.
- **Dead vs NaN:** a separate failure mode is *dead* gradients (structural zeros, e.g. the first `d=256` rows of `in_proj` with `logo=True`) — those do not produce NaN but silently starve parameters. Distinguish the two before debugging.

## See Also

- [[l3-cache-optimization]] — fp16 NaN loss observation
- [[looped-transformer]] — unrolled loops as a NaN source
- [[fixed-point-convergence]] — halting threshold and effective loop depth
- [[depth-generalization]] — training beyond stable depth
- [[cpu-native-training]] — precision and stability settings for CPU runs