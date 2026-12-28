---
title: "Neural Thickets, RandOpt, and the Geometry of Post-Training Diversity — Raw Capture"
source: user attachment web-edf941e9b7eb55d5-pasted.txt
source_sha256: a87ebc46c86b3b4040e76fef32ede87d1f791b8bea7816aeceef02530cf34a38
captured: 2026-12-28
doc: 19
type: raw-capture
sha256: 883aa75640556538ca17a0257162c39eb41df52792df11a1e57d4a4fc77d45cd
ingested: 2026-12-28
---

> **Verification note (2026-12-28).** Every arXiv ID and headline number in this report was checked against primary sources before indexing.
>
> - All 6 IDs resolved via the arXiv API with matching titles/authors: `2603.12228` (Gan & Isola), `2610.40649` (Dufour, Gardès, Dravid, Pérez, Landrieu), `2611.01262` (Asilis, Hong, Sharan), `2203.11171` (Wang et al.), `2203.05482` (Wortsman et al.), `2608.12679` (Hayes, Meyerson, Schweighofer, Dailey, Hodjat, Miikkulainen, Qiu).
> - ICML 2026 **spotlight** status confirmed via OpenReview forum `92oF5bU4cU` ("Decision: Accept (spotlight)", Program Chairs, 2026-04-30) and PMLR v306 (gan26a).
> - MATH-500 triple (63.3 → 74.7 → 81.3) verified verbatim from the Dufour et al. paper (full-weight PSV at N=1000 = 74.7; logit-PSV = 81.3).
> - Asilis null-model finding (>75% of top-expert lift in 10/12 model–task pairs) verified verbatim from the abstract; supporting numbers (6.72/7.89 at m=200, +0.16 held-out mean, 6.1% greedy nondeterminism) verified in the paper body.
> - RandOpt operating points (N∈[1000,5000], K=50, |D_sel|=200, σ=0.001) verified against Gan & Isola + Dufour + Asilis.
> - Dufour Table 1 (OLMo-3-7B-Instruct, K=50: base/soup/thicket/TT-MV/logit-PSV across 7 tasks) transcribed verbatim; the soup column supports the report's "averaging underperforms voting" claim.
> - Rebuttal-only numbers (Countdown speedrun 3.2 min vs GRPO 1.1 h vs PPO 10 h; VLM GQA 56.6→69.0) verified from the OpenReview rebuttal.
> - Report-only or figure-level claims that could NOT be verified are listed in the concept page's "Unverified / flagged" section (e.g., the "50–60% at 32B" density band, logit-σ 0.1–1.0 range, Population Serving citing Neural Thickets).
>
> The report body below is reproduced verbatim from the attachment.

---

# Technical Report: Neural Thickets, RandOpt, and the Geometry of Post-Training Diversity in Large Language Models

**Document Type**: Comprehensive research synthesis for local agent ingestion and independent implementation  
**Version**: 1.0 (December 2026)  
**Intended Use**: LLM-wiki skill ingestion; seed for frontier local AI research on gradient-free adaptation, inference-time scaling, and weight-space geometry  
**Primary Sources**: Gan & Isola (ICML 2026 Spotlight), subsequent critiques (Dufour et al., Asilis et al.), and related literature

---

## 1. Executive Summary

Neural Thickets (Gan & Isola, 2026) proposes that the outcome of large-scale pretraining is best viewed not as a single parameter vector \(\theta\), but as a distribution over parameters whose support already contains a dense neighborhood of task-specific experts. In sufficiently large, well-pretrained models this density becomes high enough that simple random Gaussian perturbations of the pretrained weights, followed by validation-based selection and majority-vote ensembling, can match or approach the performance of far more expensive sequential post-training methods such as PPO, GRPO, and Evolution Strategies (ES).

The algorithm realizing this idea is called **RandOpt**. Subsequent work has shown that the geometric "thicket of weight-space experts" explanation is neither necessary nor fully supported. Equivalent or superior gains are obtained by perturbing only the output logits of a completely frozen model (Logit-PSV), and in many settings pure test-time majority voting over temperature samples from the base model (TT-MV / self-consistency) already accounts for most of the reported improvement. The practical value that remains is therefore a clean, training-free recipe for generating and selecting diverse predictors and aggregating them by voting.

This report supplies the technical details, quantitative results, mathematical definitions, critical re-analyses, and exhaustive pointers needed for local agents to re-implement, ablate, and extend these ideas on frontier open models.

---

## 2. Core Hypothesis and Definitions

### 2.1 The Neural Thicket Hypothesis

Gan & Isola formalize the following claim:

- Small or insufficiently pretrained models live in a **needle-in-a-haystack** regime: the volume of weight space that improves a given downstream task is negligible, so structured optimization (gradient descent, RL, etc.) is required.
- Large, well-pretrained models live in a **thicket** regime: a substantial fraction of random Gaussian perturbations around the pretrained weights improve the task, and these improving solutions are diverse (specialists rather than generalists).

Two quantitative measures are introduced:

**Solution Density**
\[
\delta(m) = \Pr_{\varepsilon\sim\mathcal{N}(0,\sigma^2 I)}\bigl[s(\theta+\varepsilon)\ge s(\theta)+m\bigr]
\]
where \(s(\cdot)\) is a scalar reward or accuracy on a target task and \(\sigma\) is typically \(0.001\). Density rises monotonically with model scale (e.g., from near 0 % at 0.5 B to 50–60 % at 32 B on several reasoning tasks).

**Spectral Discordance** (diversity of specialists)
\[
\mathcal{D}=1-\frac{1}{M(M-1)}\sum_{j\neq k}C_{jk}
\]
where \(C\) is the Pearson correlation matrix of percentile ranks of \(N\) random seeds across \(M\) tasks. Higher \(\mathcal{D}\) indicates more orthogonal specialization.

Project page with interactive figures: https://thickets.mit.edu/

### 2.2 RandOpt Algorithm (Full-Weight Perturb-Select-Vote)

**Pseudocode** (adapted from the paper):

```text
# Training / Selection phase (fully parallel, gradient-free)
for i = 1 to N:
    σ_i ~ Σ          # discrete set of scales, often {1e-3, ...}
    ε_i ~ N(0, I)
    θ_i ← θ + σ_i * ε_i
    v_i ← evaluate(θ_i, D_sel)   # typically |D_sel| = 200 labeled examples

I_top ← indices of the K highest v_i

# Inference phase
def predict(x):
    answers = []
    for i in I_top:
        y_i ← greedy_decode(θ_i, x)   # or temperature sample
        answers.append(extract_final_answer(y_i))
    return mode(answers)   # majority vote
```

Typical operating points reported: \(N\in[1000,5000]\), \(K=50\).

**Key empirical claims** (Gan & Isola):
- Competitive with or superior to GRPO and ES under matched training FLOPs on Countdown, GSM8K, MATH-500, MBPP, etc.
- Gains appear even on base (non-instruct) models.
- Distillation of the top-\(K\) ensemble back into a single model recovers most of the ensemble performance.

Code: https://github.com/sunrainyg/RandOpt  
arXiv: https://arxiv.org/abs/2603.12228 (ICML 2026 Spotlight)

---

## 3. Critical Re-analyses

### 3.1 Rethinking Neural Thickets Without Weight Perturbations (Dufour et al., 2026)

**Core finding**: The geometric weight-space explanation is unnecessary.

- Perturbing a single decoder block recovers most of the gain.
- Adding a random Gaussian bias solely to the output logits of a **completely frozen** model (Logit-PSV) matches or exceeds full-weight RandOpt on most reasoning tasks.
- Example (OLMo-3-7B-Instruct, MATH-500):
  - Greedy base: 63.3 %
  - Full-weight PSV (\(N=1000\), \(K=50\)): 74.7 %
  - Logit-PSV: 81.3 %

A first-order analysis shows that small weight perturbations act primarily through the logit shifts they induce. The method is therefore re-interpreted as a general **Perturb-Select-Vote (PSV)** template that unifies Neural Thickets with classical inference-time techniques (sampling, self-consistency, verifier-guided selection).

arXiv: https://arxiv.org/abs/2610.40649  
Project page: https://kyutai.org/logit-psv/

### 3.2 Does Random Search Discover Task Experts? (Asilis, Hong, Sharan, 2026)

**Core findings**:
- Apparent lift of the single best-of-\(N\) perturbation decays rapidly with the size of the selection set, consistent with overfitting to the selection questions. A pure selection-noise null model explains >75 % of the top-expert lift in 10 of 12 model–task pairs.
- Advantages largely vanish on held-out data or fall inside the run-to-run variance of the unperturbed model.
- Majority voting over the top-\(K\) weight-perturbed models (RandOpt) is statistically indistinguishable from, or worse than, majority voting over \(K\) temperature samples drawn from the **base** model (TT-MV) in the large majority of settings.

arXiv: https://arxiv.org/abs/2611.01262

### 3.3 Synthesis of the Critique

The original geometric story is incomplete. The dominant mechanisms are:
1. Generation of output diversity (whether by weight noise, logit noise, or temperature sampling).
2. Validation-based selection of higher-quality members.
3. Majority-vote aggregation.

Weight averaging of the selected experts underperforms discrete selection + voting, consistent with classic observations that ensembles and model soups have different operating regimes.

---

## 4. Prior and Related Work (Exhaustive Pointers)

### 4.1 Self-Consistency / Test-Time Majority Vote
- Wang et al., "Self-Consistency Improves Chain of Thought Reasoning in Language Models," ICLR 2023.  
  https://arxiv.org/abs/2203.11171  
  Original demonstration that sampling multiple CoT paths and majority-voting the final answer yields large gains (e.g., +17.9 % on GSM8K for PaLM-540B).

### 4.2 Model Soups and Weight Averaging
- Wortsman et al., "Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time," ICML 2022.  
  https://arxiv.org/abs/2203.05482  
  Averaging fine-tuned checkpoints lying in the same loss basin improves accuracy at zero extra inference cost. Relevant contrast: Neural Thickets finds that **voting** the discrete experts outperforms averaging them.

### 4.3 Evolution Strategies and Gradient-Free Optimization for LLMs
- Multiple 2025–2026 works compare ES directly to GRPO on reasoning tasks. ES often preserves higher pass@k and broader solution coverage because it does not collapse the output distribution as aggressively as RL.  
  Representative: https://arxiv.org/abs/2608.12679 (and related OpenReview threads).

### 4.4 Other Closely Related Lines
- Population-based training and evolutionary strategies (classic).
- Test-time training / TTT and verifier-guided selection.
- Mode connectivity and linear mode connectivity literature (explains why nearby solutions can be averaged or voted).
- Recent work on "Population Serving" (serving slightly perturbed copies and periodically merging) that cites Neural Thickets.

---

## 5. Implementation Notes for Local Research

**Minimal viable Logit-PSV** (recommended starting point for agents):
1. Load a frozen open model (e.g., Qwen2.5-7B-Instruct, OLMo-3-7B-Instruct, Llama-3.1-8B-Instruct).
2. Generate \(N\) random logit bias vectors \(\varepsilon_i\sim\mathcal{N}(0,\sigma^2 I_{\text{vocab}})\).
3. Score each biased model on a small held-out selection set (\(\approx 100\)–\(200\) examples of the target task).
4. Keep top \(K\) (start with \(K=20\)–\(50\)).
5. At inference, run the \(K\) members (or simply sample \(K\) times with temperature from the base model) and majority-vote the extracted final answers.

**Practical considerations**:
- \(σ\) for logit noise is typically tuned on the order of 0.1–1.0 (task-dependent).
- Extraction of the "final answer" must be robust (regex, boxed answer, JSON schema, etc.).
- For open-ended generation, replace majority vote with clustering + LLM-as-judge or embedding-based consensus.
- Memory: full-weight copies are expensive; logit-only or single-block perturbation is far cheaper.
- Distillation path (Iterative RandOpt): train a single student on the ensemble's outputs to collapse inference cost.

**Suggested ablations for local agents**:
- Full-weight vs single-block vs logit-only vs pure temperature sampling.
- Effect of selection-set size on held-out generalization.
- Weight averaging of top-\(K\) versus voting.
- Interaction with existing RL post-training (does RandOpt/PSV still help after GRPO?).
- Scaling of solution density on the newest open frontier models (70 B+).

---

## 6. Open Questions and High-Value Research Directions

1. **Non-biased diversity**: Can we generate higher-quality, less correlated diversity than isotropic Gaussian noise (e.g., structured low-rank noise, learned perturbation distributions, or contrastive selection)?
2. **Compositionality**: When do nearby experts for different tasks remain composable under merging or simultaneous voting? (See recent OpenReview work on cross-task merging in Neural Thickets.)
3. **Inference-time compute scaling laws** under PSV-style selection versus pure self-consistency.
4. **Continual / multi-task thickets**: Can a single dense neighborhood support many tasks without interference?
5. **Theoretical characterization** of the conditions under which logit noise, weight noise, and temperature sampling become equivalent.

---

## 7. Key References (Exhaustive)

1. Gan, Y. & Isola, P. (2026). Neural Thickets: Diverse Task Experts Are Dense Around Pretrained Weights. ICML 2026 Spotlight.  
   https://arxiv.org/abs/2603.12228  
   https://thickets.mit.edu/  
   https://github.com/sunrainyg/RandOpt

2. Dufour, N. et al. (2026). Rethinking Neural Thickets Without Weight Perturbations.  
   https://arxiv.org/abs/2610.40649  
   https://kyutai.org/logit-psv/

3. Asilis, J., Hong, G. & Sharan, V. (2026). Does Random Search Discover Task Experts? Revisiting Neural Thickets.  
   https://arxiv.org/abs/2611.01262

4. Wang, X. et al. (2023). Self-Consistency Improves Chain of Thought Reasoning in Language Models. ICLR 2023.  
   https://arxiv.org/abs/2203.11171

5. Wortsman, M. et al. (2022). Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time. ICML 2022.  
   https://arxiv.org/abs/2203.05482

6. Project updates and Iterative RandOpt blog: https://thickets.mit.edu/blogs/iter_randopt.html

7. Related ES vs GRPO geometry papers (2026 OpenReview / arXiv threads comparing evolutionary strategies to GRPO).

---

This document is intentionally dense and self-contained so that a local agent equipped with an LLM-wiki skill can retrieve any subsection, follow the links, and begin implementation or further literature review without additional context. All numerical claims above are taken directly from the cited papers or their public project pages; agents should re-verify on the exact model and task of interest.