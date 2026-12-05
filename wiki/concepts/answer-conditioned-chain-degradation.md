---
---
title: Answer-Conditioned Chain Degradation
created: 2026-09-21
updated: 2026-09-21
type: concept
tags: [elicitation, reasoning, distillation, tiny-lm]
sources: [raw/articles/elicitation-playbook-star-tpt-quiet-star.md]
confidence: high
state: draft
---

# Answer-Conditioned Chain Degradation

STaR's rationalization pass is useful for coverage. It is also the known way to generate plausible-but-unfaithful chains that can hurt distillation.

## The problem

When a model is shown the gold answer and asked to invent a trace that reaches it, the resulting trace may look correct but be unfaithful — it did not actually cause the answer, it was generated *backward* from the answer.

## Evidence

Cite: *Answer-Conditioned Chains of Thought Degrade Verifiable-Reasoning Distillation* (2026).  
https://arxiv.org/html/2607.14552v1

## Mitigation for STaR/TPT

Mix:

- **>=70% answer-blind traces** that happened to be correct
- **<=30% hinted traces**, and drop the hinted share each iteration

Use rationalization to get off the floor, then fade it out.

## Detection

After a model invents a trace for problem A, ask the linked `followup_to` item (incremental or counterfactual variation) **without** showing the original trace. If accuracy on follow-ups does not rise with pass@1 on the parent, the traces are answer-hacks, not reasoning.

## Related

- [[think-prune-train]]
- [[mathcamps]]
