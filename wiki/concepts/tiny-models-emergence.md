---
title: Tiny Models — Emergence of Reasoning
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [tiny-models, emergent-behavior, reasoning, scaling-laws]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Tiny Models — Emergence of Reasoning

## Overview
The claim that 2026 data quality + skill-isolated mixes + AMX roofline design make 2018-era "tiny LMs are toys" obsolete. Basic ICL, position awareness, and arithmetic show up by a few hundred million tokens even in 3M-parameter models.

## The Three Claims
1. One AMX core can train a ~3M-active-param model at 6,616 tok/s through 4.91B Nemotron tokens in a few days
2. In-context copying, positional analogies, and two-digit addition appear by ~250M tokens — far earlier than 2017–2020 small LM folklore assumed
3. Loss does not saturate through 4.91B tokens; foundation pretrain transfers into SFT

## Emergence Probes (MoE E=128, 259M tokens)
| Behavior | Score | Chance |
|---|---:|---:|
| In-context copying | 93% | 7% |
| Positional shift | 90% | — |
| Two-digit addition | 47% | 23% |

These behaviors "begin learning" at 259M tokens (~9 hours on one core).

## Why Earlier?
Old small-model papers did not have:
1. Synthetic skill slices in the data mix
2. LLM-curated corpora (distilled, rephrased by large models)

Diamos: "Curation is the main lever, now feasible with Claude."

## Working Hypothesis for Agents
At 3M active params, capability ≈ whether the behavior is dense in the mix, not whether the architecture "has enough capacity" in the 2020 sense. Isolate the skill in the data, measure emergence vs token budget, then mix.

## Companion: LittleLearner (Inverse Question)
[[littlelearner-project]] asks the inverse: if capability X is **excluded** from pretrain, can post-training create it? Answer: no. Scale/ICL/RL raise in-scope scores but cannot cross a validated knowledge boundary. Together: curation is both the lever and the ceiling.

## Comparison to Classic Small LM Literature
- Do not compare to GPT-2-small trained on WebText and call it a contradiction
- This is the LM-shaped version of Papailiopoulos-style "how many params to add n-digit numbers" question
- 47% two-digit add at 259M tokens separates "arithmetic is in the data + architecture" from "you need scale"

## Open Questions
- Does arithmetic "click" at trillion tokens or is there an architectural ceiling?
- Why does loss not saturate at this scale (intentionally overtrained: 1.5k tokens/param)
- Can foundation pretrain transfer to more capable reasoning without massive SFT?
- Same wall-clock comparison (dense vs MoE) not run — could reverse architecture conclusion
- Same recipe on plain pre-LLM web text (Somi's control) not run — curation vs capacity
- n=30 per task, one seed — generalization unresolved

## Author's Self-Critique
The author acknowledges several gaps:
- 6,616 tok/s is training throughput, not generation speed (not benchmarked)
- Equal-time dense comparison undone
- Advertised 3.32M active figure may not describe shipped inference path (static-code finding)
- Synthetic tasks failed to transfer to natural repetition (+1.236 nats vs unprimed +1.186)
- "10k tok/s on CPU" is a design target derived from roofline, not a benchmark result

## See Also
- [[outrageously-small-blog-post]] — blog post with failure diagnostics and limitations
- [[induction-heads]] — ICL circuits literature
- [[data-curation-as-distillation]] — why 2026 data differs from 2018
- [[amx-reasoning-v1-instruct]] — the model showing this emergence
- [[cpu-native-training]] — where these models are trained
- [[littlelearner-project]] — inverse experiment: exclusion from pretrain
