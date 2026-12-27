---
title: Continual Learning Without Erasure — Base-Weight Self-Improvement, Test-Time Correction Geometry, Backprop-Free Memory
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [continual-learning, catastrophic-forgetting, sequential-rl, grpo, dr-grpo, dora, base-weight, test-time-intervention, error-gating, token-cap, backprop-free, local-plasticity, hebbian, access-failure, qwen3.5, iris, fern]
sources: [raw/articles/continual-learning-without-erasure-delta-2026.md]
confidence: low
related: [frontier-learning, klpo, littlelearner, recursive-self-improvement-overview, score-centering-stabilizes-off-policy-rl, coconut-latent-cot, kuramoto-hebbian-coupling, snapping-activation, inkling-2-mini-thinkingless-wsp]
---

# Continual Learning Without Erasure — Base-Weight Self-Improvement, Test-Time Correction Geometry, Backprop-Free Memory

**Author:** Delta (Holiday Lab / Suzan Maseki), research note dated 25 December 2026. Source: https://suziedeltatwo.github.io/ (full protocols "available on request" — no public code or training logs recorded).

**Central claim:** competence during sequential learning is protected primarily through **update geometry and access control**, not replay buffers, heavy regularization, or architectural expansion. Three independent empirical tracks; all results preliminary (late-2026); negative results reported explicitly (a credibility signal).

**Confidence: LOW** — single author note, no public code, no independent replication, protocols on request only. The report's honest negative results (LiveCodeBench flatness, Fern pre-birth, cue-decay collapse) raise plausibility but do not substitute for verification.

## Track 1 — Pure Base-Weight Sequential RL on Qwen3.5-4B (Math → Code → Logic)

**Setup:** sequential multi-domain RL applied directly to base weights. **Zero old-domain replay, no adapters, no teacher distillation.** 6 hours, single RTX PRO 6000 Blackwell (96 GB), ~1.83M rollout tokens in the matched comparison.

**Results:**
- Sealed 576-item unseen procedural suite: **46.35% → 59.55% (+13.19 pp, p = 1.52×10⁻¹⁰)**
- Domain-wise: +13.02 pp (Math), +11.98 pp (Code), +14.58 pp (Logic)
- Held-out 65k-token natural-text NLL **improved** (2.48170 → 2.48028); eval token count fell 14.9%
- External 467-item suite: +4.93 pp (54.18% → 59.10%, p = 0.00674); **AIME 2024–25 +15.00 pp** (13.33% → 28.33%, p = 0.00391); MATH-500 L5 +10.00 pp
- LiveCodeBench v6: **−3.17 pp, non-significant** (negative result — procedural code gains do not transfer to competitively phrased, token-capped problems)

**Matched head-to-head vs All-Linear DoRA + Dr. GRPO (45 min/domain):**
- Pure base-weight used **3.45× fewer tokens** (1.83M vs 6.31M)
- Tied on sealed suite (55.03% vs 56.25%, p = 0.632)
- **+8.33 pp on unseen Code** vs DoRA
- Avoided DoRA's fluency degradation (+0.0147 NLL)
- Post-Logic probe drops near zero: −2.08 pp Math, 0.00 pp Code

**Why this matters:** contradicts the common assumption that adapter methods are required to avoid catastrophic forgetting at LLM scale. Pure full-weight sequential RL can show *positive* backward transfer on held-out NLL. Consistent with CoLES-suite findings (2026) that sequential full updates can exhibit positive backward transfer while shared LoRA "learns less and forgets more."

**Open ablations:** equal-token pure-vs-DoRA; scale to 8B–27B; hybrid pure-base + lightweight gated adapters.

## Track 2 — Test-Time Correction Geometry (Frozen Models)

**Setup:** frozen Qwen3.5-0.8B and 4B; 256 multi-step arithmetic traces with **planted mid-trace errors** vs matched error-free controls. Baselines: no intervention, shuffled controls, "Wait" injection, fixed re-read text, fresh retry.

**Core finding — additive vs multiplicative:**
- **Multiplicative gain scaling: inert.**
- **Additive error-gated state interventions: large recovery** — 62.9% (4B, 1-position), **79.7%** (4B, 2-token window); 48.4% on 0.8B where fixed re-read failed
- **Ungated application destroys correct traces: −12.1 pp (4B), −30.5 pp (0.8B) → gating is mandatory**

**Token-cap rescue is domain-asymmetric (N = 56 capped external items):**
- Continuation to 4096 tokens: rescues 37.5% of MATH-500 L5 and 12.5% of AIME, but **0/16 LiveCodeBench v6**
- Fresh concise prefix retry: recovers 12.5% of LiveCodeBench
- **Math benefits from productive continuation of partial derivations; code enters dead-end trajectories requiring prefix reset**

**Implementation:** additive intervention = controlled residual addition to residual-stream or K/V states at a detected error locus; gating from token-level entropy, value-function estimates, or verifier disagreement. Treat math and code token budgets as **separate policies**.

## Track 3 — Backprop-Free Biological Memory: Iris and Fern

**Iris** — local-plasticity agent, two writable I/O maps under a cue-gated selector:
- 32 lives, 106,896 visits: preserved conflicting maps across 256-step disuse gaps with **zero writes to the inactive map** (70.4% / 72.0% intact)
- Cue-routing trace artificially lengthened: accuracy collapsed 69.3% → 50.6% **with all weights unchanged** → pure **access failure, not erasure**
- "Apathy trap": clue-buying collapsed after hidden rule reversal (64.7% → 5.1%); passive decay of negative value estimates rescued all 40 twin agents
- Storage-rent mechanisms: −55.4% parameters, improved return; **freezing beat aggressive pruning** under transient noise

**Fern** — pre-birth embodied developmental simulation (~35k practice cells):
- Moving shadows + change-sensitive retinae break naïve Hebbian object constancy without active fixation anchors
- Daytime capacity saturation: responsiveness ~60% (morning) → ~20% (evening) → early curricula must remain sparse
- Welfare audits need blinded external protocols (internal monitoring misses hunger)

## Unifying Principles (from the report)

1. Geometry and selective access protect prior competence better than pure regularization in the reported regimes
2. Internal-state interventions must be gated; ungated application destroys correct behavior
3. Token-budget and retry strategies must be domain-aware
4. Behavioral collapse can occur with fully intact weights (access failure ≠ erasure)
5. Negative results are informative and should be reported

## Prior Work Catalogued

- **Catastrophic forgetting:** McCloskey & Cohen 1989; Ratcliff 1990; French 1999; Robins 1995
- **Regularization:** EWC (Kirkpatrick et al. 2017, arXiv:1612.00796)
- **PEFT / orthogonal subspace:** LoRA (arXiv:2106.09685), DoRA (arXiv:2402.09353, NVlabs/DoRA); O-LoRA, InfLoRA, SST, COLORS, SLoRA, PIECE (2023–2026); SST shows protecting large principal-subspace fractions nearly eliminates forgetting at scale
- **RL for LLMs:** GRPO / DeepSeekMath (arXiv:2402.03300), DeepSeek-R1 (Nature 2025), Dr. GRPO (length/difficulty bias fixes); self-rewriting lines (2025–2026, 27B-scale); CoLES continual post-training suite (2026)
- **Biological memory:** Complementary Learning Systems (McClelland, McNaughton & O'Reilly 1995); Hebbian / three-factor local plasticity; engram dynamics and access-vs-storage distinctions (2024–2026)

## tinylab Relevance Assessment

### High relevance to the learning program

1. **Track 1 directly challenges tinylab's adapter-centric assumptions.** If pure base-weight sequential RL with zero replay matches or beats DoRA at 3.45× fewer tokens on Qwen3.5-4B, the tinylab sequential-training stack should re-examine whether LoRA/DoRA adapters are needed at all for multi-domain stages. The frontier-learning infrastructure ([[frontier-learning]], [[klpo]], GRPO trainers) is the natural harness — the missing piece is a pure full-weight sequential-RL arm instrumented side-by-side.
2. **Fluency metric discipline:** the held-out NLL improvement (2.48170 → 2.48028) is the key safety metric — sequential RL *without* fluency collapse. Any tinylab sequential run should track held-out NLL at every stage, not just domain probes.
3. **Track 2 gating result is a transferable safety rule:** any test-time state intervention (residual-stream nudges, KV edits) must be error-gated. This connects to the tinylab [[snapping-activation]] and activation-editing work — ungated edits destroying correct behavior is the same failure mode.
4. **Domain-asymmetric token policies:** math = continuation, code = prefix reset. Directly applicable to tinylab's reasoning-effort/token-budget policies; a uniform max-length policy is provably suboptimal on capped code items (0/16 rescue by continuation).
5. **Track 3 access-vs-erasure distinction** is a diagnostic template: instrument weight-change metrics and behavioral metrics *separately* in any continual tinylab run. A behavioral collapse with intact weights is an access/routing problem, not a training problem. Iris's zero-write inactive-map preservation is a candidate design for multi-domain tinylab checkpoints.
6. **Qwen3.5-4B is in-family** with tinylab's Qwen3.6/Qwen4 local stack — the Track 1 setup is close to reproducible on tinylab hardware (single 96 GB GPU needed; smaller scales open).

### Validation Recommendations

1. Reproduce Track 1 on Qwen3.5-4B (or tinylab's current Qwen family): Math → Code → Logic sequential GRPO, zero replay, pure full-weight; measure sealed-probe gains + held-out NLL at every stage
2. Equal-token ablation: pure base-weight vs All-Linear DoRA + Dr. GRPO at matched token budget (the source's own open ablation)
3. Track 2 on tinylab models: plant mid-trace errors in arithmetic traces; test additive gated vs ungated residual interventions; verify the gating-mandatory result
4. Track 2 token-cap: run capped MATH vs LiveCodeBench items with continuation vs prefix-reset policies
5. Instrument access-vs-erasure separately in any sequential tinylab run (weight-change vs behavioral accuracy)

### Caveats

- No public code, training logs, or reproducible protocols — "available on request"
- Single-author preliminary note; p-values reported but experimental details (seeds, probe construction, sealed-suite provenance) not public
- The sealed 576-item suite and external 467-item suite are not described in enough detail to independently verify
- Track 3 (Iris/Fern) is simulation-level biology, not transformer research — relevance is conceptual/diagnostic, not direct
- LiveCodeBench −3.17 pp dip is honest but shows the method's limits on competitively phrased code

## Cross-References

- [[frontier-learning]] — GRPO post-training with procedural generators (same RL family as Track 1)
- [[klpo]] — critic-free RL with KL penalties (alternative to Dr. GRPO baseline)
- [[littlelearner]] — Qwen3-dense from-scratch training; capability-ceiling results complement Track 1's gains-without-forgetting
- [[score-centering-stabilizes-off-policy-rl]] — RL stability techniques adjacent to sequential RL
- [[coconut-latent-cot]] — latent reasoning; Track 2's additive interventions are a test-time complement
- [[kuramoto-hebbian-coupling]] — Hebbian dynamics background for Track 3
- [[snapping-activation]] — activation editing; ungated-edit failure mode parallels Track 2
- [[inkling-2-mini-thinkingless-wsp]] — zero-training weight edit (other direction: static edit vs sequential learning)
- [[recursive-self-improvement-overview]] — self-improvement context for base-weight self-modification

## References

1. Delta (2026), Continual Learning Without Erasure — https://suziedeltatwo.github.io/
2. McCloskey & Cohen (1989) — https://doi.org/10.1016/S0079-7421(08)60536-8
3. Kirkpatrick et al. (2017), EWC — https://arxiv.org/abs/1612.00796
4. Hu et al. (2021), LoRA — https://arxiv.org/abs/2106.09685
5. Liu et al. (2024), DoRA — https://arxiv.org/abs/2402.09353 — https://github.com/NVlabs/DoRA
6. Shao et al. (2024), DeepSeekMath/GRPO — https://arxiv.org/abs/2402.03300
7. DeepSeek-AI (2025), DeepSeek-R1 — Nature / arXiv updates
8. McClelland, McNaughton & O'Reilly (1995), Complementary Learning Systems