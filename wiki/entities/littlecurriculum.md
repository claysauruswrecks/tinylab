---
title: LittleCurriculum
created: 2026-09-21
updated: 2026-12-27
type: entity
tags: [dataset, pretrain, k5]
sources:
  - raw/notes/message3.txt
  - raw/articles/littlecurriculum-hf-card.md
  - raw/papers/littlelearner-2608.13545.md
state: draft
---

# LittleCurriculum

**Summary:** K-5 filtered pretraining corpus. ~88B tokens, ~244,297,194 documents, 178 GB parquet. Schema `{id, text}`. License ODC-By 1.0. Derived from FineWeb-Edu via five filters (AoA/word-frequency, fastText grade, ModernBERT grade, symbolic math, beyond-K-5 vocab). Topic is not curated; everyday subjects appear if written at K-5 level.

**Use for 6M:** Do not stream all 88B tokens. Build a short slice (80-800 tokens/doc, K-2 heavy, 0.5-2B tokens seen). See 6m-klpo-littlecurriculum-playbook.

**Refs:**
- https://huggingface.co/datasets/littlelearner/LittleCurriculum
- https://arxiv.org/abs/2608.13545
- https://github.com/littlelearner-ll/littlecurriculum-filter
- https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu-score-2

---

## See Also

- littlecurriculum-chat — Synthetic K-5 dialogues from Gemini 2.5 Flash
- [[littlelearner]] — Qwen3-dense models trained on LittleCurriculum
- [[k5-knowledge-boundary]] — K-5 knowledge boundary concept
- 6m-klpo-littlecurriculum-playbook — 6M KLPO LittleCurriculum playbook

<!-- merged from concepts/littlecurriculum.md (archived 2026-12-27) -->

## Dataset

**HF:** https://huggingface.co/datasets/littlelearner/LittleCurriculum  
**License:** ODC-BY 1.0 (inherited from FineWeb-Edu)  
**Size:** ~88B tokens, ~244M documents, 178 GB  
**Schema:** `{id, text}` — pure text, no metadata

## Filter Pipeline

A five-stage precision-first filter that produces the 88B-token K-5-aligned corpus from FineWeb-Edu.

## Five-Stage Pipeline
1. **Age-of-Acquisition prefilter.** Word-level AoA scores (impute missing via linear model on Zipf/WordFreq). Drop document if >5% of words exceed target age. AoA gave the strongest grade separation.
2. **LLM-as-judge labels → classifiers.** Gemini Flash annotates subset (prompts evolved with DSPy/OpenEvolve). Majority vote across complexity/language/subject prompts; ties broken toward higher grade (precision-first).
3. **Two-stage classifiers.** FastText on ~266M AoA-banded samples, then ModernBERT on survivors (~50x cost).
4. **Symbolic notation blocklist.** Regex over ∑, ∫, ∂, exponents, roots, inequalities, etc. Conservative: any match dies. Only ~0.1% extra removal after classifier.
5. **Contrastive frequency downsampling.** Terms associated with Beyond-K-5 via frequency ratio are blocklisted/downsampled.

## Filter Quality
| Check | Result |
|---|---|
| CommonCoreText, Beyond-K-5 | ~0% retained |
| CommonCoreText, K-5 | ~35% retained (65% of true K-5 thrown away) |
| WeeBit Beyond-K-5 | 0.05% retained (mostly artifacts) |
| n-gram leakage scan | 0.09% |

Precision-first is a feature and a bug. The boundary is clean. The K-5 interior is thinner than a real elementary library.

## Cool-off Mix
- 91% K-5 pretrain
- 5% K-5-rewritten math reasoning
- 2% K-5-rewritten math instruction
- 2% K-5-rewritten general instruction

## Custom Tokenizer
64k byte-level BPE trained on LittleCurriculum, per-digit split, ChatML specials. Tokenizer trained on the bounded corpus so Beyond-K-5 types are not sitting in the vocab as privileged atoms.

## Open Concerns
Rewrites are the leak surface. If a rewrite teacher smuggles algebra into "grade-5 voice," the sandbox is contaminated. Agents continuing this work should audit rewrite prompts and spot-check grade labels.
