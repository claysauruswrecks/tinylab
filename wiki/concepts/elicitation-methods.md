---
---
title: Elicitation Methods
created: 2026-09-21
updated: 2026-09-21
type: concept
tags: [elicitation, rl, sft, reasoning, tiny-lm]
sources: [raw/articles/elicitation-playbook-star-tpt-quiet-star.md, raw/articles/klpo-littlecurriculum-6m-reasoning.md]
confidence: high
state: draft
---

# Elicitation Methods

Families of methods that elicit reasoning traces from answer-only data without external reasoning corpora.

## Four families (use in this order for tiny models)

### 1. STaR — Self-Taught Reasoner

**Paper:** Zelikman, Wu, Mu, Goodman. *STaR: Bootstrapping Reasoning With Reasoning*. 2022.  
https://arxiv.org/abs/2203.14465

**Loop:**

1. Prompt the current model to emit rationale + answer.
2. Keep traces whose extracted answer matches gold.
3. On failures, *rationalize*: show the gold answer and ask the model to invent a trace that reaches it.
4. SFT on the union of successful traces from the base checkpoint.
5. Repeat.

**For tiny models:** few-shot CoT may be too weak. Prefer fixed system prompt + special tokens. Rely more on the rationalization pass and sampling many traces per problem (n=8–32).

### 2. Think–Prune–Train (TPT)

**Paper:** Costello, Guo, Goldie, Mirhoseini. *Think, Prune, Train, Improve*. 2025.  
https://arxiv.org/abs/2504.18116

**Loop:**

1. **Think** — sample step-by-step solutions.
2. **Prune** — keep only traces whose final answer matches gold. No teacher model, no process reward model.
3. **Train** — SFT on the pruned set.
4. Repeat with the new model.

**Empirical claims:**
- Ground-truth pruning stops collapse.
- Works on small models (Gemma2-2B GSM8K 41.9% → 57.6%).
- No RL required.

**Default first experiment** for MathCAMPS + tiny LM.

### 3. Quiet-STaR

**Paper:** Zelikman, Harik, Shao, Jayasiri, Haber, Goodman. *Quiet-STaR: Language Models Can Teach Themselves to Think Before Speaking*. 2024.  
https://arxiv.org/abs/2403.09629

**Mechanism:**

- Learnable delimiters `<|startofthought|>` / `<|endofthought|>` (initialized from an em dash).
- At many token positions, sample a short rationale in parallel.
- REINFORCE upweights rationales that raise likelihood of upcoming tokens.
- Mixing head blends "with thought" and "without thought" predictions.

Closest published analogue to "the corpus has no traces, but we have reserved think tokens." Original runs were on Mistral-7B with C4; use the *idea* on a tiny model, not the full parallel algorithm.

### 4. Outcome-only RL (R1-Zero / GRPO)

- DeepSeek-R1: https://arxiv.org/abs/2501.12948
- GRPO originally in DeepSeekMath: https://arxiv.org/abs/2402.03300

Prompt the model to emit a think block followed by an answer, give binary reward only when the extracted answer matches the gold label. Policy-gradient methods (PPO, GRPO) reinforce whatever traces the model invents that happen to work.

**Strongest pure elicitation method** once the model can already produce a non-zero rate of correct answers. On a tiny LM it is unstable if you start from a policy that almost never gets K–8 items right. Warm-start with 1–3 TPT/STaR rounds first.

## Comparison with acquisition

| Mode | What the training text contains | What the model can learn |
|---|---|---|
| **Acquisition** | problem + human/teacher trace + answer | Imitate the protocol and the steps |
| **Elicitation** | problem + answer only | Invent a trace if (and only if) inventing one helps get the answer |

Post-training from answers alone is usually interpreted as *elicitation of latent behavior already present in the base model*, not as teaching a brand-new algorithm.

## References

- [[elicitation-vs-acquisition]]
- [[mathcamps]]
- [[think-prune-train]]
- [[quiet-star]]
- [[klpo]]
- [[littlelearner-project]]
