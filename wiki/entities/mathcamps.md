---
title: MathCAMPS
created: 2026-09-21
updated: 2026-12-27
type: entity
tags: [dataset, eval, reward, k5, k8]
sources:
  - raw/notes/message3.txt
  - raw/papers/mathcamps-2407.00900.md
state: draft
---

# MathCAMPS

**Summary:** Synthetic word problems tied to 44 Common Core standards, grades K-8. ~4900 initial + ~4707 follow-ups. Formal grammar ensures exact solvers exist. Semantic equivalence for answers (equivalent fractions count as equal).

**Use for 6M:** K-3 first, then 4-5. Use `filter_k5.py` to exclude Beyond-K-5 items. The deterministic checker makes it ideal for KLPO terminal rewards.

**Refs:**
- Paper: https://arxiv.org/abs/2407.00900
- HTML: https://arxiv.org/html/2407.00900v1
- Code + problems: https://github.com/gpoesia/mathcamps
- HF dataset: https://huggingface.co/datasets/mathcamps/mathcamps
- Project page: https://mathcamps.cc
- OpenReview: https://openreview.net/forum?id=ICYF91UPjE

---

## See Also

- littlecurriculum — K-5 filtered pretraining corpus
- 6m-klpo-littlecurriculum-playbook — 6M KLPO LittleCurriculum playbook
- [[gsm8k]] — Grade school math dataset (use filtered K-5 subset only)

<!-- merged from concepts/mathcamps.md (archived 2026-12-27) -->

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

See elicitation-playbook for the full protocol.

## Usage
- Pass@k matters: curves flatten before 1024, so the Grade-8 miss is a **support problem**, not a decoding-budget problem
- RL cannot reinforce a trajectory the base never samples
- Non-monotonic internals: better at some 2-digit division than 1-digit; framing effects
- Human grade labels ≠ model learning order

## Limitation
Coverage is only ~19% of K-8 CC standards — another limitation to remember.
