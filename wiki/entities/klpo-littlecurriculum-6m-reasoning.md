---
title: KLPO on LittleCurriculum for 6M reasoning
created: 2026-09-21
updated: 2026-12-27
type: entity
tags: [klpo, critic-free-rl, littlecurriculum, littlelearner, mathcamps, tiny-lm, k5-boundary, elicitation-not-acquisition]
sources: [raw/articles/klpo-littlecurriculum-6m-reasoning.md]
confidence: medium
state: draft
---

# KLPO on LittleCurriculum for 6M reasoning

**Status:** implementable recipe, not a paper result

## Core claim

KLPO can *elicit* short, checkable K–5 reasoning in a ~6M model if pretraining, SFT traces, and terminal rewards stay inside the same pedagogical boundary. It will not teach Grade-6+ skills the corpus never contained.

## 6M architecture

- vocab: 8k–16k BPE (trained on the 6M pretrain slice)
- *d_model* = 256, *n_layer* = 8, *n_head* = 8, FFN = 1024, context 512
- param budget: embeddings + 8 blocks ~ 5–8M

## Data plan

1. **Pretrain** on short K–2-heavy LittleCurriculum slice (0.5–2B tokens seen)
2. **SFT** on LittleCurriculum-Chat math + MathCAMPS-K traces
3. **KLPO** on verifiable K–2 pool, *M*=8, *\beta*=0.1
4. Add Grade 3–5; ablate *M* in {1,8,32}

## Reward

*R = 1[answer match] + 0.2 · 1[format ok] - 0.1 · 1[too long]*

## See Also

- [[klpo]] — the method
- littlecurriculum — the pretrain corpus
- mathcamps — the eval/reward dataset
- [[think-prune-train]] — the stage before RL
- [[critic-free-single-rollout-rl]] — why KLPO fits 6M

<!-- merged from concepts/klpo-littlecurriculum-6m-reasoning.md (archived 2026-12-27) -->

## Why KLPO for 6M

| Constraint at 6M | GRPO pain | KLPO fit |
|---|---|---|
| Inference is the budget | 8–16 siblings per prompt | 1 rollout + cheap token samples |
| No spare params for a critic | Value net is noisy and expensive | No critic |
| Short traces, terminal answers | Group std is high on sparse 0/1 rewards | Terminal R + score centering |
| Off-policy reuse of old traces | Groups must be co-sampled | Historical sampler q is first-class |

## Architecture (Suggested)

- **Vocab:** 8k–16k BPE (trained only on the 6M pretrain slice)
- **Model:** d_model=256, n_layer=8, n_head=8, FFN=1024, context 512
- **Param budget:** embeddings + 8 blocks ~ 5–8M depending on vocab
- **Per-digit number split** (LittleLearner 2B ablation: digit tokenization helps arithmetic)
- **ChatML** or simple `User:` / `Assistant:` tokens

## Data Plan (3 Stages)

### Stage A — Pretrain
Filter LittleCurriculum to 80–800 tokens, K–2-heavy (50–70%), drop residual symbolic math, dedup, cap at 0.5–2B tokens seen. Optional: 10–20% TinyStories for syntax glue.

### Stage B — SFT Traces
Sources: LittleCurriculum-Chat `math` (79,543 rows), `general_knowledge` (484,787 rows), MathCAMPS K–5 standards (~4,900+), filtered GSM8K. Format: forced CoT with `Final answer:` line, capped at 128–192 tokens.

### Stage C — KLPO Prompt Pool
MathCAMPS standards K–3 first, filtered GSM8K items the SFT policy already solves, synthetic count/add from a grammar. Hold out 10% for eval.

## Reward Function

```
R = 1[answer match] + 0.2 * 1[format ok] - 0.1 * 1[too long]
```

- Answer match: exact string after `Final answer:`, number normalized
- Format ok: contains CoT header and a final line
- Length penalty: completions > max_new_tokens * 0.9

## Training Recipe

1. **Pretrain:** AdamW, context 512, batch ~65k tokens, cosine decay, 1–3B tokens seen
2. **SFT:** 2–5 epochs, LR 3e-5–1e-4, dropout 0.1
3. **KLPO:** 1 completion per prompt, M=8–16 token draws at 6M, β in {0.05, 0.1, 0.2}, refresh q every 50–200 steps

## Evaluation

- **In-scope:** MathCAMPS K–5 pass@1/pass@8 by CCSS standard, LittleCurriculum-Chat math exact match, format rate, mean tokens, KL to SFT snapshot
- **Out-of-scope (expect floor):** MathCAMPS Grade 6–8, unfiltered GSM8K
- **Report:** elicitation gain = KLPO − SFT on K–5, leakage = KLPO − SFT on Beyond-K–5

## Failure Modes

1. Corpus too wide, model too small — subsample hard
2. SFT traces too long — truncate to 4 steps max
3. Reward hacking — canonicalize, use unseen numbers in eval
4. MC-KL with tiny M and stale q — refresh q more often or raise β
5. Teaching beyond K–5 by accident — do not mix unfiltered web math
6. Reading-comprehension items without seed text — label noise for 6M

## 4-Week Plan

- **Week 0:** Tokenizer + 6M train loop + verifier unit tests
- **Week 1:** Pretrain on 100–200M token K–2-heavy slice
- **Week 2:** SFT on Chat-math + 20k clean GK + MathCAMPS-K solutions
- **Week 3:** KLPO on K–2 verifiable pool, M=8, β=0.1
- **Week 4:** Add Grade 3–5; ablate M in {1,8,32}; freeze eval suite

## Resources

- KLPO paper: https://yifanzhang-pro.github.io/KLPO/
- KLPO code: https://github.com/yifanzhang-pro/KLPO
- LittleCurriculum: https://huggingface.co/datasets/littlelearner/LittleCurriculum
- MathCAMPS: https://arxiv.org/abs/2407.00900
- GSM8K: https://huggingface.co/datasets/openai/gsm8k
- TinyStories: https://arxiv.org/abs/2305.07759
- Source: [klpo-littlecurriculum-6m-reasoning.md](../raw/articles/klpo-littlecurriculum-6m-reasoning.md)

## Related Concepts

- [LittleCurriculum](littlecurriculum.md) — the pretraining corpus
- [Critic-Free Single-Rollout RL](critic-free-single-rollout-rl.md) — KLPO, FlashREINFORCE
- [K5 Knowledge Boundary](k5-knowledge-boundary.md) — the pedagogical ceiling
- [MC-KL](mc-kl.md) — the KL divergence estimator used in KLPO
