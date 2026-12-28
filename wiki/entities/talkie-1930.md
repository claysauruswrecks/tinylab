---
title: Talkie-1930
created: 2026-09-07
updated: 2026-12-27
type: entity
tags: [model, cpu-native, tiny-models, data, dataset]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md]
confidence: high
state: draft
---

# Talkie-1930

## Overview
A 13B LM trained on 260B tokens of pre-1931 English (books, newspapers, journals, patents, case law; cutoff 31 Dec 1930 for U.S. public domain). By Levine / Duvenaud / Radford line at Talkie.

## Key Facts
- **No** digital computers, Python, or post-1930 events in pretrain — contamination-free vs modern benchmarks
- With Python **in-context**, vintage models get non-zero HumanEval pass@100, rate rises with scale
- [`ricdomolm/talkie-1930-coder`](https://huggingface.co/ricdomolm/talkie-1930-coder): SFT on SWE-smith trajectories → SWE-bench-Verified-Working-Harbor pass@1 ~4.5%

## Contrast with LittleLearner
Talkie can be "RL'd into coding" while LittleLearner cannot be "RL'd into grade 8." This is the open scientific question.

## Leading Hypotheses
1. **Primitive richness.** 1930 scientific prose + patents + case law contain variables, cases, algorithms, formal definitions, multi-step arguments. K-5 FineWeb-Edu may be *procedure and narrative* with thin algorithmic depth.
2. **Surface vs algorithm.** Python is a *new notation for old algorithms* (conditionals, loops, state). Grade-8 CCSS items may be *new algorithms*, not new spellings.
3. **Teacher leakage.** Talkie-coder is SFT on modern agent traces. LittleLearner GRPO on OOS math still needs the base to sample a correct trace.
4. **Scale and tokens.** Talkie 13B / 260B vs LittleLearner 5B / 88B. Not matched.
5. **Filter harshness.** LittleCurriculum throws away 65% of true K-5. A "high-recall elementary + 1930-science" mix might look more like Talkie.

## See Also
- [[bounded-pretraining]] — LittleLearner's temporal/pedagogical bound analog
- [[elicitation-vs-acquisition]] — the contrast illuminates this concept
- [[littlelearner-project]] — the controlled comparison
- [[nanoswe-speedrun-swebench]] — $1000 SWE-bench speedrun; its "vintage model" comparison includes pre-1931 text; talkie-1930-coder's 4.5% pass@1 is the same SFT-on-SWE-smith-trajectories pattern

<!-- merged from concepts/talkie-1930.md (archived 2026-12-27) -->

## Key Details

- **Content scope:** Pre-1930 knowledge, events, and concepts
- **Exclusions:** No digital computers, no Python, no post-1930 events
- **Purpose:** Contamination-free evaluation — tests whether models genuinely understand historical knowledge vs. memorizing from modern training corpora
- **Relation to project:** Referenced in the [outrageously-small AMX LM wiki brief](../raw/articles/outrageously-small-amx-lm-wiki-brief.md) as a contamination control benchmark

## Why Contamination Control Matters

As models are trained on increasingly large web-scale corpora, contamination (training data overlapping with evaluation data) becomes a significant concern. Talkie-1930 provides a clean evaluation surface by restricting content to a period before the internet and digital computing existed, making contamination from modern training corpora essentially impossible.

## Resources

- Source: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)
