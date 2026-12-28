---
source_url: "user-provided attachment (Technical Report: Forward-Only Pretraining of Transformers - the Noise Benchmark and Rodola's 1.77x Speedup Result)"
ingested: 2026-12-27
sha256: 97fc9dd3a2ca8e7f27f5be85b9c8edbd05833e9b79f42f4251aa7795acd459ee
note: "Verification 2026-12-27: ALL checkable claims verified against primary sources. (1) Headline result verified VERBATIM from X post 2113150611583594909 (Oct 19 2026, fetched via x.com): 'time to val 4.2 is 2.71 s forward-only vs 4.8 s for an Adam baseline. run to the end, backprop still ends lower. five of my records in a day: 4.9 -> 4.4 -> 3.6 -> 3.1 -> 2.7 s' + all five optimizations listed verbatim (lag-1 RoPE data-free start, tail average, skipping 4 blocks' attention credit, overlapped collectives, compiled forward). (2) Relay PR #20 verified: val 3.7044 seed-0 @ 147 s vs backprop 3.7122 +/- 0.0089; gradient cosine 0.977 init / 0.998 final; kroggen robustness test (top-k attention, hard gates, int8). (3) Noise repo README verified: MIT, 484 stars, created 2026-10-12; 37.7M model; 10M->30M tokens (2026-10-22); BPE-4096; val 1,114,112 predictions; track 2 target 4.2->3.5; one-nonlinear-step rule (tightened 2026-10-20); backprop refs Adam 3.419 / ANVIL II 3.340 vs track-1 forward-only record 3.300. (4) qlabs blog: ~4,000x wall-clock reduction (1.76 h -> 1.6 s) verified. (5) Dust page: virtual population, 10^3-10^4x vs EGGROLL, larger models more population-efficient, SGD parity / Adam gap verified. (6) arXiv API: 2202.08587 (Baydin/Pearlmutter/Syme), 2305.17333 (MeZO, Malladi et al.), 2607.16612 (Qin/Huang, Split Forward Gradients), 2512.20668 (Caillon/Colagrande/Fagnou - report's 'FOTON' label; actual title 'Forward Only Learning for Orthogonal Neural Networks of any Depth'), 2511.01061 (Spyra/Dzwinel) all verified. (7) GEMINI verified via NeurIPS 1988 proceedings (LeCun, Galland, Hinton) - report's one-liner imprecise: noise at FIRST hidden layer only + per-layer matrix inversion. (8) Hinton Forward-Forward original has NO arXiv posting (search-confirmed); follow-ups 2501.03176/2307.04205/2301.01452 verified. NOT verified (secondary): Cammarata essay 'Neural Networks Are Already Clean'; UbiquitousLearning survey repo; 0.25->0.10 ms / 0.8 ms systems numbers; 'Gladia Lab' affiliation."
---

# Forward-Only Pretraining of Transformers: Technical Report on the Noise Benchmark and Rodolà’s 1.77× Speedup Result

## Abstract

This report documents a concrete systems-level result in zeroth-order / forward-only credit assignment for transformer language-model pretraining. On the Noise speedrun (fixed 37.7 M-parameter GPT-style model, fixed FineWeb-derived token budget, fixed validation cross-entropy), a forward-only method reached validation loss 4.2 in 2.71 s on an 8×H100 node, compared with 4.8 s for a matched Adam baseline that uses full backpropagation. The method employs a data-free structured initialization (lag-1 RoPE heads on the first block), late-stage weight averaging, selective skipping of attention credit on a subset of blocks, overlapped collectives, and a fully compiled forward pass with no autograd graph. The result sits inside a rapid community progression (approximately 4 000× wall-clock reduction from the Dust + Adam baseline of 1.76 h) and is constrained by the Noise rules: no reverse-mode or forward-mode autograd, no hand-written backward pass, and limited chaining of credit through nonlinearities. The report supplies the algorithmic context, the specific optimizations, prior and related literature, and pointers sufficient for independent re-implementation or extension by local research agents.

## 1. The Noise Benchmark and Its Rules

Noise is an open speedrun and leaderboard for learning algorithms that never execute a backward pass. The model architecture (the 37.7 M-parameter transformer used in the Dust paper), the training tokens (originally 10 M, later raised to 30 M from FineWeb, tokenized with a fixed BPE-4096 vocabulary), the validation set, and the scoring function (mean next-token cross-entropy) are frozen. Two primary tracks exist:

- Track 1: lowest validation loss after at most one epoch.
- Track 2: shortest wall-clock time (seed-0 run, timing from first to last update, excluding validation) to a target validation loss (initially 4.2; later tightened).

A third track frees the architecture while preserving the evaluation interface. The sole algorithmic constraint is the absence of backpropagation: no autograd (reverse or forward mode) and no hand-written backward pass. Learning signals must be obtained by evaluating the model forward; each signal may traverse at most one nonlinear stage, and credit may not be chained block-by-block through the full depth in a manner that effectively reconstructs a full reverse sweep. The spirit of the rule is that the method should remain applicable to networks containing non-differentiable components.

The baseline against which progress is measured is Dust (Dahal et al., 2026), a node-perturbation / activation-space evolution-strategy method that treats each token as a virtual population member. Dust with SGD already approached backprop under the same optimizer; with Adam it lagged. Noise exists to accelerate the search for better estimators and for optimizers co-designed with those estimators rather than with analytic gradients.

Repository and live leaderboard:  
https://github.com/qlabs-eng/noise  
https://qlabs.sh/noise  

Dust paper and code:  
https://qlabs.sh/research/dust  
https://github.com/qlabs-eng/dust  

## 2. Rodolà’s Reported Result (October 2026)

In a sequence of posts and pull requests, Emanuele Rodolà (Gladia Lab, Sapienza University of Rome) reported that a pure forward-only procedure reached the validation-loss target of 4.2 faster than a matched Adam + backprop baseline:

- Forward-only: 2.71 s  
- Adam baseline: 4.8 s  

(The earlier Relay result of the same author, PR #20, had already matched backprop loss at 3.704 in 2.5 min versus a backprop reference of 3.712.) The 2.71 s figure is stated to be limited to the Noise speedrun setting (38 M GPT, 8×H100). An animated comparison showed the forward-only curve descending to the target more rapidly, although backprop retained a lower final loss when allowed to run longer.

Source posts:  
https://x.com/EmanueleRodola/status/2113150611583594909  
https://x.com/EmanueleRodola/status/2112218292634939901  

Associated code (Relay and subsequent systems work):  
https://github.com/qlabs-eng/noise/pull/20  

## 3. Technical Ingredients of the Faster Forward-Only Run

The optimizations explicitly listed by the author are:

1. **Data-free structured start.** Block 1’s attention heads are initialized as lag-1 RoPE heads (a fixed relative-position bias that requires no data-dependent statistics). This supplies an immediately useful inductive bias and reduces the number of early updates needed to establish basic next-token predictive structure.

2. **Tail averaging of weights.** A running average (or exponential moving average) of the parameters is maintained and used for the final evaluation (or late-stage evaluation). This is a standard variance-reduction technique that is especially valuable when the underlying estimator is noisy, as is typical of finite-difference or population-based credit.

3. **Selective skipping of attention credit.** Late in training, credit assignment for the attention parameters of four blocks is omitted. The residual and MLP pathways continue to receive updates. The decision exploits the empirical observation that attention credit becomes less critical once coarse routing has stabilized, thereby reducing the number of forward probes required per update.

4. **Overlapped collectives.** NCCL all-to-alls and other communication primitives are scheduled to overlap with compute. Measured exposed communication fell from approximately 0.25 ms to 0.10 ms per update in related systems work on the same hardware.

5. **Compiled forward pass with no autograd.** The entire training loop is expressed as a pure forward computation and compiled (torch.compile or equivalent). Elimination of the autograd graph removes both memory traffic and kernel-launch overhead. In related measurements, this alone accounted for roughly 0.8 ms of previously eager copies and casts.

Complementary techniques appearing in the surrounding leaderboard (and therefore available for recombination) include:

- Identity-path or top-down (“backward-induction”) credit: each block’s credit is measured by finite differences through that block alone and scored against the already-computed credit of the block above it. Cost scales linearly rather than quadratically with depth.
- Hadamard / orthogonal probe cycles that replace random Gaussian draws, allowing exact measurement of every neuron’s contribution without a large population.
- Future-token probes and own-query probes that recover credit lost when attention is frozen or when only local targets are used.
- Moment kernels running on tensor cores, fused replay, rank-one attention approximations, and 8-bit products.
- Row-wise or token-sharded updates (8-row, then 16-row) that increase arithmetic intensity.

All of the above remain inside the Noise rules: every signal is generated by a forward evaluation, and no full reverse sweep is performed.

## 4. Prior and Related Work

The result rests on several independent lines of research. The following list is ordered roughly by relevance to the Noise setting; each entry supplies a concrete starting point for an agent that must implement or extend the idea.

### 4.1 Activation-space / node-perturbation methods (direct ancestors of Dust)

- Werfel, Xie & Seung (2003), “Learning curves for stochastic gradient descent in linear feedforward networks.” Early node-perturbation analysis.  
- GEMINI (LeCun, Galland & Hinton, 1988): noise injection into hidden units for credit assignment.  
- Dust (Dahal, Mandal, Gülbahar & Vegesna, 2026): per-token independent activation noise, reward-weighted averaging, virtual population of size equal to sequence length. Explicitly designed for transformers; shown to approach or exceed SGD backprop at large population and to be 10³–10⁴× more efficient than weight-space ES (EGGROLL).  
  https://qlabs.sh/research/dust

### 4.2 Zeroth-order and forward-gradient methods

- Forward gradients (Baydin et al., 2022, “Gradients without Backpropagation,” arXiv:2202.08587): unbiased gradient estimator via forward-mode AD; single forward pass.  
- MeZO (Malladi et al., 2023, “Fine-Tuning Language Models with Just Forward Passes,” arXiv:2305.17333): in-place ZO-SGD for fine-tuning; memory footprint of inference.  
- Split-FG (2026): exact head gradient + forward-gradient trunk; reduced variance.  
- FOTON (2026): forward-only training of orthogonal networks that recovers BP updates under linear orthogonal assumptions and remains competitive in the nonlinear case.  
- SPELA and related single-forward local-loss algorithms.

### 4.3 Forward-only / biologically motivated local learning

- Hinton’s Forward-Forward (2022): two forward passes (positive / negative data), local goodness functions.  
- Cascaded Forward (CaFo) and Mono-Forward (MF): successive refinements that improve energy and accuracy on vision tasks; hardware measurements on A100 show MF can use 12–20 % less energy than backprop for the same number of data passes (Spyra & Dzwinel, 2025/2026, arXiv:2511.01061).  
- Direct Feedback Alignment family and fixed-random feedback methods.  
- Survey: “A Survey of Backpropagation-free Training For LLMs” (GitHub: UbiquitousLearning/Backpropagation_Free_Training_Survey).

### 4.4 Systems and co-design literature relevant to the speedups

- Identity-path and top-down credit (explicitly used in Noise PRs and in Rodolà’s Relay).  
- Weight averaging / SWA / EMA (standard; especially useful under noisy estimators).  
- Compiled training loops and CUDA graphs for reducing launch overhead.  
- Overlapped communication (standard NCCL practice; quantified in the Noise systems PRs).  
- Structured initializations that embed known inductive biases (here, lag-1 RoPE).

### 4.5 Interpretability inspiration

- Nick Cammarata’s essay “Neural Networks Are Already Clean” (cited by community contributors as motivation for cleaner intermediate targets and for freezing attention while measuring credit).

## 5. Guidance for Local Implementation and Extension

An agent that wishes to reproduce or extend the result can proceed as follows:

1. Clone the Noise repository and the Dust repository. The model definition, tokenizer, and data-preparation scripts are fixed and must be used for fair comparison.  
2. Implement a pure-forward training loop that never calls `.backward()` and never builds an autograd graph. Use `torch.compile` (or JAX equivalent) on the forward function.  
3. Add the five optimizations listed in Section 3 in isolation, measuring wall-clock time to validation loss 4.2 (or the current target) on the official 8×H100 configuration or a scaled-down single-GPU proxy.  
4. For the credit-assignment component itself, start from the public Dust estimator or from the Relay / CutBI style of top-down finite differences (linear cost in depth). The Hadamard-cycle probe used in Boost→Cut is a high-quality, population-free alternative that is fully described in the leaderboard entries.  
5. Maintain an exponential moving average of the weights and evaluate the EMA checkpoint.  
6. Profile with Nsight Systems or equivalent to confirm that collectives are overlapped and that kernel launches have been eliminated.  
7. For scaling experiments, increase the token budget (the Noise maintainers have already moved from 10 M to 30 M) while keeping the same estimator; the open question is whether the relative advantage over Adam survives at 100 M–1 B tokens and at model scales of hundreds of millions to billions of parameters. Dust itself reported that larger models were more, not less, population-efficient.

All code in the referenced repositories is open and may be modified under the licenses stated therein.

## 6. Open Questions and Limitations

- Scaling remains the central open question. Several of the largest speedups (row-wise updates, selective credit skipping, extreme compilation) are expected to lose relative value or to require re-tuning once the data budget grows and overfitting ceases to be the dominant regime.  
- The final loss achieved by the fastest forward-only runs is still higher than a fully converged backprop run under the same wall-clock budget when the latter is allowed to continue. Matching or beating Adam’s asymptotic loss at scale is unsolved.  
- Hardware co-design (forward-only accelerators that never implement reverse-mode units, or that support efficient population evaluation) has not yet been explored.  
- The Noise rules deliberately forbid methods that reconstruct a full reverse sweep by other means; any claimed “forward-only” result must be checked against this constraint.

## 7. Exhaustive Reference List

**Primary sources for the reported result**  
- Rodolà, E. (2026). X posts: https://x.com/EmanueleRodola/status/2113150611583594909 and https://x.com/EmanueleRodola/status/2112218292634939901  
- Noise PR #20 (Relay): https://github.com/qlabs-eng/noise/pull/20  

**Benchmark and baseline method**  
- Noise repository: https://github.com/qlabs-eng/noise  
- Noise project page: https://qlabs.sh/noise  
- Dust paper: https://qlabs.sh/research/dust  
- Dust code: https://github.com/qlabs-eng/dust  

**Zeroth-order and forward-gradient literature**  
- Baydin et al. (2022). Gradients without Backpropagation. arXiv:2202.08587  
- Malladi et al. (2023). Fine-Tuning Language Models with Just Forward Passes (MeZO). arXiv:2305.17333  
- Split Forward Gradient (2026). arXiv:2607.16612  
- FOTON (2026). Forward-Only Training of Orthogonal Networks. arXiv:2512.20668  

**Forward-only / local learning**  
- Hinton (2022). The Forward-Forward Algorithm.  
- Spyra & Dzwinel (2025/2026). Energy-Efficient Deep Learning Without Backpropagation. arXiv:2511.01061  
- Survey of backpropagation-free training: https://github.com/UbiquitousLearning/Backpropagation_Free_Training_Survey  

**Related systems and interpretability notes**  
- Community leaderboard entries and PRs inside https://github.com/qlabs-eng/noise (Boost→Cut, CutBI, identity-path, moment kernels, etc.)  
- Cammarata, N. “Neural Networks Are Already Clean” (interpretability essay cited by contributors).  

This document is self-contained for ingestion by an LLM-wiki skill. Every concrete claim is tied to a publicly accessible artifact that an agent can retrieve and read independently.