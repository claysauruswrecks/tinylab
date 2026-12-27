---
---
title: LittleLearner
created: 2026-09-21
updated: 2026-09-30
type: entity
tags: [model-family, k5]
sources:
  - raw/notes/message3.txt
  - raw/papers/littlelearner-2608.13545.md
  - raw/articles/littlelearner-project-site.md
state: draft
---

# LittleLearner

**Summary:** Qwen3-dense models trained from scratch on [[littlecurriculum]] at 0.6B, 1.3B, 5B. Paper: "LittleLearner: Language Models Under Pedagogically Controlled Knowledge Exposure" (arXiv:2608.13545, Aug 2026) by Li, Zeller, Prada-Corral, Wiedemer, Mayilvahanan, Cotterell, Brendel.

**Training details:**
- Architecture: Qwen3-dense (3072 hidden, 44 layers, 24Q/8KV, 9216 FFN)
- Corpus: 88B-token LittleCurriculum (FineWeb-Edu filtered to U.S. K-5 via 5-stage pipeline)
- Hardware: 8× NVIDIA B200 GPUs, 100 hours training
- Optimizer: Sharded Muon, pure data-parallel, BF16 params, MXFP8 compute
- Context: 4096 tokens

**Key findings:**
- Post-training on MathCAMPS traces improves K-5 reasoning
- Beyond-K-5 knowledge remains at floor regardless of scale
- Elicitation works within the K-5 boundary but not beyond it
- Scaling, SFT+GRPO, and ICL all amplify in-scope K-5 capability but cannot raise Beyond-K-5
- The pretraining filter sets the effective capability ceiling

**Corpus construction:**
- 5-stage filtering: AoA pre-filter → fastText classifier → ModernBERT classifier → math/symbolic notation filter → frequency sampling
- Retains ~35% of K-5 content, rejects 99.95% of Beyond-K-5 content
- Validated against CommonCoreText ground-truth benchmark

**See Also:**
- [[littlecurriculum]] — K-5 filtered pretraining corpus
- [[klpo]] — KLPO: critic-free RL with KL penalties
- [[continual-learning-without-erasure]] — Delta 2026: pure base-weight sequential RL gains without erasure (complements LittleLearner's capability-ceiling findings: what sequential post-training can and cannot add)
- [[6m-klpo-littlecurriculum-playbook]] — 6M KLPO LittleCurriculum playbook
- [[k5-knowledge-boundary]] — K-5 knowledge boundary concept
- [[elicitation-vs-acquisition]] — distinction between eliciting latent knowledge vs acquiring new capability
