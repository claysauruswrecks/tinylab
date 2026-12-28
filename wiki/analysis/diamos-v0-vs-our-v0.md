---
title: Diamos V0 vs Our V0 — Full Comparison
created: 2026-10-30
updated: 2026-12-04
type: analysis
tags: [vocabulary, reasoning, pretrain, unigram, token, model]
sources: []
---
sources: [tinylab/model/]
---
title: diamos-v0-vs-our-v0
created: 2026-10-29
updated: 2026-10-29
type: analysis
state: current
---

## Diamos V0 vs Our V0 — Full Comparison

### Why Their V0 Generates Reasoning and Ours Collapses

### 1. Training Data — The Real Difference

**Diamos — Three Stages:**

#### Stage 1: Pretraining (4.91B tokens)
Sources (from Nemotron corpus, curated by LLMs):
- **Nemotron-CC** — LLM-classified + rephrased Common Crawl (English web)
- **Nemotron-CC-Math** — LLM-extracted math from Common Crawl (equations, code)
- **Nemotron-CC-Code** — Code from web crawl
- **Nemotron-Pretraining-Code** — GitHub code with student-teacher QA pairs
- **Nemotron-Pretrain-Specialized** — Synthetic STEM, math textbooks, scientific coding
- **Nemotron-MIND** — High-quality QA pairs
- OpenCodeReasoning — LLM-generated reasoning traces (75% of anneal phase)
- Data quality: "Every source is a curated artifact built with large models"

#### Stage 2: Instruction SFT (250M tokens)
The exact mix for instruction SFT is not fully published. What we know:
- Teaches **stopping** (stop-on-EOT: 0% → 52.5%)
- Teaches general instruction following
- Uses curated instruction corpora (tulu_sft, instruct_sft, etc.)
- The QA stage (250M tokens, 88% instruction.qa) is separate and teaches extractive answering

#### Stage 3: QA SFT (250M tokens)
| Source | Tokens | Share |
|---|---|---|
| instruction.qa | 220,000,000 | 88.0% |
| instruction.task_add | 4,750,000 | 1.9% |
| instruction.code_reasoning | 4,500,000 | 1.8% |
| instruction.task_induct | 4,500,000 | 1.8% |
| instruction.task_shift | 4,500,000 | 1.8% |
| instruction.github_code | 3,750,000 | 1.5% |
| instruction.tulu_sft | 2,500,000 | 1.0% |
| instruction.instruct_sft | 2,500,000 | 1.0% |
| instruction.web | 2,000,000 | 0.8% |
| instruction.math | 1,000,000 | 0.4% |
| **total** | **250,000,000** | |

**Us:**
- LittleCurriculum: 79,543 sequences, synthetic K-8 math word problems
- Nemotron datasets (partial, not curated)
- Total tokens trained: typically 500M–2B, rarely more
- Data quality: synthetic, narrow domain (math word problems)
- Single-stage pretrain only — no SFT at all

**Impact:** Diamos's model has seen 2–10x more tokens in a **much higher quality mix**. The 4.91B Nemotron pretrain gives the model general language understanding, which our synthetic-only training lacks. And critically: the SFT stages teach **generation behavior** (stopping, formatting, reasoning traces). We skipped SFT entirely.

### 2. Three-Stage Training

**Diamos:**
1. Pretrain on Nemotron (4.91B) — learns language representations
2. Instruction SFT (250M) — learns to follow instructions, stop on EOT
3. QA SFT (250M) — learns passage-grounded answering

**Us:**
- Single-stage pretrain on LittleCurriculum
- No instruction SFT stage
- No stop-on-EOT training

**Impact:** This is the critical difference. Diamos's base model (after pretrain) **cannot generate** — it collapses within 5 tokens. The SFT stages **teach generation behavior** (stopping, formatting, reasoning traces). We skipped SFT entirely, so our model never learned to generate coherent text.

### 3. Tokens Per Parameter

**Diamos:**
- 3.32M active params
- 4.91B tokens at pretrain = 1,481 tokens/param
- 5.41B total = 1,629 tokens/param

**Us:**
- ~7.1M params (V0, no MoE)
- 500M tokens = 70 tokens/param
- 2B tokens = 282 tokens/param

**Impact:** Diamos overtrains by design (inference-optimized). We undertrain. The gap is massive.

### 4. Sampled Softmax

**Diamos:**
- Sampled softmax with 128 unigram negatives
- Pool of 2,048 negatives, reclustered every 500 steps
- 800 banned tokens (unseen vocabulary rows)
- This is **load-bearing** — without it, ghost tokens win argmax

**Us:**
- Exact softmax (full vocabulary scoring)
- No sampling, no banning
- No pool-based loss

**Impact:** Exact softmax is slower and doesn't handle the long tail of the 16k vocab well. Diamos's sampled softmax + ban list prevents ghost token collapse.

### 5. Token Cues / Special Token Usage

**Diamos:**
- Uses `<SPECIAL_10>System`, `<SPECIAL_11>User`, `<SPECIAL_11>Assistant`
- Uses `<think>
</think>

` for reasoning traces
- The model learns to associate these tokens with reasoning behavior
- At inference, the template renders ` ASSISTANT<think>
</think>

` and the model continues from there

**Us:**
- Same special tokens
- But the model never learned to use them meaningfully because:
  1. Training data is too narrow (only math problems)
  2. No SFT to teach generation behavior
  3. Undertrained on the special token patterns

### 6. Architecture — Actually Similar

Both use:
- d_model=256, n_layers=6
- Layer types: [lin, swa, swa, lin, swa, lin]
- window=256, d_state=32
- Tied embeddings, ReLU² activation
- GQA (2:1 kv:q heads)

**The architecture is nearly identical.** This is not where the difference comes from.

### 7. Prompt Template

**Diamos:**
```
<s>System
<SPECIAL_11>User
{question}

{passage}
<SPECIAL_12>
<SPECIAL_11>Assistant
<think>
</think>


**Us (same template):**
```
<s>System
<SPECIAL_11>User
{question}

{passage}
<SPECIAL_12>
<SPECIAL_11>Assistant
<think>
</think>


```

The templates match. Our `render_prompt()` imports from the same codebase.

## The Verdict

**Our V0 collapses because we:**

1. **Never did instruction SFT** — this is the #1 reason. Diamos's model needs SFT to learn generation. Pretrain alone produces a collapsed model.
2. **Trained on narrow synthetic data** — LittleCurriculum is math-only. Diamos used diverse, curated data.
3. **Undertrained** — 70–282 tokens/param vs Diamos's 1,481.
4. **Used exact softmax instead of sampled softmax** — minor factor, but contributes to ghost token issues.
5. **No ban list** — Diamos bans 800 tokens that never appear in training.

**To reproduce Diamos's results, we need to:**

1. Do instruction SFT on diverse data (Alpaca, Dolly, Tulu)
2. Train for more tokens (at least 1B+)
3. Use sampled softmax with a ban list
4. Use a more diverse training mix
5. Teach the model to stop on EOT

## What This Means for Our Project

The 6-layer SWA architecture **is sufficient for reasoning**. The difference is in the **data quality, training stages, and token budget**. We were trying to fix a data/training problem with architecture changes. That's why all our architecture experiments (V1, Hybrid, FastSimCoT) collapsed — the root cause was never the architecture.

**Next step:** Train an instruction SFT checkpoint on diverse data, then evaluate autoregressive generation. This is the same 3-stage pipeline Diamos used.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
