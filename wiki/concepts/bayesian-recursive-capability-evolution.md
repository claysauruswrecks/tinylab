---
title: Bayesian Recursive Capability Evolution
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [bayesian, rsi, self-improvement, capability-routing, latent-state, inference]
sources: [raw/articles/recursive-self-improvement-working-definition.md, raw/articles/recursive-self-improvement-overview.md]
confidence: medium
state: draft
---

# Bayesian Recursive Capability Evolution

Also known as: **BRCE**, **Bayesian Recursive Self-Improvement**

## Overview

BRCE is a formalism that recasts recursive self-improvement as Bayesian inference and belief-space control over a capability archive. Posted 23 September 2026 on Preprints.org as *Bayesian Recursive Self-Improvement* by Yongchao Huang. DOI: [10.20944/preprints202609.2073.v1](https://doi.org/10.20944/preprints202609.2073.v1).

The formulation splits an observable meta-configuration (capability archive plus improvement-controller) from a latent self-world state (environment regime, context-dependent capability validity and competence, uncertain improvement effectiveness). A controlled state-space model and a posterior over that latent state are supposed to support routing, retention, active self-evaluation, structural comparison, and recursive self-modification.

## Mathematical Substrate

The keywords and claimed theorems are standard Bayesian decision tools:

- **Sequential Bayesian filtering / POMDP belief tracking** — controlled state-space model plus posterior over hidden "self-world" state
- **Bayesian experimental design** — "Expected information gain is conditional mutual information"
- **Bayes factors** — cost-sensitive structural comparison for keep / replace / restructure decisions
- **Real-options reasoning** — cost-free retention can preserve future option value
- **Belief-space control** — planning in the space of beliefs rather than raw world states
- **Contextuality under log loss** — proper scoring rule claim: a capability is context-sensitive if using it off-context worsens predictive log loss

The recursive step applies the same inference-and-control loop to the *controller* of the capability archive, not only to the skills in the archive.

## Relationship to BRCE

solidSF publicly presented BRCE as "our" Bayesian RSI paper in late September 2026. solidSF's practical stack includes:

- **Raspberry Pi 5 deployment** — low-resource RSI agents performing self-directed tool creation and operation
- **Weightless Bayesian agent ("Jesse")** — Dirichlet–multinomial memory, AST synthesis, compiler and test verifiers
- **Compute critique** — response-stage token generation is the wasted part of the current compute paradigm; Bayesian RSI is the more efficient alternative

Until the PDF and full author list are verified, treat BRCE as the formal object solidSF is pointing at, not as a confirmed solidSF-only manuscript.

## How BRCE Differs from Existing RSI Systems

2025–2026 produced empirical "Gödel-like" agents that BRCE answers at the formalism layer:

- **Darwin Gödel Machine** — archive of agents, empirical validation instead of proofs
- **Gödel Agent** — LLM rewrites its own logic
- **Red Queen Gödel Machine** — co-evolving evaluator
- **AIDE²** — research agent improves research agent
- **RRSI** — regularized harness edits
- **Dream-RSI** — history as a replay world
- **Recuris** — recursive memory evolution

BRCE's claimed difference: routing, retention, active self-evaluation, and self-modification all share one Bayesian state, instead of being separate heuristics.

## Partial Operationalizations in Existing Methods

The Bayesian line is not currently winning public leaderboards. It is the right language for questions the evolutionary methods handle with heuristics:

- **RRSI's critic and pruner** — when is a harness edit noise?
- **Recuris's validation gate** — when to retain a capability that is unused today?
- **Dream-RSI's off-policy scoring** — when to spend compute on a self-test?
- **Red Queen Gödel Machine's epoch-frozen utility** — when should the controller change?

## Classical Lineage

- **Good (1965)** — ultraintelligent machine: a machine that improves machine design can improve the improver
- **Schmidhuber's Gödel machine (2003–2007)** — self-modification allowed only with proof of net-positive utility
- **Hutter's AIXI** — Bayes-optimal action under a universal prior, computationally unbounded
- **Nivel & Thórisson's Bounded RSI (2013)** — on-the-job self-modeling, value-driven scheduling, designer-imposed bounds

## References

- Huang, Yongchao. *Bayesian Recursive Self-Improvement*. Preprints.org, 2026-09-23. DOI: [10.20944/preprints202609.2073.v1](https://doi.org/10.20944/preprints202609.2073.v1)
- solidSF announcement: [x.com/solidSF/status/2104932696900387220](https://x.com/solidSF/status/2104932696900387220)
- solidSF product pages: [rsi.solidsf.com](https://rsi.solidsf.com), [solidsf.com](https://solidsf.com)

## Related Pages

- [[recursive-self-improvement]] — RSI overview
- [[solidSF]] — the group that presented BRCE
- [[recursive-self-improvement-overview]] — BRCE analysis in context
- [[bennett-weakness]] — alternative theoretical account: weakness vs. simplicity
