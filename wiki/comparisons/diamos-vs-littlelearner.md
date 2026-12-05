---
---
title: Diamos Tiny Net vs LittleLearner — Companion Experiments
created: 2026-09-07
updated: 2026-09-21
type: comparison
tags: [cpu-native, tiny-models, data, emergent-behavior, reasoning, scaling-laws, curation, elicitation]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md, raw/articles/littlelearner-bounded-pretrain-wiki-brief.md]
confidence: high
state: draft
---

# Diamos Tiny Net vs LittleLearner — Companion Experiments

## The Inverse Questions

These two 2026 experiments ask complementary questions about the relationship between data curation and model capability:

| | **Damos AMX Tiny Net** | **LittleLearner** |
|---|---|---|
| **Question** | If skill X is **in** the mix, how small/fast can the net be and still acquire X? | If skill X is **out** of the mix, can post-training create X anyway? |
| **Answer** | Yes. Skill-isolated data → behavior emerges by ~259M tokens | No. Scale/ICL/RL raise in-scope but cannot cross a validated K-5 boundary |
| **Architecture** | ~3.3M active params, 6 layers, hybrid linear/SWA | 0.6B / 1.3B / 5B Qwen3-dense |
| **Hardware** | One Intel AMX core (Emerald Rapids) | 8x NVIDIA B200 |
| **Tokens** | 4.91B pretrain + 250M instruct + 250M QA | 88B from scratch (K-5 filter) |
| **Data** | NVIDIA Nemotron + distilled skill probes | FineWeb-Edu, K-5 filtered (LittleCurriculum) |
| **Key metric** | Emergence probes (93% induction, 47% add2) | Grade-stratified MathCAMPS, BPB |
| **Post-training role** | SFT teaches *stopping*, not new algorithms | SFT/GRPO amplify in-scope, widen the gap |

## Why Both Matter

Damos asks: *how little data do I need if I isolate the skill?*
LittleLearner asks: *how much data do I need if I exclude the skill?*

Together they establish a **design rule for data mixes**:

1. **Name the primitive** (induction, positional shift, two-digit add, algebraic manipulation, proof by contradiction, ...)
2. **Verify it has support in pretrain** (skill-sliced counts, not vibes)
3. **Only then spend RL budget amplifying it**
4. **If step 2 fails, change the mix or add a tool, don't "GRPO harder"**

This rule underpins the elicitation playbook for tiny models: if the base model can already sample correct traces (step 2), then methods like [[think-prune-train]] or [[quiet-star]] can elicit reasoning. If not, [[klpo]] or other RL methods won't open a new capability boundary — that requires changing the pretrain mix.

## Shared Conclusions

### Curation is the lever (and the ceiling)
- **Damos:** Curation is the lever — isolate X, watch it appear
- **LittleLearner:** Curation is the ceiling — exclude X, watch scale/ICL/RL fail

### Post-training has limited scope
- **Damos:** SFT teaches *stopping*, not new algorithms
- **LittleLearner:** SFT/GRPO amplify in-scope, widen the gap with OOS

### Token budget is cheap at small scale
- **Damos:** 5.4B tokens on one AMX core ≈ a few days
- **LittleLearner:** 88B tokens on 8 B200s ≈ 100 hours

### The field needs better primitives
- **Damos:** At 3M params, capability ≈ whether the behavior is dense in the mix
- **LittleLearner:** If the primitive is missing, there is nothing for RL to amplify

## The Talkie-1930 Contrast

[Talkie-1930](entities/talkie-1930.md) sits between these two results:
- It has a **temporal bound** (pre-1931 English) like LittleLearner's pedagogical bound
- It can be "RL'd into coding" via SFT on modern traces
- Why? Three leading hypotheses:
  1. **Primitive richness:** 1930 scientific prose contains variables, cases, algorithms
  2. **Surface vs algorithm:** Python is new notation for old algorithms; grade-8 CCSS may be new algorithms
  3. **Teacher leakage:** Talkie-coder SFT on modern traces; LittleLearner GRPO needs base to sample correct trace

## Key Differences in Methodology

| Dimension | Damos | LittleLearner |
|---|---|---|
| **Approach** | Roofline-first design from hardware constraints | Pedagogical-first design from curriculum standards |
| **Scale strategy** | Tiny (3M active), one-core | Moderate (5B), 8-GPU |
| **Data philosophy** | Distilled, skill-tagged, LLM-curated | Filtered, precision-first, K-5 aligned |
| **Eval focus** | Synthetic skill probes, DROP/SQuAD/Dolly | Grade-stratified MathCAMPS, BPB, NGSS Jeopardy |
| **Failure mode** | Arithmetic (retrieves, compares, cannot calculate) | Beyond-K-5 reasoning (elicitation not acquisition) |
| **Uncertainty** | MoE pretrain weights not published | 65% of true K-5 discarded (filter harshness) |

## Open Questions

1. **Do the results hold at larger scales?** Damos 32-core trillion-token run vs LittleLearner 30B+ sandbox
2. **Is the K-5 ceiling real or filter-induced?** High-recall LittleCurriculum could change the picture
3. **Can a tiny model (Damos-scale) cross the K-5 boundary if the right primitives are in the mix?** The inverse of both experiments
4. **What exactly counts as a "primitive"?** Induction? Positional awareness? Algebraic manipulation? Proof?
5. **Is the hardware constraint (AMX core) the real constraint, or just an enabler?** The 32-core scaling path matters here

## See Also
- [[cpu-native-training]] — the methodology both use (different hardware)
- [[data-curation-as-distillation]] — Damos's data philosophy
- [[bounded-pretraining]] — LittleLearner's methodology
- [[elicitation-vs-acquisition]] — the central claim from LittleLearner
- [[tiny-models-emergence]] — what Damos's model discovers
- [[talkie-1930]] — the contrastive control that sits between them
- [[littlelearner-project]] — the experiment details
- [[amx-reasoning-v1-instruct]] — Damos's trained model
- [[elicitation-playbook]] — how the design rule applies to answer-only data
- [[special-token-design]] — the token protocol used in elicitation
