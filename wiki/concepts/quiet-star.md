---
---
title: Quiet-STaR
created: 2026-09-21
updated: 2026-09-21
type: concept
tags: [elicitation, rl, reasoning, tiny-lm]
sources: [raw/articles/elicitation-playbook-star-tpt-quiet-star.md]
confidence: high
state: draft
---

# Quiet-STaR

A method where a model learns to emit thoughts because they help next-token prediction, without external traces in the corpus.

## Mechanism

- Learnable delimiters `<|startofthought|>` / `<|endofthought|>` (initialized from an em dash).
- At many token positions during forward pass, sample a short rationale in parallel.
- REINFORCE upweights rationales that raise likelihood of upcoming tokens (including gold answer).
- Mixing head blends "with thought" and "without thought" predictions so training does not explode.

## Key insight

Traces are never present in the original corpus — they are invented on the fly because they help prediction. This is the closest published method to "the corpus has no traces, but we have reserved think tokens."

## Original vs. tiny model use

Original runs were on Mistral-7B with C4 / OpenWebMath continued pretraining. High compute (tokenwise parallel thoughts). For a tiny model, use the **idea** (special tokens + reward for thoughts that help the answer), not the full parallel algorithm.

## Quiet-STaR-lite for tiny models

If after TPT/GRPO the model still never emits `<|think|>` unless forced:

1. After the problem, force-sample a short think block (4–16 tokens) between special tokens.
2. Reward = improvement in log-prob of the gold answer tokens given the think block, versus given an empty think block.
3. Train only the think-token path with REINFORCE; teacher-force the gold answer.

That is Quiet-STaR reduced to "one thought per problem, reward = does it help the answer."

## References

- https://arxiv.org/abs/2403.09629
- https://github.com/ezelikman/quiet-star
- https://github.com/expz/quiet-star

## Related

- [[elicitation-methods]]
- [[think-prune-train]]
- [[token-primitives]]
