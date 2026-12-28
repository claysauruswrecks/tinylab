---
source_url: "user-provided attachment (Technical Report: Relay - Forward-Only Pretraining Matching Backpropagation on the Noise Benchmark)"
ingested: 2026-12-27
sha256: 359278405855e686dac6de36f3029af2eb37d21aa5b8832219a459c7a930ba59
note: "Verification 2026-12-27: NOT a dupe of doc 12 (Noise speedrun report) - sibling deep-dive on the Relay method. All checkable claims verified. (1) Full results table verified verbatim against cached PR #20 (backprop 3.7081/3.7122+/-0.0089/38s; Boost-Cut 3.9465/460s; CutBI 3.7339/525s; Relay 3.7044/3.7107+/-0.0056 (5 seeds)/149s; cosines 0.977/0.998); 0.24 nats in a third of the time; 3.5x vs CutBI; 610 updates; W=512; checkpoint sha256 1885ab7b... eval 3.70442578; test split = Boost-Cut held-out 544 rows. (2) Method mechanics verified (backward induction, O(L^2)->O(L), never differentiates nonlinear ops, chain_chunk_bi/mlp_cycle/norm_cycle/hidden_all). (3) CutBI PR #17 closure story verified (flyingspaghettiI: matches jax.grad to 1e-15; Euraba closed own PR; rules tightened). (4) Model architecture verified against utils/model.py. (5) Flywheel/Paradigm infra verified from X post. (6) Cammarata essay verified (already-clean.goodfire.com) - BUT verified citation is spicylemonade's, not Rodola's; essay date unverified. (7) arXiv verified: 2212.13345 (Forward-Forward - CORRECTS doc-12 claim of 'no arXiv'), 2201.11665 (PEPITA, ICML 2022), 2302.05440, 1703.03864 (Salimans ES), 2511.16652 (EGGROLL), 2509.10973, 2605.22967 (name collision). REPORT ERROR: 'top 256 units per token' - PR #20 says 512 (H/4, submitted). NOT verified: Shen et al. ECCV 2016 'Relay Backpropagation', SPELA, Dust baseline '~4.167', Gladia Lab affiliation."
---

# Technical Report: Relay — Forward-Only Pretraining Matching Backpropagation on the Noise Benchmark

**Authors (original work):** Emanuele Rodolà (@EmanueleRodola / erodola), building on prior contributions from the Noise community (notably @Euraba / CutBI, @spicylemonade / Boost→Cut, and Q Labs Dust baseline).  
**Date of primary announcement:** 19 October 2026.  
**Primary sources:** X thread (https://x.com/EmanueleRodola/status/2112218292634939901), GitHub PR #20 (https://github.com/qlabs-eng/noise/pull/20), Noise repository (https://github.com/qlabs-eng/noise), Dust paper/site (https://qlabs.sh/research/dust).  
**Report purpose:** Exhaustive technical documentation for local LLM agents (e.g., Hermes llm-wiki skill) to support independent research, reproduction, and extension into frontier local AI projects on credit assignment, zeroth-order methods, and biologically/plausibly-motivated or hardware-efficient training.

## 1. Executive Summary

Relay is a forward-only credit assignment method for pretraining transformer language models. On the Noise benchmark Track 1 (lowest validation loss after one epoch on a fixed 37.7M-parameter GPT and 10M FineWeb tokens), it achieved a validation loss of **3.7044** (seed 0; mean 3.7107 ± 0.0056 over 5 seeds) in approximately **149 seconds** (≈2.5 minutes) on a single 8×H100 node. This matches (within seed noise) a matched backpropagation baseline using the identical model, data, optimizer, learning rates, and schedule (mean val 3.7122 ± 0.0089), while improving on the prior record (Boost→Cut at 3.945 in ~7.6 min) by ~0.24 nats in roughly one-third the wall time. Test loss also matched backprop (3.7050 ± 0.0051 vs 3.7052 ± 0.0090).

Key properties:
- No autograd (forward or reverse mode) and no hand-written backward passes anywhere.
- Credit is assigned top-down, block-by-block, via forward finite differences (primarily full sign-flipped Hadamard cycles of width \( W = 512 \)) scored against already-measured output credit of the block above.
- Linear (closed-form) steps for linear operations; nonlinear maps (norms, MLPs/ReLU², attention scores, soft-capped head) measured purely by forward evaluations.
- Cost scales as \( O(L) \) block evaluations per token instead of \( O(L^2) \) by reusing measured credit across block boundaries.
- Gradient estimates achieve high cosine similarity to true backprop gradients (0.977 at initialization, 0.998 at final weights on block matrices).

Subsequent updates by Rodolà (22 October 2026) made pure forward-only training faster than backprop via additional optimizations (data-free start with lag-1 RoPE heads, tail averaging, selective skipping of attention credit, overlapped collectives, compiled forward).

Relay sits at the culmination of rapid community progress on the Noise speedrun (from Dust baseline ~4.167 in 1.76 h to sub-4 losses and 4000× speedups in days), demonstrating that structured finite-difference probes + top-down induction can close the gap with analytic gradients for small-scale language model pretraining.

## 2. The Noise Benchmark Context

Noise (https://github.com/qlabs-eng/noise, https://qlabs.sh/noise) is an open speedrun for learning algorithms that never run a backward pass. Model architecture (for tracks 1–2), data, and scoring are fixed; only the learning algorithm (which may only evaluate the model forward) varies. Rules prohibit autograd and hand-written backward passes; error signals come from forward evaluations and may take at most limited local steps through nonlinearities.

**Fixed setting (10M phase relevant to Relay):**
- Model: 37.7M-parameter decoder-only transformer (8 pre-norm blocks, width 512, 8 heads, RMSNorm, RoPE with normalized Q/K, squared-ReLU MLP width 2048, no biases, residual mixing scalars, untied soft-capped head). Final weights must load exactly into the reference model. Token and value embeddings in bfloat16; forward in bfloat16.
- Data: 10M-token FineWeb training set (at most one epoch); validation and held-out test splits from the same stream.
- Score: mean next-token cross-entropy on validation (and test).
- Hardware reference: single 8×H100 node.
- Tracks (at time of Relay): Track 1 (lowest val loss, no time limit); Track 2 (shortest time to val loss 4.2). Later phases expanded to 30M tokens and open architecture.

**Progression of methods (10M archive):**
- Dust (Q Labs baseline, Dahal et al.): activation/node perturbation with virtual populations (independent noise per token). Competitive with backprop under SGD; trails under AdamW. See https://qlabs.sh/research/dust, https://github.com/qlabs-eng/dust.
- Boost: stagewise forward-only training against shared readout heads.
- Cut / Boost→Cut (PR #11 by @spicylemonade): full Hadamard cycles measuring every (or top) neuron’s credit without large populations; attention frozen during end-to-end credit measurement. Record ~3.945 in ~456–460 s.
- CutBI (PR #17 by @Euraba): Cut + attention externalities via backward induction over depth. Improved to ~3.728–3.733.
- Relay (PR #20): full application of backward induction to every path; no Boost phase; all updates use Relay. Matches backprop.

Later 30M records reached ~3.300 (Track 1) and sub-second speedruns to higher targets, with open-architecture track lower still. Backprop Adam baselines were in the ~3.7 range on 10M and lower on 30M.

Rules and evaluation details: https://github.com/qlabs-eng/noise (README, rules, archive/10M).

## 3. Technical Description of Relay

Relay applies CutBI-style backward induction over depth to every credit path. There is no Boost phase; all 610 updates in the reported run use Relay.

**Core idea:** Measure credit block-by-block from the top of the network downward. A site’s perturbations need only cross the single block immediately above it and are scored against that block’s already-computed output credit. This reuses measurements, reducing per-token chain cost from \( O(L^2) \) (full downstream evaluations for every site) to \( O(L) \), and probes the head only once rather than \( L+1 \) times.

**Per-update, per-token procedure** (full sign-flipped Hadamard cycle of \( W = 512 \) moves for nonlinear probes):
- **Top stream / readout:** Full cycle of moves through the head (record’s readout probe).
- **Block \( i \) mid-stream:** Full cycle through block \( i \)’s MLP alone (top \( H/4 \) routes, exact differences), scored against the measured credit of block \( i \)’s output.
- **Attention internals:** CutBI’s local step from the \( c_\text{proj} \) view of that credit (\( d_\text{mid} @ W_\text{proj} \)). Queries take a full cycle per head; keys use the record’s single-key experiments (evaluated only within the causal window); values and gates are closed-form (\( A^T \) times the target). This also yields the credit \( u \) of the block’s normed input.
- **Block \( i \) input:** Identity path plus full cycle through its norm, scored against \( u \). The block below treats this (scaled by residual mixing \( \lambda_r \)) as its output credit.
- **MLP hidden units:** Each unit via its own central difference through ReLU², read against block-output credit through its output column (\( d_\text{out} @ W_\text{out} \); reassociation from earlier Boost work). Only top 256 units per token in the record coverage.
- **Embedding:** Full cycle through its norm, scored against weighted sum of input credits (\( \lambda_r[0] \cdot d_\text{in,0} + \sum_i \lambda_0[i] \cdot d_\text{in,i} \)).
- **Mixing scalars:** Linear effect on block inputs (\( d_\text{in,i} \cdot \text{prev} \) and \( d_\text{in,i} \cdot x_0 \)).

Nonlinear maps (norms, MLPs, softmax/attention scores, soft-capped head) are never differentiated or transposed in code; they are probed exclusively by forward evaluations of the actual network along an orthogonal basis. Linear steps are closed-form. Weight gradients are each site’s measured credit times its cached input (as in prior records).

**Gradient quality:** Cosine similarity to backprop on block matrices: 0.977 (seed-0 init), 0.998 (Relay’s final weights). Finite step size and top-\( H/4 \) routing set the residual error.

**Implementation notes (from PR #20):**
- Builds on CutBI class, `chain_chunk_bi`, and layer arguments from PR #17 (included unchanged for attention).
- Relay class adds `mlp_cycle`, `norm_cycle`, `hidden_all`.
- MLP cycles in bf16 for the two products.
- Warmup compiles only the active phase.
- Supports estimators for ablation (`--estimator cutbi` or `cut` with switch).
- Logs, config, metrics, and checkpoint attached; evaluation via `utils/eval.py`.

Code, logs, and checkpoint: https://github.com/qlabs-eng/noise/pull/20.

## 4. Results

| Method                  | Val (seed 0) | Val mean ± sd (seeds) | Test mean ± sd | Train time mean | Grad cosine (init / final) |
|-------------------------|--------------|-----------------------|----------------|-----------------|----------------------------|
| Backprop (same opt.)   | 3.7081      | 3.7122 ± 0.0089 (3)  | 3.7052 ± 0.0090 | 38 s           | 1 / 1                     |
| Boost→Cut (#11)        | 3.9465      | 3.9465 ± 0.0132 (3)  | 3.9359 ± 0.0115 | 460 s          | 0.683 / 0.832             |
| CutBI (#17)            | 3.7339      | 3.7272 ± 0.0114 (3)  | 3.7207 ± 0.0109 | 525 s          | 0.798 / 0.984             |
| **Relay**              | **3.7044**  | **3.7107 ± 0.0056 (5)** | **3.7050 ± 0.0051** | **149 s**   | **0.977 / 0.998**         |

Relay matches backprop loss within noise at ~4× wall time and improves the prior record substantially while being ~3.5× faster than CutBI. All runs on the same cluster/torch version; backprop uses the record’s preset.

## 5. Prior and Related Work (Exhaustive for Research)

### 5.1 Direct Lineage in Noise
- **Dust** (Dahal, Mandal, Gülbahar, Vegesna, Q Labs, Oct 2026): https://qlabs.sh/research/dust, https://github.com/qlabs-eng/dust. Activation perturbation (node perturbation) with per-token independent noise → virtual population in one forward. Reward-weighted average estimates layer output error; outer product with input gives weight gradient. Related to classical node perturbation (e.g., Werfel et al.). Competitive with backprop-SGD; basis for Noise.
- **Boost → Cut** (PR #11, @spicylemonade): Stagewise readout training then end-to-end credit along strong routes with full Hadamard cycles (attention frozen). https://github.com/spicylemonade/boost-cut. Major efficiency jump by replacing random populations with structured orthogonal probes.
- **CutBI** (PR #17, @Euraba): Backward induction restoring attention externalities. Decomposition at first later attention layer; top-down completion of credit \( u \). https://github.com/qlabs-eng/noise/pull/17.
- Community records documenting the 4000× speedrun compression and loss improvements: Noise repo archive and later PRs (e.g., #54 etc. for 30M).

### 5.2 Classical and Broader Forward-Only / Zeroth-Order Methods
- **Node / activation perturbation** and reward-weighted noise: foundational to Dust; classical literature on perturbation methods for gradient estimation.
- **Evolution Strategies (ES) / weight-space zeroth-order:** Salimans et al. (2017); modern variants such as EGGROLL (Sarkar et al.). Dust claims 10³–10⁴× efficiency gains via activation space + virtual populations.
- **Forward-Forward (Hinton, 2022):** arXiv:2212.13345. Two forward passes (positive/negative data); local goodness objectives per layer. No global backward. Biologically motivated. Extensions include predictive variants and applications to CNNs/SNNs.
- **PEPITA** (Present the Error to Perturb the Input To modulate the Activity; Dellaferrera & Kreiman, 2022) and analyses of forward-only rules with top-down feedback (e.g., arXiv:2302.05440). Connections to feedback alignment.
- **Feedback Alignment** and variants: approximate backprop without weight transport.
- **FOTON** and orthogonal forward-only training: recent work recovering exact BP under linear orthogonal assumptions and scaling to nonlinear nets via forward evaluations only.
- **Finite-difference and Hadamard/orthogonal probing:** used for gradient estimation; Relay’s systematic full-cycle sign-flipped Hadamard probes are a structured, low-variance realization for high-dimensional sites.
- **Relay Backpropagation** (Shen et al., ECCV 2016): different concept—interim losses and limited-depth gradient propagation to ease deep net training. Name collision only.

### 5.3 Interpretability Inspiration
- Nick Cammarata, “Neural Networks Are Already Clean” (Goodfire, 15 Oct 2026, https://already-clean.goodfire.com). Working hypothesis that polysemanticity/superposition evidence was largely misread (tools, architectures, recursive generalization rather than arbitrary packing); most neurons in modern models (including preliminary Qwen3-32B audits ~90% poles with one main job) are legible. Rodolà explicitly cited ideas from this essay for speedups in forward-only pretraining.

### 5.4 Other “Relay” Concepts (Unrelated but for Disambiguation)
- Learned Relay Representations for discrete diffusion models (Rozonoyer et al., arXiv:2605.22967): latent states passed forward across denoising steps, trained with truncated BPTT. Different domain.
- Relay Diffusion (image synthesis across resolutions).
- Various systems papers on inference disaggregation, etc.

### 5.5 Infrastructure
- Developed with Paradigm Inc.’s Flywheel infrastructure (branching, backtracking, rapid iteration).

## 6. Implementation and Reproduction Notes for Local Agents

- Primary code: clone https://github.com/qlabs-eng/noise, examine PR #20 branch/commits, `Relay` class, integration with CutBI, Hadamard cycle utilities, finite-difference helpers, and training loop.
- Model definition and evaluation utilities in the repo (`utils/model.py`, `utils/eval.py`).
- Reference backprop preset and data preparation scripts.
- Key hyperparameters: Hadamard width 512, top-route fractions (H/4, top 256 units), residual mixing scalars, optimizer/schedule matching the record, 610 updates in the reported configuration.
- Optimizations for further speed (from follow-up post): data-free initialization of early heads as lag-1 RoPE, weight tail averaging, selective skipping of attention credit in late stages, communication overlap, compiled forward.
- Ablation hooks: switch estimators, vary route fractions, probe steps.
- Hardware: reference runs on 8×H100; bf16 matmuls; multi-GPU token/sequence sharding implied by community records.
- Verification: gradient cosine checks against a backprop reference (allowed for analysis even if not used in training); loss matching within seed variance.

Local agents should:
1. Reproduce the exact PR #20 configuration and match reported losses/times/cosines.
2. Implement pure forward-only variants of related methods (Dust, Cut, CutBI) for comparison.
3. Explore hybrids: better probes (low-discrepancy, adaptive steps), more aggressive route pruning, hardware-aware kernels (tensor cores, Gluon-style), scaling to larger widths/depths/token budgets, architecture co-design (track 3 style).
4. Analyze theoretical properties: bias/variance of finite-difference estimators under the top-down induction, conditions for near-exact recovery of backprop gradients, interactions with optimizers (AdamW vs others).

## 7. Open Questions and Research Directions

- Scaling laws: does the linear-in-depth cost and high gradient fidelity persist at larger model sizes, longer contexts, and multi-epoch or higher-token regimes?
- Probe efficiency: can fewer than full 512-move cycles or smarter orthogonal bases maintain cosine similarity while reducing FLOPs?
- Interaction with modern optimizers, quantization, and sparsity.
- Biological or neuromorphic mapping: top-down finite-difference credit as a candidate for local learning rules.
- Hardware implications: pure forward pipelines, reduced memory (no activation storage for backward), potential for specialized accelerators.
- Theoretical characterization: when is the Relay estimator unbiased or low-bias relative to true gradients? Relation to blurred or smoothed losses (as noted for Dust).
- Combinations with other forward-only ideas (Forward-Forward local objectives, predictive coding elements, orthogonal constraints).
- Robustness, generalization, and downstream fine-tuning behavior of models trained purely with Relay versus backprop.

## 8. References and Reflinks (Selected Exhaustive List)

- Rodolà X thread: https://x.com/EmanueleRodola/status/2112218292634939901 (and follow-ups).
- Noise PR #20 (Relay): https://github.com/qlabs-eng/noise/pull/20.
- Noise repository: https://github.com/qlabs-eng/noise (rules, archive, current records).
- Dust paper/site: https://qlabs.sh/research/dust ; code https://github.com/qlabs-eng/dust.
- CutBI PR #17: https://github.com/qlabs-eng/noise/pull/17.
- Boost→Cut materials: https://github.com/spicylemonade/boost-cut.
- Cammarata essay: https://already-clean.goodfire.com.
- Hinton Forward-Forward: https://arxiv.org/abs/2212.13345.
- Related forward-only analyses: arXiv:2302.05440 and subsequent works on PEPITA/FF/feedback alignment.
- Noise overview posts and community documentation on qlabs.sh/noise and the GitHub README/archive.

This report provides the technical core, empirical results, lineage, and pointers needed for independent implementation and extension. All numerical claims are taken from the primary PR and announcement; agents should verify against source logs and code.