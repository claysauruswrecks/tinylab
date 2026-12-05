---
title: SYNTH Training — Fully Synthetic Single-Stage LLM Training
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [synthetic-data, single-stage-training, encyclopedic-seeds, stenographic-traces, abstention, baguettotron, pleias]
sources: [raw/articles/synth-pleias-its-all-training.md]
related: [synch-training, phi-series, synthetic-pretraining, reasoning-traces, abstention-calibration, deep-narrow-stacks, context-language-models, autoresearch]
state: current
---
---
# SYNTH Training — Fully Synthetic Single-Stage LLM Training

SYNTH (PleIAs "It's All Training") collapses conventional pre-, mid-, and post-training into one stage using a fully synthetic corpus derived from ~58.7k curated encyclopedic seeds. Models trained only on SYNTH reach competitive accuracy with open baselines while using 10–140× fewer tokens.

## Core mechanism

**Seed set:** 50k Wikipedia Vital Articles (levels 1–5) + ~8.7k specialized articles (law, medicine, chemistry) + ~3.7k Wikibooks pages. Source is CC-BY-SA; Structured Wikipedia supplies clean section-level text.

**Amplification:** 100× factor (~80M seed tokens → ~75–80B synthetic tokens across 8 languages, ~20% non-English). Two-stage generation:
1. Stage 1: Distill query model (LoRA on Gemma-3-12B-base) and reasoning model from frontier supervision (Gemini 2.5 Pro class). Frozen bge-m3 + FAISS IVF-flat retriever supplies nearest-neighbor context.
2. Stage 2: Sample constraint priors over query type, complexity, user profile, language, style. Route through task adapters: memorization/retrieval (back-translated answers + stenographic reasoning traces), RAG with citations, arithmetic, MCQ, editing/extraction/translation, creative writing under constraints, practical knowledge.

**Stenographic reasoning traces:** Logical, epistemic, verification, and tree-structure markers embedded in the training distribution. Models are prompted by seeding the assistant turn with a think token.

## Models

| Model | Params | Layers | d | Notes |
|---|---|---|---|---|
| Monad | 56M | 64 | 384 | Custom ~8k English tokenizer |
| Baguettotron-350M | 321M | 80 | 576 | Deliberately deep |
| Baguettotron-600M | 594M | 48 | 1024 | Qwen-like |
| Baguettotron-MoE | 13B total / ~1B active | 47 | 1280 | 16 experts, top-1 |

Shared tokenizer: 65k BPE with special reasoning tokens. Training: Nanotron/torchtitan, AdamW, seq_len=2048, 50–200B tokens.

## Results

At iso-compute, SYNTH outperforms filtered web baselines (FineWiki, FinePDFs-Edu). Baguettotron-600M is competitive with Qwen3-0.6B, LFM2.5-350M, SmolLM2-360M, and Gemma-3-270M on 22 MCQ + 8 open-ended tasks while using 80–700× fewer reported pre-training tokens.

**Truthfulness:** Reasoning traces improve truthfulness and domain reasoning (up to ~10 points on selected suites) vs. no-trace ablation.

**FActScore-style recall:** Highest in each size tier. In-seed precision ~82% (MoE). Held-out Wikipedia Good Articles trigger high abstention (~67% vs. ~7% for web-trained MoE comparator) and lower precision (~62%).

**Domain adaptation:** ~93M-token telecom seed (Wikipedia + 3GPP) amplified ~10× doubles judge scores over base 600M model.

## Design against model collapse

SYNTH counters recursive synthetic training collapse by:
1. Grounding every example in a retrieved seed passage
2. Sampling heterogeneous constraint priors (language, style, complexity, user persona)
3. Mixing task families explicitly
4. Using open seed+generator licensing

Sits closer to "engineered curriculum from encyclopedic seeds" than to pure web rephrasing or unconstrained textbook generation.

## Key differentiators vs. prior synthetic pre-training

- **Phi series / Cosmopedia:** Textbook-style synthetic pre-training. Single-template generation risks reduced diversity and weaker factual grounding.
- **FinePhrase / Nemotron-CC:** Rephrasing pipelines with diminishing returns beyond modest generator sizes.
- **Open-Thoughts:** Public instruction/reasoning traces applied after web pre-training, not as sole curriculum.
- **SYNTH:** Fully open seed+generator, retrieval-grounded back-translation, explicit stenographic reasoning traces in single mixture, abstention outside seed coverage without separate SFT/RL.

## Known limits

(See also [[context-language-models]] for why model-controlled data ops often outperform human-designed pipelines.)

- Parametric knowledge bounded by seed corpus
- Cultural coverage reflects English Wikipedia contributor skew
- Generative quality remains that of small models
- Full generation code not released at submission
- Safety/integrity scores track Wikipedia-derived distribution

## Epistemic calibration

Emerging at ~300M parameters: models trained on SYNTH show elevated abstention on out-of-seed content, suggesting built-in uncertainty estimation without dedicated calibration data.

## See Also

- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]
