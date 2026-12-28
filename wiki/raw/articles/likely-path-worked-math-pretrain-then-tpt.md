---
source_url: https://perplexity.ai
ingested: 2026-09-22
sha256: da8e28b2edaf86ecd1b8c1e8ebc66bf92326c612f31a519e5df6377cb1e877a2
---
# Likely Path: Natural Worked Math Pretrain Then TPT

**Core argument:** Problem-statement English is not CoT. Training `statement → answer` on MathCAMPS alone teaches lookup, not procedure. To elicit reasoning from answer-only data, the model needs Phase A — natural worked math — before Phase B — self-bootstrap on answer-only items.

## Phase A — Soak in natural worked math (no extraction)

Continued pretrain / midtrain on a mixture that already contains solutions in the wild:

| Slice | Why | Where |
|---|---|---|
| High-edu web math with step-by-step solutions | Closest thing to free CoT | FineMath-4+, MegaMath-Web-Pro, Nemotron-CC-Math-4+ |
| Forums / worked Q&A | Explicit "here is how I solve it" | OpenWebMath (large forum fraction), StackExchange slices in MathPile |
| Actual textbooks / lecture notes | Pedagogical worked examples | MathPile textbooks (~0.19B tokens, including 38 K-12 books) |
| Math-related code | Surface logic like code; helps CoT more than raw arithmetic | AlgebraicStack, MegaMath-Code, or a code-pretrained init |

Public sources:
- OpenWebMath — https://arxiv.org/abs/2310.06786
- MathPile (textbooks + wiki + arXiv + SE) — https://arxiv.org/abs/2312.17120
- FineMath — https://huggingface.co/datasets/HuggingFaceTB/finemath
- MegaMath — https://arxiv.org/abs/2504.02807
- LLEMMA / Proof-Pile-2 recipe — https://arxiv.org/abs/2310.10631

Keep K-12 density high. FineMath-style classifiers upweight "explanation + steps" and downweight papers. If you only have compute for one corpus, **FineMath-4+ or MegaMath-Web-Pro** beats dumping raw MathCAMPS statements.

Optional: Quiet-STaR-lite *during* this phase. Documents already contain latent reasons; Quiet-STaR trains the model to insert a short thought that helps predict the next line of the textbook. Cleanest way to attach `<|think|>` without synthesizing a new corpus.

## Phase B — Self-bootstrap on answer-only K-12

Only after Phase A has moved pass@k off zero.

Same loop as before, now with a model that has seen worked solutions:

1. Sample traces on MathCAMPS / other answer-only K-12 banks under the think/final template.
2. Keep traces whose parsed answer matches gold.
3. SFT on those traces (Think-Prune-Train).
4. When yield is real, GRPO with answer + format reward.

Phase A is what makes Phase B not dead. STaR/TPT need a non-zero rate of correct *reasoned* samples. A tiny model that has only seen `statement → 4` will not invent those samples. A tiny model that has seen thousands of "Example. Compute... Solution. First... Therefore..." pages will.

## What not to count on

- **Problem-statement English is not the resource.** MathCAMPS syntax is question syntax, not solution syntax.
- **Textbooks alone will not emit `<|think|>`.** They teach unmarked solutions. You still need Quiet-STaR or harvested self-traces.
- **Math-only without code/English glue is weaker for word-problem CoT.** Include math code, do not replace English solutions with bare equations.
- **You still need an answer verifier for the bootstrap.** Textbooks give the prior; they do not label which of the model's *new* traces on held-out items are correct.

## Practical stack

```text
init: smallest checkpoint that already saw code, if you have one
phase A: FineMath-4+ + MathPile-textbooks + a math-code slice
         optional Quiet-STaR loss on that stream using your reserved tokens
phase B: MathCAMPS + any other answer-only K-12 bank
         TPT until format + pass@1 move
         then short GRPO
eval: CAMPS held-out + follow-ups, think vs empty-think
```

If compute allows only one experiment: **Phase A on FineMath-4+ (or MegaMath-Web-Pro), then TPT on MathCAMPS.** That is the highest-likelihood path that respects "we do not synthesize teacher CoT" and "we start from K-12 data that already contains reasoning in the wild."

## See Also

- [[architecture-search-methodology]]
- [[edu-datasets-comparison]]
- [[dataset-token-counts]]
