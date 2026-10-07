---
title: Fast Weight Programmers and Linear Transformers
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [linear-attention, fast-weight, delta-rule, outer-product, associative-memory, cpu-native, recurrent]
sources: [raw/articles/fast-weight-programmers-and-linear-transformers.md]
confidence: high
state: draft
related: [linear-attention, linear-attention-block, vectorized-linear-attention, sliding-window-attention, fast-weight-programmer-historical-lineage, recurrent-depth, muon-optimizer, context-language-models, test-time-compute]
---

# Fast Weight Programmers and Linear Transformers

Also known as: **FWP**, **outer-product memory**, **fast synapses**, **delta-rule attention**

## Overview

The fast weight programmer (FWP) is an outer-product associative memory where a slow network emits keys, values, and queries, and a fast matrix \(W \in \mathbb{R}^{d_v \times d_k}\) stores short-term associations. The write is an outer product; the read is a matrix-vector product. This is the mechanism that makes causal linear attention equivalent to a recurrent associative memory.

Complexity per layer, sequence length \(N\), head dimension \(d\):

- **Softmax attention:** \(O(N^2 d)\) time, \(O(N d)\) KV cache.
- **Linear / FWP:** \(O(N d^2)\) time, \(O(d^2)\) state.
- **Crossover** favors the linear form when \(N \gg d\), or when the KV cache no longer fits cache.

State size example: 8 heads, \(d=64\), \(W\) is \(8 \times 64 \times 64 \times 4\) bytes \(\approx 128\) KB. It stays in L2/L3 even when the 10 M parameter tensors are the dominant footprint.

## Update Rules

### Additive (baseline, weak retrieval)

\[
W_t = W_{t-1} + v_t \phi(k_t)^\top
\]

\[
y_t = W_t \phi(q_t)
\]

Pure addition saturates and cannot correct a bad write. The normalizer is the Katharopoulos denominator: \(z_t = z_{t-1} + \phi(k_t)\), output \(y_t = S_t^\top \phi(q_t) / (z_t^\top \phi(q_t) + \epsilon)\).

### Delta rule (preferred default)

\[
\hat{v}_t = W_{t-1} \phi(k_t)
\]

\[
W_t = W_{t-1} + \beta_t (v_t - \hat{v}_t) \phi(k_t)^\top
\]

The delta rule writes the residual, so a repeated key overwrites rather than accumulates. \(\beta_t \in (0,1]\) is a learned, input-dependent step size (e.g. \(\beta_t = \sigma(w^\top x_t)\)). Equivalent Householder form used by DeltaNet:

\[
W_t = W_{t-1}(I - \beta_t \phi(k_t)\phi(k_t)^\top) + \beta_t \phi(k_t) v_t^\top
\]

Normalize \(\phi(k_t)\) to unit length before the update, or absorb the scale into \(\beta_t\).

### Gated delta (when length generalization matters)

\[
W_t = \alpha_t W_{t-1}(I - \beta_t \phi(k_t)\phi(k_t)^\top) + \beta_t \phi(k_t) v_t^\top
\]

\(\alpha_t\) near 1 keeps history; near 0 clears the state. A scalar gate is cheaper than a per-channel gate and is the right first ablation on CPU.

## Feature Maps

\(\phi\) must be non-negative to stay in the linear-attention family:

- \(\phi(x) = \mathrm{elu}(x) + 1\) (Katharopoulos et al. 2020)
- \(\phi(x) = \mathrm{ReLU}(x)\) (Schlag et al. 2021)
- DPFP kernel (Schlag et al. 2021)

## Implementation Notes

- Maintain \(W\) as `float32`, shape `(heads, d_v, d_k)`. Initialize at 0.
- Prefer the delta update over pure addition.
- Training: chunk-wise scan, chunk size 64–256, state carried across chunks. Do not materialize an \(N \times N\) matrix.
- Inference: pure recurrence, constant memory.
- Clamp \(\beta_t\) to \((0, 1]\). Values above 1 diverge.
- If keys are not normalized, the delta update can overshoot; unit-normalize \(\phi(k)\) first.

## Failure Modes

- Additive outer products cannot overwrite. Capacity collapses once stored associations exceed head dim.
- Missing \(\phi\) non-negativity makes the normalizer unstable.
- Unnormalized keys in the delta rule cause step-size blowups.
- Comparing against an unfused softmax on short sequences will not show a win. The advantage is memory traffic and long context, not FLOPs at \(N \approx d\).
- Random-feature softmax approximations (Performers) are a different method.

## Related but Distinct

- **Mamba / S4:** structured state-space recurrence, vector or diagonal state, not an outer-product associative memory.
- **Test-time training:** treats the fast matrix as weights updated by gradient descent at inference. Squared-error TTT recovers the delta rule.
- **Hopfield outer-product memory:** same write algebra, no slow programmer, no sequence training.

## Implementation Checklist

- [ ] Causal delta FWP layer with per-head state \(S\).
- [ ] Feature map \(\phi\) and unit normalization of keys.
- [ ] Learned \(\beta_t\), clamped to \((0,1]\).
- [ ] Optional scalar decay \(\alpha_t\).
- [ ] Chunk-wise training path that matches the recurrent path numerically.
- [ ] Associative-recall unit test: write \(K\) pairs, query them, require exact recovery for \(K \le d\).
- [ ] Memory check: peak activation allocation independent of \(N\) except for the input buffer.
- [ ] Ablation log: additive vs delta vs gated delta at fixed parameter count.

## Related Pages

- [[linear-attention]] — the broader linear attention family
- [[linear-attention-block]] — V2Model's gated linear attention block
- [[vectorized-linear-attention]] — V1's vectorized version
- [[sliding-window-attention]] — SWA as a complementary pattern
- [[recurrent-depth]] — umbrella concept for time-looping
- [[fast-weight-programmer-historical-lineage]] — von der Malsburg → Schmidhuber → modern linear attention
