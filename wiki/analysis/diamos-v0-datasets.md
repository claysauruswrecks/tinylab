---
title: Diamos V0 Training Data — Full Dataset Inventory
created: 2026-10-30
updated: 2026-12-04
type: analysis
tags: [distillation, reasoning, pretrain, model, math, sft]
sources: []
---
sources: [tinylab/data/]
---
title: diamos-v0-datasets
created: 2026-10-29
updated: 2026-10-29
type: analysis
state: current
---

# Diamos V0 Training Data — Full Dataset Inventory

## Three-Stage Training Lineage

| Stage | Tokens | What it added |
|---|---|---|
| Pretraining | 4,910,000,000 | Base model (teacher-forced, top-1 43.4%). Cannot generate — collapses within ~5 tokens. |
| Instruction SFT | 250,000,000 | Stopping. Stop-on-EOT 0% → 52.5%, Dolly F1 0.3% → 12.8% |
| QA SFT | 250,000,000 | Passage-grounded answering and abstention. This is the published checkpoint. |

**Total: ~5.4B tokens, 1,481 tokens per active parameter**

---

## Stage 1: Pretraining (4.91B tokens)

Diamos does not publish the exact pretrain mix. From the blog post and paper, the sources are:

| Dataset | Description | Available on HF? |
|---|---|---|
| **Nemotron-CC** | LLM-classified + rephrased Common Crawl (English web) | `nvidia/Nemotron-CC-v2` ✓ |
| **Nemotron-CC-Math** | LLM-extracted math from Common Crawl (equations, code) | `nvidia/Nemotron-CC-Math-v1` ✓ |
| **Nemotron-CC-Code** | Code from web crawl | Covered by CC-v2 |
| **Nemotron-Pretraining-Code** | GitHub code with student-teacher QA pairs | `nvidia/Nemotron-Pretraining-Code-v1` ✓ |
| **Nemotron-Pretrain-Specialized** | Synthetic STEM, math textbooks, scientific coding | `nvidia/Nemotron-Pretraining-Specialized-v1` ✓ |
| **Nemotron-MIND** | High-quality QA pairs | Not found on HF |
| **OpenCodeReasoning** | LLM-generated reasoning traces (75% of anneal phase) | `nvidia/OpenCodeReasoning` ✓ |

**Key insight:** "Every source is a curated artifact built with large models." This is distillation without a teacher — the large models already did the work upstream in deciding what text was worth keeping.

---

## Stage 2: Instruction SFT (250M tokens)

The exact mix is not fully published. What we know:
- Teaches **stopping** (stop-on-EOT: 0% → 52.5%)
- Teaches general instruction following
- Uses curated instruction corpora

---

## Stage 3: QA SFT (250M tokens)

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

---

## What This Means for Us

### The Gap

| Metric | Diamos | Us |
|---|---|---|
| Data sources | 7+ diverse, curated corpora | 1 synthetic (LittleCurriculum) |
| Data quality | LLM-curated, distilled | Hand-crafted math word problems |
| Training stages | 3 (pretrain → instr SFT → QA SFT) | 1 (pretrain only) |
| Total tokens | 5.4B | ~500M-2B |
| Tokens/param | 1,481 | 70-282 |
| SFT for generation | Yes (500M tokens) | No |

### The Critical Finding

**Diamos's base model (after 4.91B pretrain tokens) also collapses.** It cannot generate — entropy 0.0005, p(top-1) = 1.0000 within 5 tokens. The SFT stages are what make it usable.

**The SFT stages teach generation behavior:**
1. Instruction SFT teaches stopping on EOT
2. QA SFT teaches extractive answering

**We never did SFT.** That's why our model collapses. The architecture is fine. The pretrain data quality matters, but the SFT stages are the real unlock.

### What We Can Reproduce

We have access to most of Diamos's datasets on HuggingFace:
- `nvidia/Nemotron-CC-v2` — English web crawl
- `nvidia/Nemotron-CC-Math-v1` — Math from web
- `nvidia/Nemotron-Pretraining-Code-v1` — Code
- `nvidia/Nemotron-Pretraining-Specialized-v1` — STEM
- `nvidia/OpenCodeReasoning` — Reasoning traces

The missing piece is the **instruction SFT mix** (not published). We'd need to approximate it with Alpaca, Dolly, or Tulu data.

### Recommended Path

1. **Pretrain on Nemotron datasets** (at least 1B tokens minimum, ideally 4.91B)
2. **Instruction SFT** on Alpaca/Dolly/Tulu (approximate Diamos's mix)
3. **QA SFT** on DROP/SQuAD (approximate Diamos's QA mix)
4. **Apply sampled softmax + ban list** during SFT stages
5. **Greedy decoding + generation.json mask** for inference

This is the same 3-stage pipeline. The architecture is already correct.

## See Also

- [[architecture-search-methodology]]
- [[edu-datasets-comparison]]
- [[dataset-token-counts]]
