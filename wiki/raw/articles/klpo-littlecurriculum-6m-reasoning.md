---
source_url: https://perplexity.ai
ingested: 2026-09-21
sha256: 45d83426556b0c928b59103a9d9238718e9a01dd97482e1fed42acfd7899e22b
---
# Applying KLPO to Elicit Reasoning in a 6M Model on LittleCurriculum

**Wiki slug:** `klpo-littlecurriculum-6m-reasoning`  
**Audience:** Hermes agent / llm-wiki ingestion  
**Status:** implementable recipe, not a paper result  
**Core claim:** KLPO can *elicit* short, checkable K–5 reasoning in a ~6M model if pretraining, SFT traces, and terminal rewards stay inside the same pedagogical boundary. It will not teach Grade-6+ skills the corpus never contained.

## 1. What the pieces actually are

### 1.1 LittleCurriculum is pretraining text, not a reasoning RL set

[LitterCurriculum](https://huggingface.co/datasets/littlelearner/LittleCurriculum) is an ~88B-token English corpus (~244M documents, 178 GB) filtered from FineWeb-Edu to U.S. Common Core **K–5**. Filters remove later-grade concepts, advanced math notation, and beyond-K–5 vocabulary. Schema is `{id, text}`. License: ODC-By 1.0. Paper: [arXiv:2608.13545](https://arxiv.org/abs/2608.13545). Project: [littlelearner-ll.github.io](https://littlelearner-ll.github.io/). Filter code: [littlecurriculum-filter](https://github.com/littlelearner-ll/littlecurriculum-filter).

Official LittleLearner models are **0.6B / 1.3B / 5B**, Qwen3-dense, custom 64k tokenizer, 4096 context. There is **no released 6M checkpoint**. A 6M run is a *new* model in the same sandbox, not a fine-tune of `littlelearner-0.6b-base`.

### 1.2 The paper already tried RL. Result: elicitation, not acquisition

LittleLearner post-trained with **SFT then GRPO** on grade-stratified [MathCAMPS](https://huggingface.co/datasets/mathcamps/mathcamps) plus K–5-filtered GSM8K. Scaling and GRPO **raise K–5 accuracy** and do **not** lift Beyond-K–5 (Grade 8 stays near floor). ICL does the same. Treat that as a hard prior for 6M.

### 1.3 KLPO is the critic-free single-rollout replacement for that GRPO stage

[KLPO](https://yifanzhang-pro.github.io/KLPO/) (Zhang et al., 18 Sep 2026, rev. 20 Sep 2026) is critic-free, single-rollout, off-policy KL-regularized policy optimization. Default: **token regression + Monte Carlo KL (MC-KL)**. One complete response per prompt. Terminal reward *R*. Auxiliary *token* draws at visited prefixes estimate the sampler-conditioned score mean. No value net, no same-prompt group, no importance-weight multiplier. Code: [github.com/yifanzhang-pro/KLPO](https://github.com/yifanzhang-pro/KLPO). PDF: [KLPO.pdf](https://yifanzhang-pro.github.io/KLPO/KLPO.pdf).

Default token-regression coefficient and MC-centered gradient:

*h_u = R - \beta \ell_u, \qquad \ell_u = \log p(a_u)-\log q(a_u)*

*- \sum_u h_u [\nabla\log p(a_u)-\frac{1}{M}\sum_{j=1}^{M}\nabla\log p(v_{u,j})]*

*M* counts **token** draws per prefix, not extra full rollouts. Token MC-KL allows *M*=1; launchers default *M*=128. Sequence regression needs *M* >= 2. Start *\beta*=0.1 as in the Molt recipes.

Why this fits 6M better than GRPO:

| Constraint at 6M | GRPO pain | KLPO fit |
|---|---|---|
| Inference is the budget | 8–16 siblings per prompt | 1 rollout + cheap token samples |
| No spare params for a critic | Value net is noisy and expensive | No critic |
| Short traces, terminal answers | Group std is high on sparse 0/1 rewards | Terminal *R* + score centering |
| Off-policy reuse of old traces | Groups must be co-sampled | Historical sampler *q* is first-class |

Related single-rollout line: [FlashREINFORCE](https://yifanzhang-pro.github.io/FlashREINFORCE). Do not mix objectives in v1.

## 2. Design rule for 6M

**Do not dump 88B tokens into 6M parameters.** TinyStories showed fluent English and *some* reasoning below 10M when the distribution is child-level and short. LittleCurriculum is pedagogically similar in *content ceiling*, but documents run to 115k characters. A 6M model needs a **short, graded, answerable** slice, then SFT traces, then KLPO on verifiers.

Target behavior (realistic):

- Count, add/subtract, compare, simple word problems (CCSS K–3 first).
- 2–8 sentence chain-of-thought ending in a boxed or last-line answer.
- Refusal / "I don't know" on Beyond-K–5 rather than confabulation.

Non-goals:

- Grade 6–8 algebra, fractions-as-ratios at depth, multi-hop science.
- Tool use / long agent loops until the base policy can finish a 64–128 token solution.

## 3. Recommended 6M architecture

Start from TinyStories / nanoGPT scale, not Qwen3-0.6B shrunk blindly.

Suggested dense decoder (weight-tied embeddings):

- vocab: **8k–16k** BPE trained only on the 6M pretrain slice (LittleLearner used 64k to block leakage; at 6M a large vocab wastes params)
- *d_model*=256, *n_layer*=8, *n_head*=8, FFN *=*1024, context **512**
- per-digit number split (LittleLearner 2B ablation: digit tokenization helps arithmetic a little; the qualitative K–5 boundary remains)
- ChatML or simple `User:` / `Assistant:` tokens
- param budget: embeddings + 8 blocks ~ 5–8M depending on vocab

## 4. Data plan (exhaustive, staged)

### Stage A — Pretrain corpus (from LittleCurriculum)

Do **not** stream all 244M rows.

Filter locally:

1. Length: 80–800 tokens after your tokenizer.
2. Grade proxy: keep K–2 first (50–70% of tokens), then Grade 3–5.
3. Drop residual symbolic math that the official filter missed (long LaTeX, `x` chains, variables).
4. Dedup near-duplicates; cap tokens at **0.5–2B seen** (many epochs on a clean 50–200M-token subset beat one pass on 88B).
5. Optional mix: 10–20% [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories) for syntax glue if early loss is unstable.

### Stage B — SFT traces (must exist before KLPO)

KLPO needs a policy that can emit *complete* answers.

| Source | Rows | Role |
|---|---|---|
| LittleCurriculum-Chat `math` | 79,543 | worked K–5 word problems |
| LittleCurriculum-Chat `general_knowledge` | 484,787 | short QA / explain / define |
| MathCAMPS K–5 standards only | ~4,900+ train split | verifiable CoT + gold |
| GSM8K **after** `filter_k5.py` | subset | extra numeric word problems |

Chat schema: `{seed_id, pair_idx, instruction, response, task_type, messages}`. Join `seed_id` back to LittleCurriculum if you need the article for reading-comprehension items. Many GK questions assume missing context — **drop those** for 6M. Keep `task_type in {factual_qa, explanation, definition}` plus all `math`.

SFT format (force the RL contract early):

```
User: {problem}
Assistant: Let's think step by step.
{2-6 short sentences}
Final answer: {canonical}
```

Cap completion length at 128–192 tokens.

### Stage C — KLPO prompt pool (verifiable only)

1. MathCAMPS standards **K, 1, 2, 3** first; add 4–5 after pass@8 rises.
2. Filtered GSM8K items the SFT policy already solves 1–8 / 16 times.
3. Synthetic count/add from a grammar (MathCAMPS-style) so you never starve the 6M model of easy wins.
4. Hold out 10% of standards for eval; regenerate train problems so you do not train on the public 4,900 eval items.

Do **not** put raw LittleCurriculum documents in the KLPO loop. No terminal reward.

## 5. Reward for KLPO

Keep *R* scalar and cheap. 6M cannot use a learned RM.

Recommended composite (still one terminal scalar):

*R = 1[answer match] + 0.2 * 1[format ok] - 0.1 * 1[too long]*

- **Answer match:** exact string after `Final answer:`, with number normalize.
- **Format ok:** contains the CoT header and a final line.
- **Length penalty:** completions > max_new_tokens * 0.9.

## 6. Training recipe

### 6.1 Pretrain

- AdamW or Muon; AdamW is enough at 6M.
- Context 512, batch ~65k tokens, cosine decay, 1–3B tokens seen.
- Eval: bits-per-byte on held-out LittleCurriculum shorts + TinyStories val.

### 6.2 SFT

- 2–5 epochs on Stage B, pack short chats.
- LR ~3e-5–1e-4, dropout 0.1.
- Stop when format adherence >90% and MathCAMPS-K pass@1 is above random.

### 6.3 KLPO (replace their GRPO)

Minimal loop if you do **not** want Molt yet:

1. Sample 1 completion per prompt from sampler *q* (start *q=p*).
2. Score *R* with the verifier.
3. For each prefix *u* in the completion, draw *M* tokens from *q(.|prefix_u)*. At 6M start **M=8 or 16**, not 128.
4. Recompute trainer logprobs *p* on the real action and the *M* auxiliaries.
5. Apply token-regression + MC-KL; *\beta* in {0.05, 0.1, 0.2}.
6. Update *p*. Periodically snapshot *q <\- p* (every 50–200 steps) so off-policyness stays small.

### 6.4 Why not copy LittleLearner GRPO hyperparameters

They used 16 samples/prompt and re-banded the pool every 150–300 steps. At 6M that 16x decode cost buys a noisy group baseline. KLPO spends the same FLOPs on **more distinct prompts**, which is what a weak policy needs.

## 7. Evaluation (keep the sandbox honest)

In-scope:

- MathCAMPS **K–5** pass@1 / pass@8, by CCSS standard.
- LittleCurriculum-Chat math held-out exact match.
- Format rate, mean tokens, KL to SFT snapshot.

Out-of-scope (expect floor; that is a *successful* boundary check):

- MathCAMPS Grade 6–8.
- Unfiltered GSM8K.

Report **elicitation gain** = KLPO − SFT on K–5, and **leakage** = KLPO − SFT on Beyond-K–5. The paper's finding to beat or confirm: leakage ~ 0.

Baselines on the *same* 6M body:

1. SFT only
2. REINFORCE + batch-mean baseline (FlashREINFORCE-style)
3. GRPO *G*=4 if decode budget allows
4. KLPO token + MC-KL

## 8. Failure modes specific to this stack

1. **Corpus too wide, model too small.** Long FineWeb-Edu pages will wash out arithmetic. Subsample hard.
2. **SFT traces too long.** Gemini-written solutions in LittleCurriculum-Chat can exceed what 6M can imitate. Truncate to 4 steps max.
3. **Reward hacking.** Model emits `Final answer: 0` or copies the last number in the prompt. Canonicalize and use unseen numbers in eval.
4. **MC-KL with tiny *M* and stale *q*.** If loss explodes, refresh *q* more often or raise *\beta*.
5. **Teaching beyond K–5 by accident.** Do not mix unfiltered web math "to help reasoning." LittleLearner already showed that does not open the boundary.
6. **Reading-comprehension items without seed text.** Those are label noise for a 6M policy.

## 9. Concrete 4-week plan

**Week 0.** Tokenizer + 6M train loop + verifier unit tests on 100 MathCAMPS-K items.  
**Week 1.** Pretrain on 100–200M token K–2-heavy slice.  
**Week 2.** SFT on Chat-math + 20k clean GK + MathCAMPS-K solutions.  
**Week 3.** KLPO on K–2 verifiable pool, *M*=8, *\beta*=0.1.  
**Week 4.** Add Grade 3–5; ablate *M* in {1,8,32} and token vs sequence route; freeze eval suite.

Stop if K–5 pass@1 is flat for 2k KLPO steps; inspect whether *R* is 95% zero (pool too hard) or 95% one (pool too easy). Re-band like LittleLearner.

## 10. Reference catalog

### LittleLearner sandbox
- Paper: https://arxiv.org/abs/2608.13545
- Project: https://littlelearner-ll.github.io/
- Dataset: https://huggingface.co/datasets/littlelearner/LittleCurriculum
- Chat SFT: https://huggingface.co/datasets/littlelearner/LittleCurriculum-Chat
- Filter: https://github.com/littlelearner-ll/littlecurriculum-filter

### KLPO
- Site: https://yifanzhang-pro.github.io/KLPO/
- PDF: https://yifanzhang-pro.github.io/KLPO/KLPO.pdf
- Code: https://github.com/yifanzhang-pro/KLPO
- Algorithms: https://github.com/yifanzhang-pro/KLPO/blob/main/docs/algorithms.md
- Training: https://github.com/yifanzhang-pro/KLPO/blob/main/docs/training.md

### Verifiable math
- MathCAMPS: https://arxiv.org/abs/2407.00900
- MathCAMPS HF: https://huggingface.co/datasets/mathcamps/mathcamps
- GSM8K: https://huggingface.co/datasets/openai/gsm8k

### Tiny-model priors
- TinyStories: https://arxiv.org/abs/2305.07759
- FineWeb-Edu: https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu-score-2

## See Also

- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]
