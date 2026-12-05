---
title: Implement Frontier Learning
created: 2026-10-06
updated: 2026-10-06
type: query
tags: [llm, reinforcement-learning, grpo, procedural-generation, implementation, frontier-learning]
sources: [raw/articles/faro-2026-frontier-learning.md]
related: [frontier-learning, grpo-gradient-starvation, frontier-learning-vs-curriculum-baselines]
state: current
---
---
# Implement Frontier Learning

Agent goal: reproduce the training distribution controller, then swap generators. Do not start by changing the GRPO loss. Related: [[frontier-learning]], [[grpo-gradient-starvation]], [[frontier-learning-vs-curriculum-baselines]].

## Defaults from the HTML paper

Curriculum: \(B_{\max}=100\), grid seed of 8 levels, \(n_\ell=4\) levels per step, Zipf temperature \(T_z=1.0\), window \(n_w=16\), \(\mathcal{R}_0=0.5\), \(\phi=0.3\), \(p_{\mathrm{inf}}=0.4\), \(p_{\mathrm{easy}}=0.25\), \(p_{\mathrm{hard}}=0.02\), \(\lambda_s=0.05\).

GRPO: \(n_r=8\) rollouts per problem, \(n_p=16\) problems per level, batch 64, micro-batch 8, learning rate \(10^{-6}\), KL coefficient 0 by default and \(10^{-4}\) on 500-step runs, clip \(\epsilon=0.2\), asymmetric clip \(\epsilon_{\mathrm{low}}=0.2\), \(\epsilon_{\mathrm{high}}=0.28\) on long runs. Steps: 200 standard, 500 for Dice and Largest Island. Confirm Table 5 and Table 6 in the PDF before locking these.

Generators: `reasoning-gym` ([repo](https://github.com/open-thought/reasoning-gym)). Tasks used: Countdown, Sokoban, Dice, decimal arithmetic, largest island. Parameter axes reported: Countdown num/max-value/max-target; Sokoban grid, boxes, solution depth; Dice count and faces; decimal places, precision, terms; island grid, island count, island size. Hold out evaluation configs before seeding.

## Controller

```python
# Level is a hashable dict of generator kwargs.
# Buffer entry: regret, last_t, window of (success_rate, regret)

def regret(successes: int, n: int) -> float:
    s = successes / n
    return float(successes >= 1) - s

def priority(entry, t, lam=0.05) -> float:
    return entry.regret + lam * (t - entry.last_t)

def p_mut(mean_success: float) -> float:
    if mean_success < 0.05:
        return 0.02
    if mean_success > 0.95:
        return 0.25
    return 0.4

def mutate(level: dict, space: dict) -> dict:
    # Perturb exactly one attribute inside its legal range.
    # Discrete: step to a neighbor. Continuous: small relative noise, then clip.
    ...
```

Step order, matching Algorithm 1:

1. Grid-seed \(\mathcal{B}\). Set regret to 0.5.
2. Sample \(n_\ell\) levels with Zipf weights proportional to \(P(\ell,t)^{1/T_z}\).
3. For each sampled level, with probability \(\phi\) draw a uniform novel level, admit it, and replace.
4. For sampled levels that were not just explored, mutate with \(p_{\mathrm{mut}}\) from the window success rate. Admit if novel.
5. For each chosen level, build \(n_p\) problems and \(n_r\) completions. Score with the Reasoning Gym verifier.
6. Run the unchanged GRPO update on that batch.
7. Append \(\rho\) and \(s\) to the level window, recompute \(\hat\rho\), set `last_t`.

Zipf implementation: shift priorities to be positive before exponentiation. Evict only when an admission would exceed \(B_{\max}\), and evict the lowest \(P\), not the oldest.

## Baselines the paper actually claims against

- **Uniform:** seeded buffer, no new levels, uniform sample.
- **Domain randomization:** fresh draw each step from the seeding grid, no replay.
- **SEC:** fixed buffer, priority from absolute GRPO advantage with EMA 0.1.
- **PLR:** fixed buffer, priority from the same level regret, no mutation or exploration.

A valid reproduction must beat PLR and domain randomization on a held-out split, not only a random training draw. Report easy, medium, and hard bins separately. The paper's claim is that the gap opens on hard bins after the baselines plateau near step 200.

## Evaluation

Freeze eval levels before training and never let mutation enter them. Greedy decode, 200 problems per level, 4 seeds. Log, each step: fraction of groups with mixed rewards, mean \(\hat s\), mean regret, buffer turnover, and accuracy by difficulty bin. If mixed-group fraction falls to zero, the controller has left the frontier even if reward is high.

## Project variants that stay faithful

- **New Reasoning Gym task:** define the attribute space, grid seed, legal one-attribute mutation, and a heuristic binning only for reporting.
- **Multi-task:** one buffer per generator, or the task weights from Multi-Task GRPO, so a high-regret easy task does not dominate.
- **Static math:** do not call it frontier learning unless a proposer or a parameterized generator supplies the level space. Filtering inside MATH is a CoDaPO-style method.
- **Combine with a Sign advantage** only as an ablation. The paper's result is about the data distribution under standard group-mean GRPO.

## Failure checks

- **Mutation into invalid kwargs.** Clip to the generator schema and reject unscorable problems.
- **Window cold-start.** Use \(\mathcal{R}_0=0.5\) until \(n_w\) is filled; do not treat empty windows as zero regret.
- **All-hard buffer.** \(p_{\mathrm{hard}}=0.02\) will not rescue a seed that is entirely unsolvable. Add easier seeds, as in the zero-reward-barrier result.
- **Metric leakage.** Greedy eval accuracy is not the same as training pass@8. Report both.
- **Over-claim.** Relative gains on 200-step puzzle runs are about 10–16%. The large Dice number is a 500-step, extra-hard result against a stalled baseline.

## Source stack to pin

- Paper: [arXiv:2609.35426](https://arxiv.org/abs/2609.35426)
- Generators: [reasoning-gym](https://github.com/open-thought/reasoning-gym), [arXiv:2505.24760](https://arxiv.org/abs/2505.24760)
- GRPO: [arXiv:2402.03300](https://arxiv.org/abs/2402.03300)
- PLR: [arXiv:2010.03934](https://arxiv.org/abs/2010.03934)
- AdaRFT: [arXiv:2504.05520](https://arxiv.org/abs/2504.05520)
- Gradient starvation: [arXiv:2605.07689](https://arxiv.org/html/2605.07689v1), [arXiv:2510.03971](https://arxiv.org/pdf/2510.03971)
