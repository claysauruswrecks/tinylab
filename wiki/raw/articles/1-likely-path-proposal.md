---
source_url: local ingest (no URL recorded)
ingested: 2026-09-22
sha256: e73de707629299fdd177640501789176c850b001a6f49ab63d3f2d947ccb2bb6
---
The textbook-vs-word-problem distinction matters a lot here. I’ll check what actually sits in common K–12 / math-web corpora and which training routes have produced reasoning without synthesized CoT.Yes on textbooks. No on word-problem *statements*. Those two look similar and they are not.

The English in a MathCAMPS prompt (“Calculate… First find… then…”) is task language. It tells the student what to do. It is not a worked solution. Training `statement → answer` on that text still teaches a lookup, not a procedure. You already measured that: no newlines in answers, no solution field, CoT-ish words live only in the prompt.

Textbook *literature* is different. A K–12 book, a worked example, a StackExchange answer, a ProofWiki page is already:

```
problem
step
step
boxed answer
```

That *is* CoT, just not wrapped in `<|think|>`. Next-token prediction on that text is ordinary acquisition of the protocol. You do not have to extract or synthesize traces for that phase. The model can learn “math English is a shallow formal language” the same way it learns that code is.

That theory is directionally right, and it is why LLEMMA started from Code Llama and continued on Proof-Pile-2 (arXiv + OpenWebMath + math code), why Quiet-STaR was run on OpenWebMath, and why FineMath was explicitly filtered for “clear explanations and step-by-step problem solving,” not for arXiv papers.

It is not sufficient by itself if the goal is a *controllable* think-trace at eval on answer-only K–12 items. Natural textbooks teach the *style*. They do not bind that style to your unused special tokens, and they do not force the model to emit a trace when the fine-tune target is only `4`.

## Most likely successful route

Two phases. Do not start self-bootstrapping on answer-only problems from a cold tiny model.

### Phase A — soak in natural worked math (no extraction)

Continued pretrain / midtrain on a mixture that already contains solutions in the wild:

| Slice | Why | Where |
|---|---|---|
| High-edu web math with step-by-step solutions | Closest thing to free CoT | FineMath-4+ (and 3+), MegaMath-Web-Pro, Nemotron-CC-Math-4+ |
| Forums / worked Q&A | Explicit “here is how I solve it” | OpenWebMath (large forum fraction), StackExchange slices in MathPile |
| Actual textbooks / lecture notes | Pedagogical worked examples | MathPile textbooks (~0.19B tokens, including 38 K–12 books) |
| Math-related code | Surface logic like you want; helps CoT more than raw arithmetic does | AlgebraicStack / MegaMath-Code / a code-pretrained init |

Public sources:

- OpenWebMath — https://arxiv.org/abs/2310.06786 — https://huggingface.co/datasets/open-web-math/open-web-math
- MathPile (textbooks + wiki + arXiv + SE) — https://arxiv.org/abs/2312.17120 — https://huggingface.co/datasets/GAIR/MathPile
- FineMath (filtered for educational step-by-step) — https://huggingface.co/datasets/HuggingFaceTB/finemath
- MegaMath — https://arxiv.org/abs/2504.02807 — https://huggingface.co/datasets/LLM360/MegaMath
- LLEMMA / Proof-Pile-2 recipe — https://arxiv.org/abs/2310.10631
- Quiet-STaR on OpenWebMath — https://arxiv.org/abs/2403.09629

Keep K–12 density high. FineMath-style classifiers exist specifically to upweight “explanation + steps” and downweight papers. If you only have compute for one corpus, FineMath-4+ or MegaMath-Web-Pro beats dumping raw MathCAMPS statements.

Optional and high-leverage if you already have think tokens: Quiet-STaR-lite *during* this phase. The documents already contain latent reasons; the method trains the model to insert a short thought that helps predict the next line of the textbook. That is the cleanest way to attach `<|think|>` without synthesizing a new corpus.

### Phase B — self-bootstrap on answer-only K–12

Only after Phase A has moved pass@k off zero.

Same loop as before, now with a model that has already seen worked solutions:

1. Sample traces on MathCAMPS / other answer-only K–12 banks under the think/final template.
2. Keep traces whose parsed answer matches gold.
3. SFT on those traces (Think–Prune–Train).
4. When yield is real, GRPO with answer + format reward.

Phase A is what makes Phase B not dead. STaR/TPT need a non-zero rate of correct *reasoned* samples. A tiny model that has only seen `statement → 4` will not invent those samples. A tiny model that has seen thousands of “Example. Compute… Solution. First… Therefore…” pages will.

## What not to count on

**Problem-statement English is not the resource.** “Calculate the product, then subtract” is syntax of the question. It does not show intermediate state. Treating MathCAMPS-alone as the bootstrap corpus is the low-probability path.

**Textbooks alone will not emit `<|think|>`.** They teach unmarked solutions. If you need the special-token protocol, you still have to either (a) run Quiet-STaR-style thought tokens on the textbook stream, or (b) harvest self-traces in Phase B and SFT the wrapper.

**Math-only without code/English glue is weaker for word-problem CoT.** Ablations that train on math-only vs code find arithmetic goes up on math data while CoT-style word problems need the connective language (and code helps that more than isolated equations). Your “logic closer to the surface, like code” intuition is the right one — so *include math code*, do not replace English solutions with bare equations.

**You still need an answer verifier for the bootstrap.** Textbooks give the prior. They do not label which of the model’s *new* traces on held-out CAMPS items are correct. That filter is the whole point of TPT/STaR.

## Practical stack for this project

```text
init: smallest checkpoint that already saw code, if you have one
phase A: FineMath-4+ ∪ MathPile-textbooks ∪ a math-code slice
         optional Quiet-STaR loss on that stream using your reserved tokens
phase B: MathCAMPS + any other answer-only K-12 bank
         TPT until format + pass@1 move
         then short GRPO
eval: CAMPS held-out + follow-ups, think vs empty-think
```

If compute allows only one experiment: **Phase A on FineMath-4+ (or MegaMath-Web-Pro), then TPT on MathCAMPS.** That is the highest-likelihood path that still respects “we do not synthesize teacher CoT” and “we start from K–12 data that already contains reasoning in the wild.”

## See Also

- [[architecture-search-methodology]]
- [[edu-datasets-comparison]]
- [[dataset-token-counts]]
