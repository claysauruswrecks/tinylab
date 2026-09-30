---
title: 6M KLPO LittleCurriculum Playbook
created: 2026-09-21
updated: 2026-09-30
type: query
tags: [ops, offline, tiny-lm, rl, klpo, littlecurriculum, k5, mathcamps]
sources:
  - raw/notes/message3.txt
  - raw/papers/littlelearner-2608.13545.md
  - raw/papers/klpo-2026-09.md
  - raw/papers/mathcamps-2407.00900.md
  - raw/papers/tinystories-2305.07759.md
confidence: medium
state: draft
---

# 6M KLPO LittleCurriculum Playbook

**Goal:** Elicit short K-5 reasoning in a ~6M decoder. Not a 0.6B finetune. Not Beyond-K-5 acquisition. See [[elicitation-vs-acquisition]].

---

## Architecture (v1)

Dense decoder, tied embeddings.

- `d_model=256`, `n_layer=8`, `n_head=8`, `d_ff=1024`, `ctx=512`, vocab=8k-16k BPE
- Trained on the pretrain slice only. Split digits. Chat markers.
- Target 5-8M params. Context 512, not 4096.

---

## Stage A — Pretrain from [[littlecurriculum]]

Stream, do not materialize 178 GB unless disk is free.

**Keep document if:**
- 80-800 tokens after the 6M tokenizer
- No leftover symbolic operators the official filter missed
- Prefer K-2 lexical simplicity for the first 50-70% of tokens

**Budget:** 50-200M unique tokens, 1-3B tokens seen.
Optional 10-20% [[tinystories]] if grammar is unstable.

---

## Stage B — SFT from [[littlecurriculum-chat]] + [[mathcamps]]

Keep Chat `math` + `factual_qa`/`explanation`/`definition`.
Drop comprehension items that need missing seed text.

**Force schema:**
```
User: {problem}
Assistant: Let's think step by step.
{2-6 short sentences}
Final answer: {canonical}
```

Max new tokens 128-192. 2-5 epochs.

---

## Stage C — KLPO Pool

Only items with a deterministic checker.

1. MathCAMPS standards K-3, then 4-5
2. GSM8K after `filter_k5.py`
3. Tiny generated add/count items so R is not 95% zero

Re-band every 150-300 steps to items the policy solves 1-8 / 16 (LittleLearner used 1-15 / 16 at much larger scale).

**Terminal reward:** `R = 1[answer match] + 0.2[format] - 0.1[too long]`
Number normalize. Ban learned RMs.

---

## KLPO Loop (no Molt required)

1. One completion from sampler q (start q=p)
2. Score R
3. At each prefix draw M in {8,16} tokens from q
4. `klpo_token_loss(logps, sampler_logps, rewards, mask, mc_log_probs=..., behavior_mc_log_probs=..., beta=0.1)`
5. Snapshot q <- p every 50-200 steps
6. Do not length-normalize the token sum (KLPO default)

Validate the loss on CPU first:
```bash
cd KLPO && python examples/train_toy.py --route token --kl-estimator mc --mc-samples 8
```

---

## Eval

**In-scope:** MathCAMPS K-5 pass@1/@8 by standard, Chat-math EM, format rate.
**Out-of-scope probe:** MathCAMPS 6-8, raw GSM8K. Expect floor.
**Report:** elicitation = KLPO - SFT on K-5, leakage = KLPO - SFT on 6-8.

**Baselines on the same 6M body:** SFT only, batch-mean REINFORCE, KLPO.
GRPO G=4 only if decode budget is leftover.

---

## Stop Conditions

- K-5 pass@1 flat 2k steps and mean R ~0 → pool too hard, add K-2
- Mean R ~1 → pool too easy, re-band
- Loss NaN → refresh MC records, raise beta to 0.2, clip grads
- Model dumps last number in the prompt → tighten answer parser

---

## Week Plan

- **W0:** Verifier + tokenizer + 6M train step
- **W1:** Pretrain short slice
- **W2:** SFT
- **W3:** KLPO K-2
- **W4:** Add 3-5, ablate M in {1,8,32}

---

## What Not to Do

- Finetune `littlelearner-0.6b-base` and call it 6M
- RL on raw LittleCurriculum documents
- Mix unfiltered web math "to help reasoning"
- Start with Molt 8-GPU R1 launchers
- Expect Grade 8 algebra

---

## See Also

- [[klpo]] — KLPO: critic-free RL with KL penalties for stable training
- [[littlecurriculum]] — K-5 filtered pretraining corpus (~88B tokens)
- [[mathcamps]] — Synthetic word problems tied to 44 Common Core standards
- [[gsm8k]] — Grade school math dataset (use filtered K-5 subset only)
- [[tinystories]] — Prior that sub-10M decoders can produce fluent English
- [[critic-free-single-rollout-rl]] — Critic-free RL methods for tiny models
- [[elicitation-vs-acquisition]] — Can a model learn reasoning from answers alone?
- [[mc-kl]] — Monte Carlo KL estimate for KLPO
