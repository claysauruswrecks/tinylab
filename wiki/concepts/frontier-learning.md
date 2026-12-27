---
title: Frontier Learning
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [llm, reinforcement-learning, grpo, curriculum, procedural-generation, frontier, regret, reasonin-gym]
sources: [raw/articles/faro-2026-frontier-learning.md]
related: [grpo-gradient-starvation, frontier-learning-vs-curriculum-baselines, implement-frontier-learning, klpo, critic-free-single-rollout-rl]
state: current
---
---
# Frontier Learning

## Definition

Frontier learning is open-ended GRPO post-training in which a procedural generator \(G:\mathcal{L}\to\) problems is queried online. A level \(\ell\in\mathcal{L}\) is one setting of the generator's task parameters. Training is kept on levels whose recent rollouts mix successes and failures. See [[grpo-gradient-starvation]] for why that band is the only place standard GRPO gets a nonzero group advantage.

The objective they state is held-out level performance,

\[
J(\theta)=\mathbb{E}_{\ell\sim\mathcal{L},\,x\sim\ell,\,y\sim\pi_\theta(\cdot\mid x)}[r(x,y)],
\]

with \(r\in\{0,1\}\) a deterministic verifier. Evaluation levels are excluded from seeding, exploration, and mutation.

## Why the frontier is an operational object

A problem is informative for GRPO iff at least one of \(n\) rollouts succeeds and not all succeed. Problem regret is

\[
\rho(x)=\mathbf{1}[s\ge 1]-s(x),\qquad s(x)=s/n.
\]

Level regret is \(\mathcal{R}(\ell)=\mathbb{E}_{x\sim\ell}[\rho(x)]\), estimated by a rolling window \(\mathcal{W}_\ell\) of the last \(n_w\) problems:

\[
\hat\rho(\ell)=\frac{1}{|\mathcal{W}_\ell|}\sum_{x\in\mathcal{W}_\ell}\rho(x).
\]

Priority adds staleness so dormant levels are revisited:

\[
P(\ell,t)=\mathcal{R}(\ell)+\lambda_s(t-t_\ell).
\]

This is the paper's stand-in for the zone of proximal development. It is not a new difficulty theory. It is a GRPO-native score that needs no extra rollouts and no monotone difficulty order. Contrast with [[frontier-learning-vs-curriculum-baselines]].

## Three mechanisms

1. Buffer \(\mathcal{B}\) of capacity \(B_{\max}\). Grid-seed by partitioning each attribute axis into equal cells and drawing one level per cell. Initialize \(\mathcal{R}(\ell)\leftarrow\mathcal{R}_0\). Admit a novel level; if full, evict \(\arg\min P(\ell,t)\).
2. Priority sampling. Each step draw \(n_\ell\) levels by a Zipf distribution over \(P(\ell,t)\) with temperature \(T_z\).
3. Expansion. With probability \(\phi\), replace a sampled level by \(\ell'\sim\mathrm{Uniform}(\mathcal{L})\). Otherwise, with state-dependent probability, mutate one attribute. Mutation is applied only to buffer-sampled levels, not to levels just drawn by exploration. Admit the mutant if novel.

Mutation probability from the window success rate \(\hat s(\ell)\):

\[
p_{\mathrm{mut}}(\ell)=
\begin{cases}
p_{\mathrm{inf}} & \hat s(\ell)\in(0.05,0.95)\\
p_{\mathrm{easy}} & \hat s(\ell)>0.95\\
p_{\mathrm{hard}} & \hat s(\ell)<0.05
\end{cases}
\]

Hard levels are almost never mutated. The search is meant to expand from the informative band and from levels the policy has just mastered, not to random-walk in the unsolvable region.

## Loop

Per step: sample levels from the buffer; maybe explore; maybe mutate; generate \(n_p\) problems per sampled level and \(n_r\) rollouts each; GRPO update; append rewards to each level's window; recompute regret and priority. Full agent procedure: [[implement-frontier-learning]].

## Evidence to replicate, not inflate

Reported greedy accuracy, mean over held-out levels, 4 seeds, 200 problems per eval level.

| Setting | Frontier learning | Best listed baseline | Note |
|---|---|---|---|
| Countdown, Qwen3-4B-Base, 200 steps | 50.9±0.5 | Domain rand. 44.7±1.7 | +13.9% relative |
| Sokoban, Qwen3-4B thinking, 200 steps | 45.2±1.9 | Uniform 39.5±1.3 | +10.0% relative |
| Decimal arithmetic, 200 steps | 34.7±3.6 | Domain rand. 31.0±2.8 | +11.9% relative |
| Dice, Qwen3-4B-Base, 500 steps | 71.8±6.2 | SEC 33.3±1.2 | hard 72.6, extra-hard 20.7; baselines under 5.5 on extra-hard |
| Largest island, Olmo3-7B-Instruct, 500 steps | 73.7±3.3 | PLR 52.0±5.3 | +41.7% relative |
| Countdown, Llama-3.2-3B-Instruct | 39.2±1.3 | second best | +16.0% relative |

Ablation on Dice: PLR+mutation 62.5±4.5; uniform+flat mutation 47.1±10.8; full method 71.8±6.2. The paper's own reading is that regret-guided mutation, not priority alone, drives the long-horizon gap. Easy bins saturate for every method.

## Limits an implementer must not paper over

The method requires a generator with explicit discrete or continuous parameters. Attribute neighborhoods are not a clean complexity order; difficulty is model-dependent. It does not fix other GRPO failures: entropy collapse, lazy likelihood displacement, or length blow-up. It will not transfer to a static contest-math corpus unless that corpus is given a searchable parameterization or an external proposer. Single-source numbers above should be re-read from the PDF tables before a paper claim. Confidence on the mechanism is high; confidence on exact table cells is medium until the PDF is checked.

## Related

- [[continual-learning-without-erasure]] — Delta 2026: pure base-weight sequential GRPO (Math→Code→Logic, zero replay) matched All-Linear DoRA + Dr. GRPO at 3.45× fewer tokens on Qwen3.5-4B; relevant as the adapter-free arm for any frontier-learning sequential stack
