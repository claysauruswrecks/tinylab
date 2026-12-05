---
---
title: Think–Prune–Train
created: 2026-09-21
updated: 2026-09-21
type: concept
tags: [elicitation, sft, reasoning, tiny-lm]
sources: [raw/articles/elicitation-playbook-star-tpt-quiet-star.md]
confidence: high
state: draft
---

# Think–Prune–Train (TPT)

A self-training loop that generates and prunes reasoning traces from answer-only data. No RL required.

## Loop

1. **Think** — sample step-by-step solutions from the current model.
2. **Prune** — keep only traces whose final answer matches gold. No teacher model, no process reward model.
3. **Train** — SFT on the pruned set.
4. Repeat with the new model.

## Key properties

- Ground-truth pruning is what stops collapse.
- Works on small models (Gemma2-2B GSM8K 41.9% → 57.6%).
- No RL required.
- Default first experiment for MathCAMPS + tiny LM.

## For tiny models (MathCAMPS)

- Sample n=8–32 traces per problem, temperature 0.7–1.0.
- Parse final answer with regex fallback.
- Score with MathCAMPS semantic match (not string equality).
- Keep only traces with well-formed tokens and non-empty think block.
- SFT on the pruned set with loss on think + final tokens only.
- Evaluate on frozen held-out split each round.

## Related

- [[elicitation-methods]]
- [[mathcamps]]
- [[klpo]]
- [[answer-conditioned-chain-degradation]] — why STaR rationalization needs fading to avoid unfaithful chains
