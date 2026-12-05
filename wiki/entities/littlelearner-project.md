---
---
title: LittleLearner Project
created: 2026-09-07
updated: 2026-09-07
type: entity
tags: [model, cpu-native, tiny-models, data, dataset, curation]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md]
confidence: high
state: draft
---

# LittleLearner Project

## Overview
A pedagogically-bounded pretraining program by Li, Zeller, Prada-Corral, Wiedemer, Mayilvahanan, Cotterell, and Brendel (MPI-IS / ELLIS Tübingen / ETH Zürich). The claim: if you pretrain only on K-5 material, then RL on high-school problems, the model fails to generalize. ICL does not bridge the gap. Underlying "thought algorithms" need to be present in pretraining; RL just shifts mass toward them.

## Primary Artifacts
- **Paper:** arXiv:2608.13545
- **Project site:** littlelearner-ll.github.io
- **HF org:** huggingface.co/littlelearner
- **5B base card:** littlelearner/littlelearner-5b-base
- **Launch discussion:** Jay Hack, 19 Aug 2026

## Key Finding
A 5B Qwen3-dense LM trained from scratch on 88B tokens of K-5-filtered FineWeb-Edu becomes a fluent English model with a measurable, curriculum-aligned knowledge boundary. None of the post-training interventions (scaling, SFT, GRPO on OOS math, ICL) meaningfully raise Beyond-K-5 reasoning.

## Models Released
- **Scales:** 0.6B / 1.3B / 5B, each with a matched Unfiltered twin
- **Architecture:** Qwen3 dense (5.04B params, hidden 3072, 44 layers, 24Q/8KV, FFN 9216)
- **Tokenizer:** custom 64k byte-level BPE trained on LittleCurriculum
- **Training:** 88B tokens from scratch, ~100h on 8x NVIDIA B200, BF16 params, MXFP8 compute, Sharded Muon optimizer
- **In-domain BPB for 5B:** 0.536

## Interventions Tested (All Failed to Cross Boundary)
1. **Scale** (0.6B → 1.3B → 5B) — K-5 accuracy rises, Grade 8 stays on floor
2. **SFT + GRPO** — large in-scope lift, no Beyond-K-5 recovery
3. **In-context learning** — natural-prose few-shot CoT helps K-5 a couple points; Beyond-K-5 unchanged

## Slogan
**"Elicitation, not acquisition."** — post-training reweights pretrain support, does not create missing primitives.

## Comparison to Diamos Tiny Net
| | Diamos AMX tiny net | LittleLearner |
|---|---|---|
| Question | If X is **in** the mix, how fast can the net learn it? | If X is **out** of the mix, can post-training create X? |
| Answer | Yes, by ~259M tokens | No, not via scale/ICL/RL |

## See Also
- [[bounded-pretraining]] — the methodology
- [[littlecurriculum]] — the data filter
- [[elicitation-vs-acquisition]] — the central claim
- [[mathcamps]] — the eval suite
- [[talkie-1930]] — the contrastive control
- [[tiny-models-emergence]] — companion Diamos experiment
- [[data-curation-as-distillation]] — Diamos's data philosophy
