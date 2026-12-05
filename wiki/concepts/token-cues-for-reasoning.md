---
title: Token Cues for Reasoning
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [rlvr, grpo, cue-prefill, early-token, data-attribution, causal-intervention, reasoning-elicitation, klpo, kl-divergence]
sources: [raw/articles/token-cues-eliciting-reasoning-base-models.md]
related: [klpo, score-centering, training-inference-mismatch, critic-free-single-rollout-rl, grpo-gradient-starvation, frontier-learning, token-primitives, in-context-learning, eliciting-invented-reasoning-traces, think-prune-train, quiet-star, self-play-pretraining]
state: current
---
---
# Token Cues for Reasoning

One- or two-token openings ("token cues") elicit most of the reasoning accuracy that RL (RLVR/GRPO) adds to base language models. The effect comes from training-data co-occurrence, not new circuitry.

## Core finding

Base models already contain reasoning trajectories in their output distribution. Forcing a discovered cue token at the start of generation recovers 1.1–3× the base model's single-shot accuracy on math suites, often matching RL-trained counterparts.

## Results by model

| Model | Cue | MATH-500 | GSM8K | Note |
|---|---|---|---|---|
| Olmo-3-7B | `.\n\n Okay` | 42% → 78% | 45% → 86% | RL counterpart 75% |
| Qwen3-14B | ` Alright ,` | 72% → 87% | 84% → 95% | Matches RL |
| SmolLM3-3B | `.\n\n The` | 19% → 51% | 8% → 68% | Large gain |
| Llama-3.1-8B | (none) | no gain | — | Null result |

Cues are model- and mix-dependent. Llama-3.1-8B showed no gain under the same search.

## Cue discovery procedure

1. Beam search (width 20, depth 2) over response openings on ~30 training problems.
2. For each candidate, draw 16 continuations, extract answers, compute answer distribution.
3. Discard openings whose missing-answer rate exceeds no-cue rate by >10 points.
4. Select opening that minimizes average Shannon entropy of answer distribution.
5. Freeze the cue for all evaluation.

Effective cues combine a paragraph boundary (`.\n\n`) with a discourse marker ("Okay", "Alright", "The", "To"). They are often not the mode of the base model.

## Causal data interventions

Renaming cue tokens in mid-training data shifts the effect:
- "Okay" → "Chicken": prefilling `.\n\n Chicken` recovers the reasoning gain
- "Question:" → "Okay,": original cue loses benefit
- "step by step" → "duck duck goose": "Think duck duck goose" elicits reasoning

This proves the association is causal and local to training co-occurrence, not intrinsic to the string. [[critic-free-single-rollout-rl]] and [[grpo-gradient-starvation]] show the same principle: the model already has the capability, the training signal just needs to be non-zero on the right problems.

## Relation to RL

KL between base and RL next-token distributions peaks at the first 1–2 positions. Cue probability rises from ~0.14 to ~0.65 (Olmo) and ~0.04 to ~0.58 (Qwen) after RL. Forcing the cue before any RL step matches ~50–100 GRPO steps. Cue-forced RL reaches 300-step GRPO accuracy in ~100 steps.

## Safety implications

The same early-token mechanism modulates both reasoning and refusal:
- ` I 'm sorry` → high refusal on safe and unsafe prompts
- `.\n\n Okay` → harmful-response rate drops sharply (42.4% → 0.2%) on unsafe, still answers benign
- Paragraph-boundary cues can increase over-refusal

## Implementation

At inference, force the exact token sequence of the cue (including leading space/newlines) after the prompt, then sample normally. No weight update, no verifier. Store token IDs, not surface strings — tokenizer-dependent.

## Limitations

- Strongest in R1-Zero setting (RL on base); multi-stage SFT-then-RL may install additional behaviors
- Gains require mid-training mix containing synthetic reasoning traces with cue tokens
- HumanEval gains are smaller, sometimes negative
- Cue-forced accuracy does not improve pass@k diversity
- Not transferable across model families or data mixes
