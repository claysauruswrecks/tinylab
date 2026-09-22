---
title: MathCAMPS Eval Suite
created: 2026-09-07
updated: 2026-09-21
type: concept
tags: [benchmark, cpu-native, tiny-models, elicitation, reasoning, k5]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md, raw/articles/elicitation-playbook-star-tpt-quiet-star.md]
confidence: high
---

# MathCAMPS Eval Suite

## Overview
Synthetic word problems from 44 Common Core standards, grades K-8. Created by Poesia et al. This is why the [[littlelearner-project]] paper can say "grade 8" instead of "hard math" — coverage is grade-stratified by Common Core standards.

## Elicitation dataset
MathCAMPS is also a strong candidate for **elicitation** methods (generating reasoning traces from answer-only data):

- Gold answers exist and are short (`4`, `15/14`, `<`, …).
- Semantic equivalence is defined in the official eval (equivalent fractions count as equal).
- Problems are stratified by Common Core standard and grade, enabling curriculum by grade band.
- Follow-up items (`followup_to`) give a second check that invented traces were not lucky guesses.
- A grammar-based generator can produce additional unique items per round.

For a tiny model with reserved special tokens, the staged pipeline is:
1. Measure raw elicitability (pass@1, pass@16)
2. Think–Prune–Train on grade K–2 first
3. Light outcome RL (GRPO or REINFORCE) when yield is decent
4. Optional Quiet-STaR-lite if tokens stay unused

See [[elicitation-playbook]] for the full protocol.

## Usage
- Pass@k matters: curves flatten before 1024, so the Grade-8 miss is a **support problem**, not a decoding-budget problem
- RL cannot reinforce a trajectory the base never samples
- Non-monotonic internals: better at some 2-digit division than 1-digit; framing effects
- Human grade labels ≠ model learning order

## Limitation
Coverage is only ~19% of K-8 CC standards — another limitation to remember.

## See Also
- [[littlelearner-project]] — where this is the primary eval
- [[bounded-pretraining]] — why grade-stratified eval matters
- [[grpo-training]] — where Pass@k is the RL admission test
- [[elicitation-playbook]] — elicitation pipeline for answer-only MathCAMPS
- [[think-prune-train]] — TPT method for MathCAMPS
- [[elicitation-methods]] — STaR, TPT, Quiet-STaR, outcome-RL families
