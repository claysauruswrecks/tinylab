---
source_url: local ingest (no URL recorded)
ingested: 2026-09-30
sha256: 0432452e51f7a6e75d238e88a7edaa8c5247c4a0d7d90338ae5d9705320f091b
---
I'll pull canonical paper/repo links and a few implementation details so the wiki page is complete enough for an agent to implement from.# Entropy-Vector Steering and Related Activation Control

**Wiki type:** implementation + literature map  
**Audience:** Hermes / research agents implementing inference-time LLM control  
**Primary artifact:** https://github.com/LuxiaSL/entropy-vector  
**Companion scale/transport repo:** https://github.com/LuxiaSL/metabasis  
**Source posts:** https://x.com/kataletheia/status/2104395761543008402 · https://x.com/kataletheia/status/2105026311454634082  
**License (primary repo):** MIT  
**Status:** unofficial synthesis of public README + related papers. Not a peer-reviewed paper. Reproduce before treating numbers as ground truth.

---

## 1. Purpose for an implementing agent

Build **label-free steering vectors** from differentiable output functionals (entropy, EOS mass, repetition mass, logit margin), inject them into the residual stream at decode time, and **orthogonalize** secondary vectors against the entropy direction so entropy/temperature-like side effects can be removed.

This is useful when you want:

- a temperature-like knob that acts in representation space, not only on logits
- EOS / length control and repetition control as separate axes
- a way to *clean* other steering vectors (honesty, style, refusal, etc.) of entropy contamination
- a construction that does not require contrast pairs or human labels

---

## 2. Core idea

A steering vector \(v\) is the **band-limited residual-stream gradient of mean next-token entropy**, computed on the model’s own sampled continuations.

No positive/negative prompts. No temperature-labeled pairs. The model generates text; entropy of those generations is backpropagated into a chosen decoder residual site; the raw gradient is projected onto a mid-rank covariance subspace and normalized.

Claimed properties from the repo README:

- \(+v\) raises per-token entropy; \(-v\) lowers it
- effect is **not** well-fit by a global logit temperature rescale (\(R < 0.9\) on Llama-3.2-3B)
- comparable entropy change to a 640-pair temperature-contrast vector, with far less data
- cosine to \(v\) predicts other vectors’ entropy side effects
- Gram-Schmidt against \(v\) removes that side effect and was rated more fluent in 8/8 comparisons (repo claim; only for their functionals)

---

## 3. Notation

| Symbol | Meaning |
|---|---|
| \(h_{n,t}\) | residual stream **entering** decoder layer `site`, sequence \(n\), position \(t\) |
| \(z_{n,t}\) | logits at \(t\) (predict token \(t+1\)) |
| \(p_n\) | prompt length |
| \(T_n\) | total length |
| \(G_n\) | generated positions \(p_n \ldots T_n-1\) |
| \(H(\cdot)\) | Shannon entropy in nats |
| \(N\) | sequences used for gradient \(g\) (default 20) |
| \(M\) | disjoint sequences used for covariance \(\Sigma\) (default 60) |
| \(\alpha\) | dimensionless steering strength |
| `median_resid_norm` | scale stored in `v.json` |

---

## 4. Construction algorithm (implement this)

Reference implementation: `egv.py` in https://github.com/LuxiaSL/entropy-vector

### 4.1 Sample on-policy continuations

- Prompts cycle through `prompts.txt`
- Sampling: temperature \(0.7\), top-p \(0.9\), max 512 new tokens, `--seed 0`
- Apply chat template if the tokenizer has one
- Resample if fewer than 2 generated tokens
- Split into disjoint sets: \(N=20\) for \(g\), \(M=60\) for \(\Sigma\)

Why on-policy: later work on contrastive steering (ROAST) finds teacher-forced pairs are distributionally shifted vs rollouts. Same issue applies here. Prefer the model’s own decode distribution when building \(g\).

**Scale variant (metabasis):** for models up to Llama-3.1-405B they replayed a **fixed web-text corpus** (no sampling) for \(g\) and \(\Sigma\), then validated with finite differences. Use this when sampling 80 long rollouts is too expensive.

### 4.2 Re-forward and define the functional

Re-run each continuation in one teacher-forced forward pass. For entropy:

\[
S_n = \frac{1}{|G_n|} \sum_{t \in G_n} H(\mathrm{softmax}(z_{n,t}))
\]

\[
H(p) = -\sum_i p_i \log p_i
\]

### 4.3 Backprop to residual stream

Freeze weights. Backprop \(S_n\) to \(h_{n,t}\). Average over generated positions, then over sequences:

\[
g = \frac{1}{N}\sum_n \frac{1}{|G_n|}\sum_{t\in G_n} \frac{\partial S_n}{\partial h_{n,t}}
\]

Each sequence is weighted equally, not by length. Save raw \(g\) as `raw_entropy`.

### 4.4 Covariance band

Pool residuals from the \(M\) sequences:

\[
\Sigma = \mathrm{Cov}(h_{m,t}), \quad m\in M,\; t\in G_m
\]

Center, `ddof=1`. Eigendecompose. Keep eigenvectors at **ranks 16..255** (0-indexed, descending). That is 240 directions. Form \(U\).

Default band is **not tuned per model** in the public recipe.

### 4.5 Project and normalize

\[
v = \frac{U U^\top g}{\|U U^\top g\|}
\]

Save as `v.npz["entropy"]`. Also save 3 random projections in the same band as controls (`rand1..3`).

### 4.6 Diagnostics to log (`v.json`)

- `agree`: fraction of per-sequence projected gradients with positive inner product vs \(U^\top g\)
- `pairwise_cos`: mean cosine among projected per-sequence gradients
- `band_fraction`: \(\|U^\top g\| / \|g\|\)
- `median_resid_norm`: scale for steering
- pairwise cosines among functionals

---

## 5. Other functionals (same pipeline)

Request via `--functional`. Each is a scalar computed on generated (or near-generated) positions, then differentiated w.r.t. \(h\).

| Name | Definition (repo) | Typical use |
|---|---|---|
| `entropy` | mean \(H(\mathrm{softmax}(z_t))\) on \(p..T-1\) | diversity / peakedness |
| `eos` | \(\log \sum_{e\in\mathrm{EOS}} P(e \mid z_t)\) on \(p-1..T-2\) | length / stop |
| `repmass` | \(P(\text{next} \in \mathrm{ids}[0..t] \mid z_t)\) on \(p-1..T-2\) | repetition |
| `margin` | top-1 minus top-2 log-prob of \(z_t\) on \(p-1..T-2\) | confidence |

Repo observation: `margin` \(\approx -v_{\text{entropy}}\) with \(\cos \approx -0.91\) on Llama-3.2-3B and \(0.90\)–\(0.95\) on Llama-3.1-8B, Qwen2.5-7B, Gemma-3-27B. Treat that as a pre-registered-style prediction to re-check.

When `entropy` is included, also save orthogonalized forms `*_perp`.

---

## 6. Gram-Schmidt purification

This is the content of the follow-up post.

Given unit entropy vector \(v\) and any other functional vector \(u\):

\[
u_\perp = \frac{u - (u\cdot v)\,v}{\|u - (u\cdot v)\,v\|}
\]

Same for a repetition vector. Use \(u_\perp\) at steer time if the target concept should **not** move entropy or repetition.

Caveat from the author: purification does **not** always mean “cleaner.” Some desired vectors *are* entropy or repetition. Only orthogonalize when that effect is contamination.

Repo claim to re-test: for their other same-pipeline vectors at \(|\alpha|\le 0.1\), entropy change \(\approx \cos(u,v)\) times \(v\)’s entropy change (sign included). Orthogonalization removed the entropy shift.

Do **not** assume this holds for arbitrary external CAA/RepE vectors until measured.

---

## 7. Inference-time hook

Add a scaled unit vector only on **generated** positions (KV-cache decode, sequence length 1):

```python
dv = alpha * median_resid_norm * torch.from_numpy(v_entropy)

def hook(_m, args, kwargs):
    h = args[0]
    if h.shape[1] == 1:
        h = h + dv.to(h)
    return (h,) + args[1:], kwargs

decoder_layers(model)[site].register_forward_pre_hook(hook, with_kwargs=True)
```

Suggested sweep: \(\alpha \in \{\pm 0.03, \pm 0.1, \pm 0.3\}\).

Repo qualitative notes:

- \(\alpha = +0.03\): human-indistinguishable from unsteered
- \(\alpha = +0.3\): looks like higher-temperature sampling
- Llama-3.2-3B, \(\alpha=+0.1\): about \(+0.197\) nats/token vs ~0 for random-band controls

Metabasis success filter (21 models): ordered dose response, sign change, effect outside random-band at all doses, coherence \(\ge 0.45\). 20/21 passed; Mixtral-8x7B failed at high dose. Effect sizes at \(\alpha=+0.3\): \(+0.03\) to \(+2.12\) nats/token.

---

## 8. Default sites used in the README

| Model | Site / depth |
|---|---|
| Llama-3.2-3B-Instruct | 14 / 28 |
| Llama-3.1-8B-Instruct | 16 / 32 |
| Qwen2.5-7B-Instruct | 21 / 28 |
| Gemma-3-27B-IT | 36 / 62 |
| DeepSeek-V2-Lite-Chat | 22 / 27 |

CLI:

```bash
uv sync
uv run egv.py --model meta-llama/Llama-3.2-3B-Instruct --site 14 --out v.npz
```

Outputs: `v.npz`, `v.json`.

---

## 9. Implementation checklist for a Hermes agent

1. Load frozen causal LM; pick a mid-depth decoder residual pre-hook site.
2. Sample \(N+M\) continuations (or replay a fixed corpus for large models).
3. Teacher-force those tokens; compute functional(s); `retain_grad` on residual `h`.
4. Average grads over generated positions and sequences → \(g\).
5. Estimate \(\Sigma\) on held-out residuals; keep evecs ranks 16–255; project \(g\).
6. Unit-normalize. Store `median_resid_norm`.
7. If multiple functionals: Gram-Schmidt later ones against entropy (and optionally repmass).
8. Steer only during decode (`seq_len==1`), not on the prompt prefills unless you have a reason.
9. Validate against **same-band random vectors**, not against “no intervention” only.
10. Check that steered logit change is not just \(z \mapsto z/T\) (fit a temperature; demand \(R\) well below 1).
11. Measure side effects: trigram repeat rate, mean length, EOS rate, coherence/fluency, task accuracy.
12. If importing an external concept vector, report \(\cos(u,v_{\text{entropy}})\) and compare \(u\) vs \(u_\perp\).

### Practical pitfalls

- Backprop through full-vocab entropy is memory-heavy. Compute entropy in fp32 logits; keep model in bf16 on CUDA as the repo does.
- Do not include prompt tokens in \(G_n\) for entropy.
- EOS/repmass windows are shifted (`p-1..T-2`) relative to entropy. Copy that unless you re-derive.
- MoE / MLA models (DeepSeek-V2-Lite, Mixtral) need extra hook care. Mixtral was the metabasis failure case at high dose.
- Band `[16,256)` can exceed model width on tiny models; clamp to `d_model-1`.
- Orthogonalizing a vector that *should* change entropy will kill the intended effect.

### Minimal evaluation suite

- Per-token entropy vs \(\alpha\) (must be monotone through the origin)
- Random-band controls at matched norm
- Temperature-fit \(R^2\) on \(\Delta z\)
- Trigram repetition and unique-token rate
- Mean generated length / EOS rate
- Fluency or judge coherence
- Optional: compare vs CAA built from high-T vs low-T rollouts (the repo’s 640-pair baseline)

---

## 10. How this differs from nearby methods

| Method | How the vector is built | Needs labels? | What it controls |
|---|---|---|---|
| ActAdd | activation difference of one prompt pair | prompts only | specified contrast |
| CAA | mean difference over many pairs | contrast set | specified behavior |
| RepE / LAT | PCA of contrast differences | contrast set | concept direction |
| ITI | probe-selected attention-head directions | labeled Q/A | truthfulness etc. |
| EAST | entropy-**weighted average** of pre-decision states | logged agent rollouts | agent action entropy |
| EnSToM | ordinary vector × entropy **scalar** | usually yes | when to apply steering |
| MELBO | optimize early \(\theta\) to max later \(\|\Delta h\|\) | no | unknown latent behaviors |
| FishBack / GrAInS | gradient / IG pullback of a target | usually a concept or pair | chosen objective |
| **Entropy-vector** | \(\nabla_h\) of output entropy, then cov-band project | no | token entropy, plus other functionals |

EAST is the most common false synonym. EAST weights activations by entropy. This method differentiates entropy.

---

## 11. Related work map (exhaustive-enough reflinks)

### 11.1 Primary sources

- Repo: https://github.com/LuxiaSL/entropy-vector
- Scale / transport: https://github.com/LuxiaSL/metabasis
- Author: https://x.com/kataletheia
- Announcement: https://x.com/kataletheia/status/2104395761543008402
- Purification follow-up: https://x.com/kataletheia/status/2105026311454634082
- Author GitHub: https://github.com/LuxiaSL

### 11.2 Foundational steering

- Subramani, Vedantam, Peters. *Extracting Latent Steering Vectors from Pretrained Language Models*. ACL Findings 2022. https://aclanthology.org/2022.findings-acl.48/
- Turner, Thiergart, Udell, Mini, MacDiarmid. *Activation Addition: Steering Language Models Without Optimization* (ActAdd). https://arxiv.org/abs/2308.10248 · HTML https://arxiv.org/html/2308.10248v4
- Zou et al. *Representation Engineering: A Top-Down Approach to AI Transparency* (RepE). https://arxiv.org/abs/2310.01405 · code https://github.com/andyzoujm/representation-engineering
- Rimsky / Panickssery et al. *Steering Llama 2 via Contrastive Activation Addition* (CAA). https://arxiv.org/abs/2312.06681 · HTML https://arxiv.org/html/2312.06681v4
- Li, Patel, Viégas, Pfister, Wattenberg. *Inference-Time Intervention* (ITI). NeurIPS 2023. https://arxiv.org/abs/2306.03341
- IBM activation-steering library (CAA + conditional steering): https://github.com/IBM/activation-steering
- Unified eval: *A Unified Understanding and Evaluation of Steering Methods*. https://arxiv.org/html/2502.02716v2
- Surveys: https://arxiv.org/html/2502.17601v1 · https://arxiv.org/html/2502.19649v5
- Primer: https://mbrenndoerfer.com/writing/activation-steering
- Unsupervised overview: https://learnmechinterp.com/topics/unsupervised-steering-vectors/

### 11.3 Entropy-aware control

- Rahn, D’Oro, Bellemare. *Controlling Large Language Model Agents with Entropic Activation Steering* (EAST). https://arxiv.org/abs/2406.00244 · HTML https://arxiv.org/html/2406.00244 · HF https://huggingface.co/papers/2406.00244
- EnSToM: entropy-**scaled** steering for topic maintenance. https://arxiv.org/html/2505.16526
- Helix / tethered reasoning: decouple entropy from hallucination via manifold steering. https://arxiv.org/html/2602.17691v1
- STARS: Stiefel multi-path activation steering vs temperature sampling. https://arxiv.org/html/2601.22010v1
- AEM: adaptive entropy modulation for agentic RL (entropy gradients in policy space, not residual steering). https://arxiv.org/html/2605.00425v1

### 11.4 Unsupervised / label-free discovery

- Mack & Turner. MELBO original writeup: https://www.greaterwrong.com/posts/ioPnHKFyy4Cw2Gr2x/ · https://turntrout.com/mechanistically-eliciting-latent-behaviors
- Later MELBO/CPE line: https://arxiv.org/abs/2606.29604
- MELBO-ortho (many orthogonal vectors, similar effect): https://github.com/alexander-turner/TurnTrout.com/blob/main/website_content/i-found-greater-than-800-orthogonal-write-code-steering.md
- SteerCLR (unsupervised contrastive bank of vectors): https://openreview.net/forum?id=y3bTy8ao1N
- LessWrong unsupervised LoRA search: https://www.lesswrong.com/posts/T64JQFZ5NwSzx4mJu/unsupervised-discovery-of-steering-vectors
- Visual Sparse Steering / label-free SAE steering: https://arxiv.org/abs/2506.01247 · https://arxiv.org/html/2506.01247v1

### 11.5 Gradient / Fisher / functional pullbacks

- GrAInS: contrastive Integrated Gradients → steering directions. https://arxiv.org/html/2507.18043v1
- FishBack: pullback Fisher geometry; concept-probability gradient as covector. https://arxiv.org/html/2605.17231v1
- Steering Vector Fields: local \(\nabla_h f(h)\) instead of one global vector. https://arxiv.org/html/2602.01654
- DiffuSteer: sample steering vectors from a conditional distribution. https://www.sciencedirect.com/science/article/abs/pii/S0925231226019636
- Towards Understanding Steering Strength. https://ar5iv.labs.arxiv.org/html/2602.02712

### 11.6 Orthogonalization, disentangle, side-effect control

- *Disentangling Steering Vectors* (SAE on instance-level diffs). https://arxiv.org/abs/2609.07037
- GEMS: Gram-Schmidt for multi-semantic superposition. https://arxiv.org/html/2606.19946v1
- SKOP: key-orthogonal projections to stop attention rerouting. https://arxiv.org/html/2605.06342v1
- Angular steering / directional ablation as 90° rotation. https://arxiv.org/pdf/2510.26243
- Open-ended steering collapse into repetition: *Beyond Multiple Choice*. https://arxiv.org/html/2505.24859v3
- Alignment steering without coherence collapse. https://arxiv.org/html/2604.08169v2
- ROAST: rollout-based on-distribution contrastive pairs. https://www.researchgate.net/publication/400856043_ROAST_Rollout-based_On-distribution_Activation_Steering_Technique

### 11.7 Geometry / residual stream context

- Residual-stream spectral geometry. https://www.networkscienceinstitute.org/publications/dynamics-of-the-transformer-residual-stream-coupling-spectral-geometry-to-network-topology
- Angle–norm decomposition of steering. https://arxiv.org/html/2606.06735v2
- Value / confidence axes in residual space. https://arxiv.org/html/2606.17056v1

Use EAST, ActAdd, CAA, RepE, MELBO, FishBack, and the two Luxia repos as the default citation core in any writeup.

---

## 12. Suggested research extensions (agent-sized)

1. **Replace the fixed band** with a learned or energy-thresholded subspace. Test whether ranks 16–255 are a coincidence of \(d_{\text{model}}\).
2. **Natural-gradient version:** precondition \(g\) with the softmax Fisher pullback (FishBack) instead of Euclidean projection onto \(\mathrm{range}(U)\).
3. **Compare EAST vs entropy-gradient** on the same agent task: action-entropy vs token-entropy.
4. **Purify public CAA libraries** (honesty, refusal, sycophancy) against \(v_{\text{entropy}}\) and report fluency / task metrics.
5. **Joint orthonormal frame:** entropy, repmass_perp, eos_perp as an explicit control basis; sweep coefficients independently.
6. **Cross-model transport** via metabasis linear maps; measure \(\cos\) of transported vs rebuilt \(v\).
7. **Finite-difference check** always: \(S(h+\epsilon v)-S(h)\) should match \(\epsilon\, g\cdot v\) before trusting autograd on a new architecture.
8. **High-\(\alpha\) degeneration:** log when repetition explodes; that is the regime `repmass_perp` is for.

---

## 13. One-paragraph agent summary

Construct \(v\) as the unit residual gradient of mean next-token entropy, projected into the mid-rank covariance band of the residual stream, using the model’s own samples. Inject \(\alpha \cdot \mathrm{median\_resid\_norm} \cdot v\) at the chosen decoder site on decode steps only. Build EOS and repetition vectors the same way. If a second vector should not move entropy, replace it with its Gram-Schmidt residual against \(v\). Validate against same-band random controls and against a fitted temperature rescale. This is contrast-free activation control of uncertainty, stopping, and looping, and a tool for cleaning other steering directions.

---

## 14. Ingest metadata (for LLM-wiki skill)

```yaml
title: Entropy-Vector Steering
tags:
  - activation-steering
  - representation-engineering
  - entropy
  - temperature
  - gram-schmidt
  - label-free
  - eos-control
  - repetition-control
canonical_code: https://github.com/LuxiaSL/entropy-vector
related_code:
  - https://github.com/LuxiaSL/metabasis
  - https://github.com/andyzoujm/representation-engineering
  - https://github.com/IBM/activation-steering
implement: true
requires:
  - frozen causal LM
  - residual-stream hooks
  - autograd through logits
  - eigendecomposition of residual covariance
defaults:
  N: 20
  M: 60
  band: [16, 256)
  sample_temperature: 0.7
  top_p: 0.9
  max_new_tokens: 512
  alpha_grid: [-0.3, -0.1, -0.03, 0.03, 0.1, 0.3]
```
## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
