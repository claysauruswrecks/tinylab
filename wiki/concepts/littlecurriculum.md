---
---
title: LittleCurriculum Filter
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [data, dataset, curation, cpu-native]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md]
confidence: high
state: draft
---

# LittleCurriculum Filter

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

## See Also
- [[bounded-pretraining]] — the methodology
- [[littlelearner-project]] — where this is used
- [[mathcamps]] — the eval suite
- [[talkie-1930]] — filter harshness comparison
