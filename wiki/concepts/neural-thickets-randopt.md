---
title: Neural Thickets & RandOpt
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [thickets, randopt, perturb-select-vote, zeroth-order, test-time-compute, ensembling, self-consistency, model-soups, post-training, weight-space]
sources: [raw/articles/neural-thickets-randopt-report-2026.md]
confidence: high
state: current
---

# Neural Thickets & RandOpt — Random-Search Post-Training and Perturb-Select-Vote

> **Doc 19, ingested 2026-12-28.** Source: user-provided technical report (sha256 `a87ebc46…`), verified against six primary sources (arXiv API + paper HTML + OpenReview + GitHub). All six arXiv IDs resolve with matching titles/authors. ICML 2026 **spotlight** status confirmed via OpenReview forum `92oF5bU4cU` ("Decision: Accept (spotlight)", 2026-04-30) and PMLR v306 (gan26a). The report's headline numbers (MATH-500 63.3→74.7→81.3; >75% null-model lift in 10/12 pairs; N/K/selection-set sizes; σ=0.001) verified verbatim. Nine report-only or figure-level claims could not be verified and are listed under "Unverified / flagged" below.

## The claim (Gan & Isola, arXiv 2603.12228, ICML 2026 spotlight)

Pretraining does not produce one parameter vector θ; it produces a **distribution over parameters** whose support already contains a dense neighborhood of task-specific experts. In large, well-pretrained models that density is high enough that **random Gaussian perturbations + validation selection + majority-vote ensembling** can match or approach PPO, GRPO, and ES under matched training FLOPs. The authors' own framing (verified from the paper): "our goal is not to promote RandOpt as superior to alternative methods. Rather, we use it as a probe: its success suggests that post-training becomes easy once you have a strong pretrained representation."

**Two regimes** (paper's terms):
- **Needle-in-a-haystack** — small or undertrained models: the improving volume of weight space is negligible; structured optimization (GD, RL) is required. The paper states RandOpt "fails to improve performance" for very small models such as GPT-2 0.1B.
- **Thicket** — large, well-pretrained models: "the density is high enough that random guessing is effective for post-training"; for some tasks "density is so high that most Gaussian perturbations improve task accuracy."

## Quantitative measures (formulas verified verbatim from the paper)

**Solution density** — probability a random perturbation improves the task by at least margin m:

$$\delta(m) = \Pr_{\varepsilon\sim\mathcal{N}(0,\sigma^2 I)}\bigl[s(\theta+\varepsilon)\ge s(\theta)+m\bigr]$$

- s(·) = scalar reward/accuracy; σ = 0.001 in the paper's experiments (verified).
- Density rises **monotonically with model scale** (verified; Fig 3, Qwen-2.5 instruction-tuned models, 0.5B–32B range verified in text).
- The report's specific band "near 0% at 0.5B to 50–60% at 32B" is **figure-level** — see flagged claims.

**Spectral discordance** — diversity of the specialists (verified verbatim):

$$\mathcal{D}=1-\frac{1}{M(M-1)}\sum_{j\neq k}C_{jk}$$

- C = Pearson correlation matrix of percentile ranks of N random seeds across M tasks. Higher 𝒟 = more orthogonal specialization.

## RandOpt algorithm (verified operating points)

1. Sample N perturbations: θᵢ = θ + σᵢ·εᵢ, εᵢ ~ N(0, I), σᵢ drawn from a discrete scale set Σ (Asilis verifies σ ∈ {0.5, 1, 2}×10⁻³ in their reproduction).
2. Score each on a selection set D_sel; keep top K by score.
3. Inference: run the K members, extract final answers, **majority vote**.

Verified operating points: **N ∈ [1000, 5000]**, **K = 50**, **|D_sel| = 200** labeled examples (Dufour: "selection set of 200 target-task examples"; Asilis: m=200). Fully parallel and gradient-free: 𝒪(1) training steps vs 𝒪(T) sequential updates for baselines; inference cost is K× higher (paper's own complexity claim, verified).

**Evaluation setup (verified):** 7 tasks (Countdown, GSM8K, MATH-500, OlympiadBench, MBPP, ROCStories, USPTO); models Qwen2.5-0.5B/1.5B/3B/7B/32B, OLMo-3-7B(-Instruct), Llama-3.1-8B-Instruct; base and instruct variants; "all run with equal training flops" vs PPO/GRPO/ES.

**Efficiency (verified from OpenReview rebuttal):** Countdown speedrun to 70% accuracy — RandOpt **3.2 min** (200 GPUs, N=2000, K=50, OLMo3-7B-Instruct) vs GRPO **1.1 h** vs PPO **10 h**; total compute 3×10¹⁸ vs 6×10¹⁸ vs 2×10¹⁹ FLOPs.

**Distillation (verified, paper §7 + rebuttal):** top-50 ensemble → 25,000 responses on 500 training examples with hard-sample filter; "comparable to the ensemble" — Qwen2.5-1.5B-Inst: base 58.8 → distill **74.9** (RandOpt 76.4); Qwen2.5-3B-Inst: base 79.8 → distill **84.3** (RandOpt 87.1). VLM extension (rebuttal Table 7): Qwen2.5-VL-3B-Inst GQA 56.6 → **69.0** (+12.4).

**Resources (verified):** code https://github.com/sunrainyg/RandOpt (MIT, ~660★, created 2026-02-18, repo title states ICML 2026 Spotlight); project page https://thickets.mit.edu/ (interactive figures); Iterative RandOpt blog post July 2026 (paper mentions it; repo has an `iterative-randopt` branch).

## Critique 1 — Dufour et al. (arXiv 2610.40649, Kyutai): the geometry is unnecessary

Dufour, Gardès, Dravid, Pérez, Landrieu. "Rethinking Neural Thickets Without Weight Perturbations." Project page https://kyutai.org/logit-psv/.

- **Single decoder block suffices.** OLMo-3-7B-Instruct, Countdown, K=50: greedy base **66.6%** → full-weight PSV **90.8%**; "perturbing only a single decoder block already recovers much of this gain"; every block improves over base, later blocks most effective; all components of the first block recover ≥85% of the full-weight gain (Fig 3).
- **Logit-PSV on a frozen model.** Add Gaussian bias to output logits only (ℓᵢ = ℓ + σεᵢ, ε ~ N(0, I_V), bias fixed across steps and inputs); matches or exceeds full-weight PSV on most reasoning tasks. MATH-500 (OLMo-3-7B-Instruct): greedy **63.3%** → full-weight PSV (N=1000) **74.7%** → logit-PSV **81.3%** (report's triple, verified verbatim).
- **First-order analysis:** small weight perturbations act primarily through the logit shifts they induce.
- **PSV template:** reinterprets Neural Thickets as an instance of Perturb-Select-Vote, connecting it to perturb-and-MAP (Papandreou & Yuille 2011), best-of-N (Cobbe et al. 2021), self-consistency (Wang et al. 2023), verifier-guided selection.
- **Table 1 (verified verbatim; OLMo-3-7B-Instruct, K=50):**

| task | base | soup | thicket (N=5000) | TT-MV (T=0.7) | logit PSV (N=1000) |
|---|---|---|---|---|---|
| countdown | 66.6 | 68.4 | 91.7 | 92.1 | 90.7 |
| GSM8K | 87.5 | 87.6 | 89.8 | 89.4 | 91.9 |
| MATH-500 | 63.3 | 62.0 | 80.7 | 77.7 | 81.3 |
| OlympiadBench | 38.0 | 36.5 | 48.3 | 49.8 | 52.5 |
| MBPP | 64.3 | 66.1 | 76.1 | 74.4 | 73.2 |
| ROCStories | 65.2 | 65.3 | 65.6 | 65.3 | 65.8 |
| USPTO | 28.6 | 31.9 | 42.6 | 36.3 | 42.7 |

  Paper's own summary: "Despite a 5× smaller search budget, logit PSV matches or exceeds full-weight PSV on five of seven tasks; TT-MV does so on two." The **soup column** (weight averaging) never matches voting — it supports the report's §3.3 claim, though the evidence is Dufour's, not G&I's (G&I never discusses averaging/soups).
- **TT-MV caveat (verified):** on *weak* base models TT-MV fails — Qwen2.5-1.5B-Instruct USPTO: TT-MV ≤6.9% vs full-weight PSV 24.9%; Countdown TT-MV peaks at 34.3% (T=0.12) < PSV 37.4%. PSV matters when the base model is weak.
- **Reproduction honesty (verified):** Dufour's own run of the released code gives +25.2/+14.0/+19.0/+10.4/+11.0/+2.1/+0.7 vs the originally reported +20.2/+15.8/+13.1/+9.2/+6.7/+6.6/+0.5.
- **Conclusion (verified):** "The gains of Neural Thickets do not require perturbing the full model... These findings do not rule out useful local structure in weight space, but show that it is not required for the gains studied here." In vision (DINOv3, earth observation), gains under domain shift likewise arise primarily at the classifier output.

## Critique 2 — Asilis, Hong, Sharan (arXiv 2611.01262): random search does not discover task experts

"Does Random Search Discover Task Experts? Revisiting Neural Thickets." Code: https://github.com/asil012/RevisitingNeuralThickets. Setup (verified): OLMo-3-7B-Instruct + Qwen2.5-Instruct 3B/7B/32B; Countdown/GSM8K/MBPP; N=5000 (Qwen-32B: N=1000); σ∈{0.5,1,2}×10⁻³; TT-MV at T=0.6, top-p=0.95.

- **Selection-noise null model.** "For 10 of the 12 model–task pairs we study, a simple null model of pure selection noise predicts more than 75% of the top expert's reward lift" (abstract, verified verbatim). On all three OLMo tasks the null predicts >85% of rank-1 lift; at m=200 it predicts 6.72 of the 7.89 reward points (~85%).
- **Lift decays with selection-set size m:** 7.89 points at m=200 → 3.94 at m=1600 — consistent with overfitting the top-1 expert to the selection questions.
- **Held-out gains vanish.** OLMo rank-1 experts: mean gain of only **+0.16** accuracy points across the three tasks (Countdown +0.44, GSM8K −2.03, MBPP +2.08) — "within the run-to-run variability" of the unperturbed model. Greedy decoding alone is nondeterministic: anchor answers disagree **6.1%** across five runs.
- **The Qwen Countdown exception has a catch.** Qwen-3B/7B retain held-out gains of 12.2/11.4 points (Qwen-3B rank-1: 26.8% vs anchor 14.6%) — but ~83–94% comes from answering *more* questions (valid expression extracted), not solving them better. Countdown credits only valid expressions, so format compliance masquerades as skill.
- **TT-MV ≈ RandOpt.** "RandOpt is statistically indistinguishable from TT-MV in 10 of the 12 model–task settings"; in the remaining 2 (Qwen 7B/32B Countdown) RandOpt slightly outperforms TT-MV by ~2%. On OLMo Countdown, anchor majority voting outperforms RandOpt for every K≥3.
- Full N=5000 search yields +0.44 points on OLMo Countdown — within noise.

## Synthesis — what survives (PSV template)

The geometric "thicket of weight-space experts" story is **not required** for the gains: frozen-model logit noise (Dufour) and plain temperature sampling + vote (Asilis) reproduce most of it. What survives is a clean, training-free recipe:

1. **Generate diversity** — weight noise, logit noise, or temperature sampling.
2. **Select** — validation-scored top-K (but beware selection-set overfitting: the null model explains most of the apparent lift).
3. **Aggregate by voting** — voting beats weight averaging (Dufour Table 1 soup column).

The practical reading: post-training "easy-ness" at scale is real (G&I's probe result stands under matched FLOPs), but the *mechanism* is output diversity + selection + voting, not the discovery of pre-existing geometric experts. On weak base models, PSV still beats TT-MV — that is where perturbation-based methods earn their keep.

## Unverified / flagged claims (per policy)

1. **"Near 0% at 0.5B to 50–60% at 32B" density band** — monotonic rise verified; the specific band is figure-level (Fig 3). Paper text supports "most Gaussian perturbations improve accuracy" on some tasks; Asilis cites G&I Fig 3a as "up to 45% of random weight perturbations produce a task expert that improves the anchor by 15%+". The 50–60% figure is not corroborated in any verified text.
2. **"Perturbing a single decoder block recovers most of the gain"** — Dufour's wording is "much of this gain" (report slightly strengthens).
3. **"Statistically indistinguishable from, or worse than, TT-MV"** — Asilis body: indistinguishable in 10/12; RandOpt ~2% *better* in the other 2. "Or worse than" is not supported by the body's breakdown (the abstract's "often matched or outperformed" is looser).
4. **"Neural Thickets finds that voting outperforms averaging"** (§4.2) — G&I never discusses averaging/soups; the soup-vs-vote evidence is Dufour's Table 1.
5. **Logit-noise σ "typically 0.1–1.0"** (§5) — Dufour states σ>0 controls noise scale (Eq 4) but gives no range in the verified text; this is the report's practical note.
6. **"Population Serving... that cites Neural Thickets"** (§4.4) — the BAIR blog exists (2026-12-21, Gupta/Ellis/Anumanchipalli/Choshen: "serve a population of N perturbations of a common model, score each perturbation on the traffic it receives, and periodically merge") and matches the description, but the fetched text does not cite Neural Thickets (it cites Qiu et al. 2026, Schweighofer et al. 2026).
7. **"+17.9% on GSM8K for PaLM-540B"** (§4.1) — +17.9% verified from the self-consistency abstract; the abstract does not tie the figure to PaLM-540B (PaLM-540B is the paper's primary model).
8. **"Gains appear even on base (non-instruct) models"** (§2.2) — the paper evaluates base and instruct variants; the specific claim is not broken out in the verified text.
9. **Iterative RandOpt blog URL** (thickets.mit.edu/blogs/iter_randopt.html) — repo confirms an `iterative-randopt` branch and the paper a July 2026 blog post; the exact URL was not fetched.

## tinylab hooks

- **Scale floor.** G&I's own result: RandOpt fails below ~1.5B (GPT-2 0.1B explicitly). tinylab's tiny models live in the needle-in-a-haystack regime — structured optimization (the ZO/ES/forward-only lineage: [[zeroth-order-optimization-landscape]], [[dust-zeroth-order-pretraining]], [[relay-forward-only-pretraining]]) remains necessary for tinylab-scale *training*. The thicket regime is a frontier-scale phenomenon.
- **Inference-time boost is nearly free — with a caveat.** TT-MV/logit-PSV need no training, but Dufour shows TT-MV fails on weak base models (Qwen-1.5B USPTO: ≤6.9% vs PSV 24.9%). For tinylab's small models, plain temperature voting will likely underperform; weight- or logit-PSV is the fallback when the base is weak.
- **Elicitation framing.** "Experts already dense around pretrained weights" is the elicitation side of [[elicitation-vs-acquisition]] — but Asilis's null-model result is a caution: apparent "experts" are mostly selection noise. Do not over-read elicitation claims from top-K lift.
- **ZO lineage connection.** RandOpt is zero-order *adaptation/selection*, not training; PSV is the bridge between weight-space ES (Salimans 2017, EGGROLL — index section 18) and inference-time ensembling.
- **Soups vs voting.** Dufour Table 1: averaging never matches voting at K=50. Relevant if tinylab ever considers merging perturbed checkpoints instead of ensembling them.

## Related

- [[zeroth-order-optimization-landscape]] — ZO prior art; RandOpt is the post-training/inference-time sibling of the training-time ZO methods covered there
- [[linear-mode-connectivity]] — why nearby solutions can be averaged or voted; Dufour cites mode connectivity + model averaging
- [[elicitation-vs-acquisition]] — thickets are the "experts already exist" side of the debate; Asilis is the caution
- [[dust-zeroth-order-pretraining]] — forward-only training lineage (contrast: RandOpt needs no forward passes for training, only for selection)
- [[relay-forward-only-pretraining]] — forward-only pretraining; ES mentioned there
- [[kronlstm-kronecker-delta-rule]] — doc 18; another 2026 post-training/architecture paper with a recorded review outcome

## References

1. Gan, Y. & Isola, P. (2026). Neural Thickets: Diverse Task Experts Are Dense Around Pretrained Weights. ICML 2026 spotlight. arXiv https://arxiv.org/abs/2603.12228 · OpenReview `92oF5bU4cU` · PMLR v306/gan26a · https://thickets.mit.edu/ · https://github.com/sunrainyg/RandOpt
2. Dufour, N., Gardès, E., Dravid, A., Pérez, P., Landrieu, L. (2026). Rethinking Neural Thickets Without Weight Perturbations. arXiv https://arxiv.org/abs/2610.40649 · https://kyutai.org/logit-psv/
3. Asilis, J., Hong, G., Sharan, V. (2026). Does Random Search Discover Task Experts? Revisiting Neural Thickets. arXiv https://arxiv.org/abs/2611.01262 · https://github.com/asil012/RevisitingNeuralThickets
4. Wang, X. et al. (2023). Self-Consistency Improves Chain of Thought Reasoning in Language Models. ICLR 2023. arXiv https://arxiv.org/abs/2203.11171
5. Wortsman, M. et al. (2022). Model soups. ICML 2022. arXiv https://arxiv.org/abs/2203.05482
6. Hayes, C.F., Meyerson, E., Schweighofer, K., Dailey, R., Hodjat, B., Miikkulainen, R., Qiu, X. (2026). Beyond the Best Guess: Improving LLM Solution Coverage with Evolution Strategies. arXiv https://arxiv.org/abs/2608.12679
7. BAIR blog (2026-12-21). Learning Continually from Inference Compute (Population Serving). https://bair.berkeley.edu/blog/2026-12-21/population-serving/