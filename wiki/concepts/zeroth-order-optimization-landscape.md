---
title: "Zeroth-Order Optimization — Prior Art & the 2026 Frontier"
created: 2026-12-27
updated: 2026-12-27
tags: [zeroth-order-optimization, variance-reduction, orthogonal-probing, control-variates, activation-space, dust, evolution-strategies, derivative-free]
confidence: high
type: concept
---

# Zeroth-Order Optimization — Prior Art & the 2026 Frontier

**Synthesis of the ZO/derivative-free optimization landscape as of mid-October 2026** (doc 17): what enables backprop-free training, the theory behind orthogonal probing and control variates, the two reported Dust improvements, and the activation-space fine-tuning wave. Companion to [[dust-zeroth-order-pretraining]] (the method) and [[forward-only-pretraining-noise-speedrun]] (the speedrun).

## The Two Dust Improvements (Teoh, 2026-10-15 — X post fetched verbatim)

Jayden Teoh (@jayden_teoh_), with @cs_serdar, @industriaalist, @Alaxarr: **"Dust down to <4 loss within a few days."** Both tricks exploit that Dust perturbs the **activation space** (512–2048 dims per token) instead of weight space:

1. **Associative-memory control variate** — instead of "guessing" gradient vectors from a uniform prior, store past (input, gradient-estimate) pairs as associative memory; a rough guess subtracted from the noisy estimate reduces per-step variance. Memory updated by **least-squares regression mesa-optimization**. Teoh: "I could not find this associative memory approach to credit assignment in current literature."
2. **Orthogonal noise draws** — independent Gaussian draws overlap and are "statistically wasteful"; orthogonal draws never re-measure a direction. Implementation: **rows of a Hadamard matrix under a per-cycle random sign pattern**. Feasible precisely because per-token activation draws live in small dimensions.

Provenance note: the report's "How to Guess a Gradient" citation traces to a reply by Ryan Teehan on that same X post (2312.04709).

## Orthogonal Probing — Theory (IDs API-Verified 2026-12-27)

- **2107.03941** — Kozak, Molinari, Rosasco, Tenorio, Villa: "Zeroth order optimization with orthogonal random directions." Finite differences along changing orthogonal random direction sets; report claims it recovers spherical smoothing, coordinate descent, discretized GD as special cases, with rates for convex + PL objectives, published Mathematical Programming 199, 1179–1219 (2023). ⚠ special-cases + journal details are paper-body, unverified.
- **2205.14737** — Feng, Wang: "Stochastic Zeroth Order Gradient and Hessian Estimators: Variance Reduction and Refined Bias Bounds." Abstract confirms variance reduction via finite differences along random orthogonal directions; report's specific claim (Stiefel-manifold sampling; variance negligible when #directions = ambient dimension) is paper-body, unverified.
- **ZIVR** — incremental variance reduction enforcing orthonormality within iterations. ⚠ no ID given, unverified.

## Control Variates & Associative Priors

- **2507.20981** — Nobile, Raviola, Schaeffer: "Stochastic gradient with least-squares control variates" (SG-LSCV). Fits a linear surrogate to a sliding window of past gradient evaluations by weighted discrete least squares; uses it as a control variate; sublinear rates for strongly convex problems. The Dust associative memory is "essentially the same idea transferred to the zeroth-order setting" (report's synthesis).
- **2312.04709** — Singhal, Cheung, Chandra, Ragan-Kelley et al.: "How to guess a gradient." NN gradients lie in architecture-dependent low-dimensional subspaces predictable from activations + weight matrices; activation-space isotropic guesses (optionally × W^T) have substantially higher cosine similarity with the true gradient than random directions.
- **ZO-SVRG** and relatives — subtract a previous gradient estimate, add back its expectation. ⚠ no ID, unverified.

## Node Perturbation Lineage (Werfel/Xie/Seung — both versions verified)

- **NIPS 2003** conference version (proceedings.neurips.cc) and **Neural Computation 17(12):2699–2718, 2005** journal version (DOI 10.1162/089976605774320539, PMID 16212768): "Learning curves for stochastic gradient descent in linear feedforward networks." Compared direct GD vs node vs weight perturbation on a linear perceptron: max learning speed penalty = noise dimensionality (M for node, MN for weight) — node perturbation uses far fewer noise dimensions; report's "2003/2005" framing accurate. Dust modernizes it: per-token independent perturbations turn one forward pass into a large virtual population.

## Activation-Space Fine-Tuning Wave (2026)

- **2610.16451** — Yang, Li, Lin: "StructZO: Structured Zeroth-Order Optimization for Memory-Efficient LLM Fine-Tuning." Large-query estimation inside an activation-induced subspace + spectral control before mapping back to parameters.
- **2610.15225** — Tong, Chen: "Zeroth-Order Fine-Tuning of LLMs in Learnable Low-Rank Subspaces" (AdaSub-ZO). Learns the projection matrices themselves from finite-difference feedback.
- ⚠ No IDs, unverified: **AGZO**, **AIM-ZO** (perturbations restricted to span of observed activations), **Dominant-Layer ZO** (single decoding layer identifiable by activation-outlier statistics accounts for nearly all useful adaptation).

## Weight-Space ES Landscape

- **2511.16652** EGGROLL (Sarkar et al.) — rank-r perturbations raise arithmetic intensity: abstract verified verbatim, "achieving up to **91% of the throughput of pure batch inference**" at large population sizes for billion-parameter models. (Upgrades [[dust-zeroth-order-pretraining]]'s former unverified flag.)
- **2609.10980** EGGROLL, Unrolled (Kaya, Hashemi) — report adds: leave-one-out estimator "halves mean-squared error at equal evaluation cost." ⚠ paper-body detail, unverified.
- ⚠ No IDs, unverified: **SOMA** (shard into tiny independently-trained ZO experts, capping variance growth with model size), MeZO descendants (**MeZO-GV / Steering the Noise, GRZO, LOZO, QuZO**), **SAZO** (adaptive sampling), **ZOIF** (influence functions), **VAMO**, **R-AdaZO**.
- Curated list: github.com/zz1358m/Awesome-Gradient-Free-LLMOpt ⚠ repo existence unverified.

## Report's Dust Summary — Consistency Check vs Doc 15

All consistent with the verified [[dust-zeroth-order-pretraining]] page: 10³–10⁴× sample efficiency vs EGGROLL (report: "three to four orders of magnitude... involves extrapolation"); larger models more population-efficient at fixed population size; residual-mixing scalars via weight-space ES; estimate–true-gradient alignment "remains strong up to at least one billion tokens"; approaches/occasionally undercuts tuned backprop at modest token budgets (matches Table 1: Dust ends below backprop at 100k/1M tokens).

## Implementation Guidance (report's synthesis — labeled as such)

1. Per-token independent activation perturbations, scored by token-level or future-token-decayed loss (keeps the virtual-population estimator unbiased or mildly biased).
2. Orthogonal draws regenerated/re-signed each cycle; cached Hadamard matrix of appropriate order + random signs suffices. Default whenever perturbation dimension ≤ a few thousand.
3. Least-squares memory: modest window of (input activation, estimated error) pairs; solve regularized linear system (or running QR); subtract prediction as control variate before the outer-product update; update after each step, exactly as a mesa-optimizer.
4. Residual-mixing scalars → conventional weight-space estimator.
5. Forward passes only; no activation storage beyond the current token.

## Three Levers of the Late-2026 Frontier (report's synthesis)

(i) activation-space rather than weight-space search; (ii) structure-aware and history-aware variance reduction; (iii) architecture–optimizer co-design keeping effective dimension from growing with model size. Dust + the two tricks demonstrate (i)+(ii) bring ZO pretraining close to backprop at modest scales; closing the sample-efficiency gap at the multi-billion frontier needs all three.

## Unverified Claims (labeled per policy)

All ⚠ items above: ZIVR, ZO-SVRG, SOMA, AGZO, AIM-ZO, Dominant-Layer ZO, SAZO, ZOIF, VAMO, R-AdaZO, GRZO/LOZO/QuZO/MeZO-GV details, Awesome-Gradient-Free-LLMOpt repo, Kozak journal_ref + special-cases claim, Feng&Wang Stiefel detail, EGGROLL Unrolled LOO-MSE detail.

## tinylab Hooks

- **Variance reduction is the binding constraint** for any tinylab ZO experiment: population size is Dust's dominant cost; the two tricks target exactly that. If tinylab runs forward-only experiments, orthogonal Hadamard draws + a least-squares memory are the cheapest known wins (report's guidance, section above).
- **Activation-space search** rhymes with [[elicitation-vs-acquisition]] and the specialization results in [[nanoswe-speedrun-swebench]]: low-dimensional structured search beats unstructured high-dimensional search.
- **"How to Guess a Gradient"** (2312.04709) is directly relevant to credit-assignment research: gradients predictable from activations alone would simplify any local-learning objective.

## See Also

- [[dust-zeroth-order-pretraining]] — the method this landscape surrounds (doc 15)
- [[forward-only-pretraining-noise-speedrun]] — Noise speedrun; JaydenTeoh's contributions first noted there (doc 12)
- [[relay-forward-only-pretraining]] — forward-only lineage incl. Werfel ancestor (doc 13)
- [[nanoswe-speedrun-swebench]] — specialization-at-scale counterpoint (doc 16)
- [[neural-thickets-randopt]] — zero-order adaptation/selection (RandOpt, Logit-PSV); PSV bridges weight-space ES to inference-time ensembling (doc 19)

---

**Confidence: HIGH** — all 6 new arXiv IDs API-verified (titles/authors match), Teoh X post fetched verbatim, EGGROLL 91% verified from primary abstract, Werfel both versions verified. Method-name-only items (no IDs) labeled unverified above.
