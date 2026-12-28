---
title: Relay — Forward-Only Pretraining Matching Backprop on the Noise Benchmark
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [relay, forward-only, noise-benchmark, backward-induction, hadamard-probe, zeroth-order, backprop-free, credit-assignment, training-efficiency, ai-research]
sources: [raw/articles/relay-forward-only-pretraining-report-2026.md]
confidence: high
related: [forward-only-pretraining-noise-speedrun, continual-learning-without-erasure, architecture-search-methodology]
---

# Relay — Forward-Only Pretraining Matching Backprop on the Noise Benchmark

**Relay** (Emanuele Rodolà, `erodola`, Noise PR #20, Oct 19–20 2026): a forward-only credit-assignment method that **matched backpropagation's validation loss within seed noise** on Noise Track 1 (10M-token era): **val 3.7044 seed-0 (mean 3.7107 ± 0.0056, 5 seeds) in 149 s** vs a matched backprop baseline **3.7122 ± 0.0089 in 38 s** — same model, data, optimizer, schedule. No autograd anywhere: every nonlinear map is probed by forward evaluations along full sign-flipped Hadamard cycles (W = 512 moves); linear steps are closed-form. This is the method deep-dive behind the Noise speedrun results; for the benchmark context and the later 2.71 s-vs-4.8 s result see [[forward-only-pretraining-noise-speedrun]]. Source: user-provided report (2026-12-27); all checkable claims verified against PR #20, PR #17, the X thread, `utils/model.py`, and arXiv API.

## Results (verified verbatim against PR #20)

| | backprop, same opt. | Boost→Cut (#11) | CutBI (#17) | **Relay (#20)** |
|---|---|---|---|---|
| val, seed 0 | 3.7081 | 3.9465 | 3.7339 | **3.7044** |
| val, mean ± sd | 3.7122 ± 0.0089 (3) | 3.9465 ± 0.0132 (3) | 3.7272 ± 0.0114 (3) | **3.7107 ± 0.0056 (5)** |
| test, mean ± sd | 3.7052 ± 0.0090 (3) | 3.9359 ± 0.0115 (3) | 3.7207 ± 0.0109 (3) | **3.7050 ± 0.0051 (5)** |
| train time, mean | 38 s | 460 s | 525 s | **149 s** |
| grad cosine, init / final | 1 / 1 | 0.683 / 0.832 | 0.798 / 0.984 | **0.977 / 0.998** |

Relay improves on the prior record (Boost→Cut) by **0.24 nats in a third of its time**, and matches CutBI's loss (0.017 lower, within seed noise) in **3.5× less time**. Seed 0 ran three times: 3.7042 (151 s), 3.7044 (147 s, the logged run), 3.7048 (151 s). Checkpoint `final.pt` (sha256 `1885ab7b…4e3876a`) reproduces 3.70442578 via `utils/eval.py`. Test split = Boost→Cut's held-out next 544 rows of the FineWeb stream (token hash `cb7a29f0…`), never used for training or selection. Gradient-cosine floor: queries at 0.982 on final weights; residual error set by the finite step size and top-H/4 routes.

## Method: backward induction over depth, applied to every path

Credit is measured **block-by-block from the top down**: a site's perturbations cross only the single block immediately above it and are scored against that block's *already-measured* output credit. Measurements are reused across block boundaries → per-token cost drops from O(L²) (full downstream evaluation per site) to **O(L)**, and the head is probed once instead of L+1 times. No Boost phase: all 610 updates run Relay.

Per update, per token (full sign-flipped Hadamard cycle, W = 512 moves):
- **Top stream**: readout probe — full cycle through the head
- **Block i mid-stream**: full cycle through block i's MLP alone (top H/4 routes, exact differences), scored against block i's output credit
- **Attention internals**: CutBI's local step from the c_proj view of that credit (`d_mid @ W_proj`); queries get a full cycle per head, keys the single-key experiments (within the causal window), values and gates closed-form (`A^T` × target); yields the credit `u` of the block's normed input
- **Block i input**: identity path + full cycle through its norm, scored against `u`; the block below treats it (scaled by residual mixing λ_r) as its output credit
- **MLP hidden units**: central difference through ReLU², read against block-output credit via the output column (`d_out @ W_out`, reassociation from earlier Boost work)
- **Embedding**: full cycle through its norm, scored against the weighted sum of input credits (λ_r[0]·d_in,0 + Σ λ_0[i]·d_in,i)
- **Mixing scalars**: linear effect on block inputs

**Rule compliance is the design constraint**: Relay *never differentiates or transposes a nonlinear operation* — norms, MLPs, softmax/attention scores, and the soft-capped head are probed exclusively by forward evaluations of the actual network along an orthogonal basis. Linear steps are closed-form. Weight gradient = measured credit × cached input. Implementations build on the CutBI class (`chain_chunk_bi`, PR #17 layers unchanged for attention); Relay adds `mlp_cycle`, `norm_cycle`, `hidden_all`; MLP cycles in bf16; warmup compiles only the active phase; `--estimator cutbi|cut` ablation switches.

**Root-width ablation (8×H100, seeds 0–1)**: 512 routes (H/4, submitted): 3.7048/3.7100; 1024: 3.7097/3.7261; 2048 (all units): 3.7091/3.7255 — with 30% Boost warm-up first: 3.7309/3.7107, 3.7305/3.7120, 3.7242/3.7113.

## The CutBI rule controversy (PR #17 — context the report omits)

PR #17 (Euraba, CutBI: Cut + attention externalities via backward induction, val 3.728, 518 s) was **opened and closed the same day (2026-10-19)** after flyingspaghettiI showed the update **matches `jax.grad` to ~1e-15 in the limit** — the credit term `u` *is* the adjoint variable and the attention hop is a closed-form VJP, i.e. effectively hand-rolled backprop. Euraba: "Since my PR seems to not be in line with the project's spirit of moving away from backpropagation I will close it." The maintainers then wrote the tightened rule ("at most one nonlinear local estimation step per credit chain"), and **Relay was rebuilt to comply** — this is why Relay probes nonlinearities with forward evaluations only and never differentiates them. (Also in that thread: backprop+ANVIL II reached 3.702 / 3.688 on 10M, showing the backprop reference itself was improvable.)

## Fixed model (verified against `utils/model.py`)

37.7M-param decoder-only: 8 pre-norm blocks, width 512, 8 heads, RMSNorm, RoPE with **normalized Q/K**, squared-ReLU MLP (width 2048), no biases, residual mixing scalars (`resid_lambdas`, `x0_lambdas`), untied **soft-capped head** (15·tanh), value embeddings on every other block, sliding-window attention pattern `SSSL`, bf16 embeddings + forward. Final weights must load exactly into the reference model.

## Lineage

**Dust** (Dahal, Mandal, Gülbahar, Vegesna — activation/node perturbation, per-token virtual populations; rivals backprop under SGD, trails under Adam) → **Boost** (stagewise, shared readout heads) → **Boost→Cut** (PR #11, spicylemonade: full Hadamard cycles, exact credit along strong routes, attention frozen; 3.945 @ 460 s; repo `spicylemonade/boost-cut`) → **CutBI** (PR #17, Euraba: backward induction restoring attention externalities; closed same day, see above) → **Relay** (PR #20, erodola: backward induction over every path). Later 30M-era records: Track 1 forward-only 3.300; speedrun to 0.88 s.

## Prior and related work (IDs verified via arXiv API / abs pages)

| Work | ID | Note |
|---|---|---|
| Forward-Forward (Hinton 2022) | [2212.13345](https://arxiv.org/abs/2212.13345) | "The Forward-Forward Algorithm: Some Preliminary Investigations", submitted 27 Dec 2022 — **corrects the doc-12 claim that it was never posted to arXiv** (earlier search missed it) |
| PEPITA (Dellaferrera & Kreiman, ICML 2022) | [2201.11665](https://arxiv.org/abs/2201.11665) | Error-driven input modulation: two forward passes, no backward; "Present the Error to Perturb the Input To modulate Activity" |
| Forward Learning with Top-Down Feedback (Srinivasan, Mignacco, Sorbaro) | [2302.05440](https://arxiv.org/abs/2302.05440) | Empirical/analytical characterization of forward-only rules with top-down feedback |
| Evolution Strategies (Salimans, Ho, Chen, Sidor, Sutskever 2017) | [1703.03864](https://arxiv.org/abs/1703.03864) | Weight-space ES foundation |
| EGGROLL (Sarkar et al. 2025) | [2511.16652](https://arxiv.org/abs/2511.16652) | ES at the hyperscale; Dust's comparison target |
| Decoupling Search and Learning in Neural Net Training (Vegesna & Dahal) | [2509.10973](https://arxiv.org/abs/2509.10973) | Dust authors' prior work |
| Learned Relay Representations for Forward-Thinking Discrete Diffusion (Rozonoyer, Minniti, Patel) | [2605.22967](https://arxiv.org/abs/2605.22967) | **Name-collision disambiguation only** — different domain (discrete diffusion, truncated BPTT) |
| Feedback alignment / DFA family | — | Approximate backprop without weight transport; Relay relates via top-down credit |
| "Relay Backpropagation" (Shen et al., ECCV 2016) | — | ⚠ not verified; name collision only (interim losses, limited-depth gradient propagation) |

Also referenced: SPELA and related single-forward local-loss algorithms (⚠ no ID given, not verified); Werfel/Xie/Seung 2003 node perturbation (NeurIPS, no arXiv).

## Cammarata essay (verified — with one attribution caveat)

Nick Cammarata, "Neural Networks Are Already Clean" (Goodfire, [already-clean.goodfire.com](https://already-clean.goodfire.com)): polysemanticity/superposition evidence was largely misread — tools, architectures, and **recursive generalization** rather than arbitrary packing; most neurons in modern models are legible (preliminary Qwen3-32B audit: ~90% of neuron poles have one main job, ~7% two related jobs, ~2–4% unexplained; InceptionV1 final layer 99–100% interpretable with better tools). **Caveat**: the report says "Rodolà explicitly cited ideas from this essay" — the *verified* citation is **spicylemonade's** (Oct 17 tweet in the Relay thread: "Inspired by Nick Cammarata's interpretability essay… I turned a couple of its ideas into speedups for pretraining without backpropagation. 2.3x speedup"). Rodolà's own citation remains unverified. The essay's stated date is now verified (published 15 Oct 2026, revised 30 Oct 2026 - full coverage: [[neural-networks-are-already-clean]]).

## Infrastructure

Developed with **Paradigm Inc.'s Flywheel** infrastructure (branching, backtracking, rapid iteration) — verified from Rodolà's tweet: "this was made possible by using @paradigmainc's Flywheel infra from the get go, preventing rabbit holes and encouraging branching and backtracking."

## Verification status (2026-12-27)

| Claim | Status |
|---|---|
| Results table (all 4 methods, all columns); 0.24 nats in ⅓ time; 3.5× vs CutBI; 610 updates; W=512; checkpoint sha256 + 3.70442578; test-split provenance; seed-0 triple run | ✓ PR #20 verbatim |
| Method mechanics (per-token procedure, O(L²)→O(L), never differentiates nonlinear ops, `chain_chunk_bi`/`mlp_cycle`/`norm_cycle`/`hidden_all`) | ✓ PR #20 |
| CutBI closure story (jax.grad 1e-15 match, Euraba's quote, rule tightening) | ✓ PR #17 thread |
| Model architecture | ✓ `utils/model.py` |
| Flywheel/Paradigm infra | ✓ X post |
| Cammarata essay content (recursive generalization, Qwen3-32B ~90%, InceptionV1 99–100%) | ✓ essay page |
| arXiv 2212.13345 / 2201.11665 / 2302.05440 / 1703.03864 / 2511.16652 / 2509.10973 / 2605.22967 | ✓ API / abs pages |
| Report's "top 256 units per token" | ✗ PR #20 says **512 (H/4, submitted)** — report error |
| "Rodolà explicitly cited" the essay; Dust baseline "~4.167"; Shen et al. ECCV 2016; SPELA; "Gladia Lab, Sapienza" affiliation | ⚠ not verified |
| Essay date (published 15 Oct 2026, rev. 30 Oct 2026); full essay coverage | ✓ verified 2026-12-27 - see [[neural-networks-are-already-clean]] |

**Confidence: HIGH** — the report is accurate on every checkable point except the "top 256 units" detail (PR says 512 routes); secondary citations flagged above.

## Relevance to tinylab

1. **Backward induction is a reusable idea beyond Noise**: measuring credit top-down and reusing it across boundaries (O(L) not O(L²)) applies to any deep network where you can evaluate forward — including tinylab's own depth-wise experiments.
2. **Gradient-cosine as a diagnostic**: comparing an estimator against autograd (analysis-only, allowed) at init and at final weights is a clean, cheap validation tool for any alternative training signal.
3. **The CutBI episode is a case study in benchmark governance**: a method that *technically* obeys the letter of a no-backprop rule but reconstructs backprop to 1e-15 was self-reported as out-of-spirit — relevant if tinylab ever sets its own comparability rules.
4. **Hadamard-cycle probing beats random draws**: structured orthogonal probes gave exact per-neuron credit without large populations (Boost→Cut's "jump behind both tracks"); directly relevant to any tinylab experiment needing per-unit sensitivity.
5. **Reproducibility discipline**: attached checkpoint + sha256 + eval command + held-out test split with token hash + triple seed runs — a template for tinylab's own result records.

## Open questions (from report + sources)

Does linear-in-depth cost and high gradient fidelity persist at larger sizes / longer contexts / multi-epoch? Can fewer than 512-move cycles (smarter bases, adaptive steps) keep cosine while cutting FLOPs? Interaction with modern optimizers, quantization, sparsity? When is the Relay estimator unbiased/low-bias relative to true gradients? Biological/neuromorphic mapping of top-down finite-difference credit? Downstream fine-tuning behavior of Relay-trained models?

## See Also

[[forward-only-pretraining-noise-speedrun]] · [[continual-learning-without-erasure]] · [[architecture-search-methodology]] · [[neural-networks-are-already-clean]]