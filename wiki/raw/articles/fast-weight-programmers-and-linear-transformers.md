---
source_url: https://arxiv.org/abs/2102.11174
ingested: 2026-10-06
sha256: placeholder
sha256: cc3b71e78bbbffde2246ea560ac4298fd49c1cbfc8330db70732af4bb50e7c0d
---
I'll compile a self-contained implementation-oriented report with primary-source links, exact update rules, and the variants an agent would actually code.# Fast Weight Programmers and Linear Transformers

Implementation-oriented research note for agent ingestion. Scope is the outer-product memory family: unnormalized linear attention, delta-rule fast weights, and gated descendants. Softmax attention and state-space models are treated only as relatives.

## 1. Core mechanism

A slow network emits keys, values, and a query. A fast matrix \(W \in \mathbb{R}^{d_v \times d_k}\) stores short-term associations. The write is an outer product; the read is a matrix-vector product.

Additive form (1991 ULTRA / 2020 linear attention):

\[
W_t = W_{t-1} + v_t \phi(k_t)^\top
\]

\[
y_t = W_t \phi(q_t)
\]

Delta-rule form (Widrow–Hoff, used in Schlag et al. 2021):

\[
\hat{v}_t = W_{t-1} \phi(k_t)
\]

\[
W_t = W_{t-1} + \beta_t (v_t - \hat{v}_t) \phi(k_t)^\top
\]

\[
y_t = W_t \phi(q_t)
\]

\(\phi\) is a non-negative feature map so the construction stays in the linear-attention family. \(\beta_t \in (0,1]\) is a learned, input-dependent step size. The delta rule writes the residual, so a repeated key overwrites rather than accumulates.

Equivalence: causal linear attention with kernel \(\kappa(a,b)=\phi(a)^\top\phi(b)\) is exactly this recurrence. Parallel training computes the same sum by associativity; inference keeps only \(W\).

Complexity per layer, sequence length \(N\), head dimension \(d\):

- Softmax attention: \(O(N^2 d)\) time, \(O(N d)\) KV cache.
- Linear / FWP: \(O(N d^2)\) time, \(O(d^2)\) state.
- Crossover favors the linear form when \(N \gg d\), or when the KV cache no longer fits cache.

## 2. What to implement

Minimum viable block for a 10 M CPU model:

1. Project input to \(q, k, v\) per head. Head dim 32–64 is enough at this scale.
2. Map \(k, q\) with \(\phi(x)=\mathrm{elu}(x)+1\) (Katharopoulos) or ReLU. Normalize \(\phi(k)\) if using the delta rule.
3. Maintain \(W\) as `float32`, shape `(heads, d_v, d_k)`. Initialize at 0.
4. Prefer the delta update over pure addition. Pure addition saturates and cannot correct a bad write.
5. Optional scalar or per-channel gate \(\alpha_t \in (0,1]\): \(W_t = \alpha_t W_{t-1} + \beta_t (v_t - \hat{v}_t)\phi(k_t)^\top\).
6. Training: chunk-wise scan, chunk size 64–256, state carried across chunks. Do not materialize an \(N \times N\) matrix.
7. Inference: pure recurrence, constant memory.

State size example: 8 heads, \(d=64\), \(W\) is \(8 \times 64 \times 64 \times 4\) bytes \(\approx 128\) KB. It stays in L2/L3 even when the 10 M parameter tensors are the dominant footprint.

## 3. Historical lineage

| Year | Work | Role |
|---|---|---|
| 1981 | von der Malsburg, dynamic links | Fast synapses for temporary binding; no learned controller |
| 1982 | Hopfield | Outer-product associative memory; same write algebra |
| 1982 | Feldman | Dynamic binding via fast weights |
| 1987 | Hinton & Plaut, "Using Fast Weights to Deblur Old Memories" | Slow plastic + fast elastic weights; temporary storage, no programmer |
| 1991-03-26 | Schmidhuber, tech report FKI-147-91 | Slow net programs fast weights by outer products of self-generated FROM/TO patterns. This is ULTRA |
| 1992 | Schmidhuber, Neural Computation 4(1):131–139 | Journal version of the 1991 report |
| 1993 | Schmidhuber, recurrent extension | "Internal spotlights of attention"; interference discussion |
| 2020 | Katharopoulos et al., ICML | Linear attention as an RNN; kernel feature map; \(O(N)\) recurrence |
| 2020–21 | Choromanski et al., Performers | Random-feature approximation of softmax; different goal |
| 2021 | Schlag, Irie, Schmidhuber, ICML | Formal equivalence to 1991 FWP; delta-rule update; DPFP kernel |
| 2021 | Irie et al. | Recurrence in both slow and fast nets |
| 2023 | Sun et al., RetNet | Retention (gated linear) as a parallelizable recurrence |
| 2023–24 | Yang et al., GLA | Data-dependent gate + hardware-aware chunk scan |
| 2024 | Yang et al., DeltaNet | Parallel training of the delta rule via Householder products |
| 2024–25 | Gated DeltaNet and hybrids | Decay plus delta rule; often 3:1 or 6:1 with a softmax layer |

Primary pages:

- 1991/1992 fast-weight paper: https://direct.mit.edu/neco/article/4/1/131/5620/Learning-to-Control-Fast-Weight-Memories-An
- Schmidhuber ULTRA note: https://people.idsia.ch/~juergen/1991-unnormalized-linear-transformer.html
- Hinton & Plaut 1987: https://ni.cmu.edu/~plaut/papers/abstracts/HintonPlaut87CogSciConf.fastWeights.html
- Katharopoulos et al. 2020: https://arxiv.org/abs/2006.16236
- Schlag et al. 2021: https://arxiv.org/abs/2102.11174
- Code for Schlag et al.: https://github.com/ischlag/fast-weight-transformers
- Recurrent FWP: https://arxiv.org/abs/2106.06295
- GLA: https://arxiv.org/abs/2312.06635
- DeltaNet: https://arxiv.org/abs/2406.06484
- Primer (Irie & Gershman, TMLR 2025): https://arxiv.org/abs/2508.08435

## 4. Update rules in implementable form

**Additive (baseline, weak retrieval).**

\[
S_t = S_{t-1} + \phi(k_t) v_t^\top, \quad z_t = z_{t-1} + \phi(k_t)
\]

\[
y_t = \frac{S_t^\top \phi(q_t)}{z_t^\top \phi(q_t) + \epsilon}
\]

The normalizer is the Katharopoulos denominator. Omit it only if \(\phi\) is already sum-normalized.

**Delta rule (preferred default).**

\[
\hat{v}_t = S_{t-1}^\top \phi(k_t)
\]

\[
S_t = S_{t-1} + \beta_t \phi(k_t) (v_t - \hat{v}_t)^\top
\]

Equivalent Householder form used by DeltaNet:

\[
S_t = S_{t-1}(I - \beta_t \phi(k_t)\phi(k_t)^\top) + \beta_t \phi(k_t) v_t^\top
\]

Normalize \(\phi(k_t)\) to unit length before the update, or absorb the scale into \(\beta_t\). \(\beta_t = \sigma(w^\top x_t)\) is enough for a small model.

**Gated delta (when length generalization matters).**

\[
S_t = \alpha_t S_{t-1}(I - \beta_t \phi(k_t)\phi(k_t)^\top) + \beta_t \phi(k_t) v_t^\top
\]

\(\alpha_t\) near 1 keeps history; near 0 clears the state. A scalar gate is cheaper than a per-channel gate and is the right first ablation on CPU.

## 5. Training and inference

Recurrent form is exact for causal models and is the inference path. It is also a correct training path at 10 M, because the sequential loop fits in cache and autograd through a few thousand steps is acceptable.

Chunk-wise form is the one to use if sequence length exceeds a few thousand:

- Split the sequence into chunks of size \(C\).
- Inside a chunk, compute the delta updates sequentially or with the Householder product identity from Yang et al. 2024.
- Carry \(S\) to the next chunk.
- \(C \in \{64, 128, 256\}\) balances recompute against sequential depth.

Do not backpropagate through a materialized attention matrix. The state \(S\) is the only recurrent tensor.

Numerical notes:

- Keep \(S\) in float32 even if weights are float16/bfloat16. Outer products accumulate error.
- Clamp \(\beta_t\) to \((0, 1]\). Values above 1 diverge.
- If keys are not normalized, the delta update can overshoot; unit-normalize \(\phi(k)\) first.

## 6. Small-CPU recipe (10 M, L3-resident)

Target: model weights plus optimizer state are the large tensors; the attention working set must not allocate \(O(N^2)\).

- Replace every attention block, or every block except the last, with gated delta FWP.
- 6–8 layers, \(d_\mathrm{model}=256\), 4–8 heads, head dim 32–64. Parameter count stays near 10 M with a small MLP ratio (2–4).
- Sequence lengths of 512–4096 are the regime where the linear form wins on CPU. Below ~256, blocked softmax is competitive and simpler.
- Chunk size 64. No custom kernel required in PyTorch CPU.
- Ablation order: additive, then delta, then scalar gate, then hybrid (one softmax layer at the middle and the end).
- Retrieval probe: multi-query associative recall with more keys than head dim. Delta should beat additive once the number of associations exceeds \(d\).

Hybrid pattern that transfers from larger models: 3–6 linear layers per softmax layer. At 10 M the gain is smaller; run the pure delta model first.

## 7. Failure modes

- Additive outer products cannot overwrite. Capacity collapses once stored associations exceed head dim (Schlag et al., synthetic retrieval).
- Missing \(\phi\) non-negativity makes the normalizer unstable.
- Unnormalized keys in the delta rule cause step-size blowups.
- Comparing against an unfused softmax on short sequences will not show a win. The advantage is memory traffic and long context, not FLOPs at \(N \approx d\).
- Random-feature softmax approximations (Performers) are a different method. They approximate \(\exp(q^\top k)\); they are not the 1991 programmer.

## 8. Related but distinct

- Mamba / S4: structured state-space recurrence, vector or diagonal state, not an outer-product associative memory. Useful hybrid partner, not a substitute for the delta write.
- Test-time training: treats the fast matrix as weights updated by gradient descent at inference. Squared-error TTT recovers the delta rule.
- Hopfield outer-product memory: same write algebra, no slow programmer, no sequence training.

## 9. Implementation checklist

- [ ] Causal delta FWP layer with per-head state \(S\).
- [ ] Feature map \(\phi\) and unit normalization of keys.
- [ ] Learned \(\beta_t\), clamped to \((0,1]\).
- [ ] Optional scalar decay \(\alpha_t\).
- [ ] Chunk-wise training path that matches the recurrent path numerically.
- [ ] Associative-recall unit test: write \(K\) pairs, query them, require exact recovery for \(K \le d\) and graceful failure beyond.
- [ ] Memory check: peak activation allocation independent of \(N\) except for the input buffer.
- [ ] Ablation log: additive vs delta vs gated delta at fixed parameter count.

## 10. Source index

- Schmidhuber 1992, Neural Computation: https://direct.mit.edu/neco/article/4/1/131/5620/Learning-to-Control-Fast-Weight-Memories-An
- Schmidhuber ULTRA summary: https://people.idsia.ch/~juergen/1991-unnormalized-linear-transformer.html
- Hinton & Plaut 1987: https://ni.cmu.edu/~plaut/papers/abstracts/HintonPlaut87CogSciConf.fastWeights.html
- Katharopoulos et al. 2020, arXiv:2006.16236: https://arxiv.org/abs/2006.16236
- PMLR version: https://proceedings.mlr.press/v119/katharopoulos20a.html
- Schlag, Irie, Schmidhuber 2021, arXiv:2102.11174: https://arxiv.org/abs/2102.11174
- PMLR version: https://proceedings.mlr.press/v139/schlag21a.html
- Reference code: https://github.com/ischlag/fast-weight-transformers
- Irie et al. 2021, recurrent FWP, arXiv:2106.06295: https://arxiv.org/abs/2106.06295
- Yang et al., GLA, arXiv:2312.06635: https://arxiv.org/abs/2312.06635
- Yang et al., DeltaNet, arXiv:2406.06484: https://arxiv.org/abs/2406.06484
- Irie & Gershman 2025 primer, arXiv:2508.08435: https://arxiv.org/abs/2508.08435
- Widrow & Hoff 1960 delta rule: the error-correcting instruction cited by Schlag et al. 2021

## See Also

- [[architecture-search-methodology]]
- [[linear-attention]]
- [[m2r-architecture]]
