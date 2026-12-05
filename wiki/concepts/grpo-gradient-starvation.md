---
title: GRPO Gradient Starvation
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [llm, reinforcement-learning, grpo, gradient-starvation, binary-reward, frontier-learning]
sources: [raw/articles/faro-2026-frontier-learning.md]
related: [frontier-learning, grpo-training, klpo, critic-free-single-rollout-rl, score-centering]
state: current
---
---
# GRPO Gradient Starvation

## Mechanism

GRPO (Shao et al., DeepSeekMath, [arXiv:2402.03300](https://arxiv.org/abs/2402.03300)) drops the critic. For prompt \(x\), sample group \(y_1,\ldots,y_n\sim\pi_\theta(\cdot\mid x)\), score with verifier \(r_i\), and set a group-relative advantage. The usual form is

\[
\hat A_i=\frac{r_i-\mu}{\sigma+\epsilon},\qquad \mu=\frac1n\sum_i r_i.
\]

The Frontier Learning HTML writes the scale as mean absolute deviation, \(\sigma=\mathrm{MAD}(\{r_i\})\), not standard deviation. Match the codebase you actually train with. Token loss is PPO-clipped:

\[
\min\big(r_{i,t}\hat A_i,\;\mathrm{clip}(r_{i,t},1-\epsilon,1+\epsilon)\hat A_i\big),
\]

averaged over tokens, then over the group. If every \(r_i\) is 0 or every \(r_i\) is 1, then \(\hat A_i=0\) for all \(i\). That is gradient starvation under binary rewards. [[token-cues-for-reasoning]] shows a data-side fix: token cues recover most of the RL accuracy gain without any gradient, by forcing the model into the mixed-success band through training-data co-occurrence. Frontier Learning finds the same band algorithmically.

Frontier Learning's regret \(\rho(x)=\mathbf{1}[s\ge 1]-s(x)\) is positive exactly on prompts that escape this degeneracy. See [[frontier-learning]].

## Sibling fixes that do not generate data

- **Sign advantage** \(A=2r-1\), argued to do pass@\(G\) failure descent when group-mean centering starves. Reported GSM8K result: 73.8 vs 28.4 for normalized DrGRPO at group size 4 ([arXiv:2605.07689](https://arxiv.org/html/2605.07689v1)).
- **Zero-reward barrier on star-graph search:** dense rewards, diversity bonuses, and credit-assignment fixes failed when the base model never sampled a correct trace; adding easier problems worked ([arXiv:2510.03971](https://arxiv.org/pdf/2510.03971)).
- **Lazy likelihood displacement** in search-integrated GRPO: likelihood of both correct and incorrect traces falls, then gradients explode. Likelihood-preserving token regularization is the proposed patch (Deng et al., ICML 2026, [PMLR](https://proceedings.mlr.press/v306/deng26k.html)).
- **Multi-task GRPO** from the same group (Ramesh et al., ICML 2026, [PMLR](https://proceedings.mlr.press/v306/ramesh26b.html)): tasks differ in how often they yield zero advantages, so naive multi-task GRPO is unbalanced. Relevant if one buffer mixes Countdown and Sokoban.

Data-side frontier tracking and advantage-side fixes are complementary. A project that only mutates levels can still collapse from likelihood displacement.
