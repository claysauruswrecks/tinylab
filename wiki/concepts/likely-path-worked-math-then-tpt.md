---
---
title: Likely Path — Natural Worked Math Then TPT
created: 2026-09-22
updated: 2026-09-22
type: concept
tags: [elicitation, reasoning, tiny-lm, data-curation, k5]
sources: [raw/articles/likely-path-worked-math-pretrain-then-tpt.md]
confidence: high
state: draft
---

# Likely Path — Natural Worked Math Then TPT

Two-phase pipeline for eliciting reasoning in tiny models from answer-only K-12 data.

## Phase A — Soak in natural worked math (no extraction)

Continued pretrain on a mixture that already contains solutions in the wild:

- **FineMath-4+ / MegaMath-Web-Pro** — high-edu web math with step-by-step solutions
- **OpenWebMath / MathPile** — forums and worked Q&A
- **MathPile textbooks** — pedagogical worked examples (~0.19B tokens)
- **AlgebraicStack / MegaMath-Code** — math code; helps CoT more than raw arithmetic

Optional: Quiet-STaR-lite during Phase A. Documents already contain latent reasons; Quiet-STaR trains the model to insert a short thought that helps predict the next line.

## Phase B — Self-bootstrap on answer-only K-12

Only after Phase A moves pass@k off zero:

1. Sample traces on MathCAMPS under the think/final template
2. Keep traces whose parsed answer matches gold
3. SFT on traces (TPT)
4. GRPO with answer + format reward when yield is real

## Why Phase A first

STaR/TPT need a non-zero rate of correct *reasoned* samples. A tiny model that has only seen `statement → 4` will not invent traces. A tiny model that has seen thousands of "Example. Compute... Solution. First... Therefore..." pages will.

## Practical stack

```text
init: smallest checkpoint that already saw code, if you have one
phase A: FineMath-4+ + MathPile-textbooks + a math-code slice
phase B: MathCAMPS + any other answer-only K-12 bank → TPT → GRPO
eval: CAMPS held-out + follow-ups, think vs empty-think
```

If compute allows only one experiment: **Phase A on FineMath-4+, then TPT on MathCAMPS.**

## Related

- [[think-prune-train]]
- [[quiet-star]]
- [[mathcamps]]
- [[elicitation-playbook]]
- [[data-curation-as-distillation]]
