---
---
title: Edu Datasets Comparison for K-12 Math and Science
created: 2026-09-22
updated: 2026-09-22
type: concept
tags: [benchmark, k12, math, science, dataset, curation]
sources: [raw/articles/edu-datasets-comparison-k12-math-science.md]
confidence: high
state: draft
---

# Edu Datasets Comparison for K-12 Math and Science

## Best picks for training

| Dataset | Best use | Why clean | Main caution |
|---|---|---|---|
| **FineMath-4+** | Math continued pretraining | 9.6B tokens with stepwise reasoning | Web-derived; not canonical QA/SFT |
| **OpenThoughts-114k** | Reasoning SFT | 114k DeepSeek-R1 traces with verification | Synthetic rationales; sample-check |
| **MathOdyssey** | Small eval / seed set | 387 expert problems with detailed solutions | Too small for SFT; use for eval |

## K-12 grade-stratified sources

| Dataset | Scope | Grade granularity | Key data | Caveats |
|---|---|---|---|---|
| **AllenAI MathFish** | K-12 math | Fine via CCSS | 21,776 problems (13k train) | 17,968 images; filter to text-only |
| **Illustrative Math** | K-12 math tasks | Kindergarten through HS / CCSS | High pedagogical quality | CC BY-NC-SA license check |
| **Open Up Resources / IM 6-8** | Middle-school math | Grades 6-8 | Full coherent curriculum; CC BY 4.0 | Must atomize lessons |
| **EduAdapt** | K-12 science QA | Bands: 1-2, 3-5, 6-8, 9-12 | 55,602 questions; CC BY 4.0 | Grade bands; synthetic/compiled |
| **OpenStax K-12** | HS and some K-12 | Course / subject | Peer-reviewed, openly licensed | Must derive grade tags |

## Recommended stack

1. **K-5 math:** MathFish (CCSS filtered) + licensed IM tasks
2. **Grades 6-8 math:** MathFish + OpenUp Resources
3. **Grades 9-12 math:** MathFish + OpenStax
4. **Science:** EduAdapt + OpenStax explanatory layer
5. **Evaluation:** Hold out entire standards/lessons

## What to avoid

- **GSM8K** as K-12 foundation — "grade school" is not a per-item label
- **MATH / NuminaMath / competitions** for core K-12 — difficulty skew
- **Generated standards datasets** — template-generated, not educator-reviewed
- **Mixing benchmark test sets into SFT** — destroys measurement integrity

## Related

- [[mathcamps]]
- [[mathodyssey]]
- [[data-curation-as-distillation]]
- [[bounded-pretraining]]
