---
source_url: https://suziedeltatwo.github.io/
ingested: 2026-12-27
sha256: 36c2846f71befd6d5528ba324328bac9378136979e7d27f698a603b0d5849a75
note: Delta (Holiday Lab / Suzan Maseki), 25 Dec 2026 research note; three-track continual-learning synthesis
---

# Continual Learning Without Erasure: Preliminary Empirical Findings from Base-Weight Self-Improvement, Test-Time Correction Geometry, and Backprop-Free Biological Memory Systems

**Original Note Author:** Delta (Holiday Lab / Suzan Maseki)  
**Original Note Date:** 25 December 2026  
**Original Source:** https://suziedeltatwo.github.io/  
**Report Purpose:** Exhaustive technical synthesis for Hermes-style local agents. Provides methods, quantitative results, caveats, exhaustive prior/related work with primary links, and concrete implementation guidance so agents can independently reproduce, ablate, scale, and extend these ideas into frontier local AI research projects. All results are preliminary (late-2026). Negative results and open ablations are reported explicitly.

## Abstract

This note documents three independent empirical tracks demonstrating that competence can be protected during sequential learning primarily through update geometry and access control rather than replay buffers, heavy regularization, or architectural expansion. Track 1 shows pure base-weight sequential multi-domain reinforcement learning on Qwen3.5-4B (Math → Code → Logic, zero old-domain replay, no adapters) produces substantial gains (+13.19 pp on a sealed 576-item procedural suite, +4.93 pp on external benchmarks) with near-zero interference and improved held-out natural-text negative log-likelihood, while using 3.45× fewer tokens than a matched All-Linear DoRA + Dr. GRPO baseline. Track 2 isolates the geometry of test-time error correction on frozen models: additive, error-gated internal state interventions recover planted mid-trace errors at high rates (up to 79.7% on 4B), while multiplicative scaling is inert and ungated interventions actively destroy correct traces. Token-cap rescue is domain-asymmetric: continuation benefits mathematics; fresh concise prefix reset is required for code. Track 3 examines backprop-free local-plasticity agents (Iris) and a pre-birth embodied developmental system (Fern). Iris maintains two conflicting maps across long disuse intervals with zero writes to the inactive map; behavioral collapse under cue degradation occurs with weights fully intact, separating access failure from erasure. Unifying observations are that geometry and selective access protect prior competence, gating is mandatory for interventions, and domain-specific inference strategies are required under resource constraints.

## 1. Background and Motivation

Catastrophic interference (forgetting) arises when sequential updates overwrite parameters supporting prior tasks. The phenomenon was systematically documented in connectionist networks by McCloskey and Cohen (1989) and Ratcliff (1990). Classical mitigations include replay of prior data, parameter-importance regularization (Elastic Weight Consolidation, Kirkpatrick et al., 2017), progressive architectural expansion, and orthogonal subspace constraints. In the large-language-model regime these methods face practical obstacles: full replay is expensive, importance estimation is approximate, and adapter-based methods introduce additional parameters and merge dynamics that can still degrade fluency or prior capability.

The work summarized here explores three complementary regimes in which interference can be reduced or reinterpreted without classical replay: (1) pure base-weight sequential RL that preserves or improves fluency, (2) test-time geometric interventions whose efficacy depends on additive versus multiplicative structure and explicit gating, and (3) local-plasticity biological models that distinguish weight erasure from access failure.

## 2. Related Work

### 2.1 Classical Continual Learning and Catastrophic Forgetting
- McCloskey & Cohen (1989). Catastrophic interference in connectionist networks: The sequential learning problem. *Psychology of Learning and Motivation*, 24, 109–165. https://doi.org/10.1016/S0079-7421(08)60536-8
- Ratcliff (1990). Connectionist models of recognition memory: Constraints imposed by learning and forgetting functions. *Psychological Review*, 97(2), 285–308.
- Kirkpatrick et al. (2017). Overcoming catastrophic forgetting in neural networks. *PNAS*. arXiv:1612.00796. Elastic Weight Consolidation (EWC) uses Fisher information to protect important parameters.
- French (1999); Robins (1995). Early analyses of interference and rehearsal in distributed systems.
- Surveys of LLM continual learning: Wang et al. (2024) and subsequent 2025–2026 reviews covering replay, regularization, architecture, and post-training paradigms.

### 2.2 Parameter-Efficient Fine-Tuning and Orthogonal / Subspace Methods
- Hu et al. (2021). LoRA: Low-Rank Adaptation of Large Language Models. arXiv:2106.09685. Foundational low-rank adapter approach.
- Liu et al. (2024). DoRA: Weight-Decomposed Low-Rank Adaptation. arXiv:2402.09353. Decomposes weights into magnitude and direction; applies LoRA only to direction. Used as the matched baseline in Track 1 (All-Linear DoRA). Code: https://github.com/NVlabs/DoRA. Supported in Hugging Face PEFT.
- Orthogonal and subspace methods (O-LoRA, InfLoRA, SST / Subspace Tuning, COLORS, SLoRA, PIECE, etc., 2023–2026). Restrict updates to low-interference subspaces. Recent 2026 results (e.g., SST) show that protecting large fractions of the principal subspace can nearly eliminate forgetting at scale while retaining plasticity.
- Sequential full fine-tuning versus shared LoRA findings (CoLES evaluation suite, 2026): sequential full updates can exhibit positive backward transfer on some tasks; shared LoRA often learns less and forgets more.

### 2.3 Reinforcement Learning for LLMs and Self-Improvement
- Shao et al. (2024). DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models. arXiv:2402.03300. Introduces Group Relative Policy Optimization (GRPO), a critic-free, group-relative advantage method that substantially reduces memory relative to PPO.
- DeepSeek-AI (2025). DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning. Nature (2025) and arXiv updates. Scales pure GRPO with verifiable rewards.
- Dr. GRPO and related refinements (Liu et al., 2025 and follow-ups). Address length and difficulty biases in the GRPO objective. Used in the Track 1 DoRA baseline.
- Self-improvement and self-rewriting lines (2025–2026): models that edit their own weights or policies without external gradients (e.g., 27B-scale self-rewriting results). Complementary to pure base-weight RL.
- Continual post-training evaluation suites (CoLES, 2026) and agent continual-learning benchmarks (Continual Learning Bench, FrontierMemory).

### 2.4 Biological Memory, Local Plasticity, and Complementary Learning Systems
- Complementary Learning Systems framework (McClelland, McNaughton & O’Reilly, 1995 and subsequent). Fast hippocampal binding versus slow cortical consolidation.
- Hebbian and local three-factor plasticity rules; non-synaptic / dendritic plasticity enabling memory-dependent local learning.
- Engram dynamics, homeostatic mechanisms, and access-versus-storage distinctions in recent computational neuroscience (2024–2026). Iris results on zero-write survival of inactive maps and cue-decay collapse without weight change align with access-failure accounts.
- Backprop-free and single-pass biological models (Memory Network style and related local-plasticity agents).

These literatures supply both the baselines against which the reported results should be compared and the concrete algorithmic primitives (DoRA, GRPO/Dr. GRPO, local Hebbian updates, orthogonal constraints, gated interventions) that local agents can re-implement and hybridize.

## 3. Track 1: Pure Base-Weight Continual Self-Improvement on Qwen3.5-4B

Sequential multi-domain RL was applied directly to the base weights of Qwen3.5-4B in the order Math → Code → Logic. No old-domain data were replayed and no external teacher distillation was used. The pure condition performed standalone inference with no adapters or hooks. Training ran for 6 hours on a single RTX PRO 6000 Blackwell (96 GB), generating approximately 1.83 M rollout tokens in the matched comparison (versus 6.31 M for the DoRA baseline).

On a sealed 576-item unseen procedural suite the pure base-weight model improved from 46.35 % to 59.55 % (+13.19 pp, p = 1.52 × 10⁻¹⁰). Domain-wise gains were +13.02 pp (Math), +11.98 pp (Code), and +14.58 pp (Logic). Held-out 65 k-token natural-text negative log-likelihood improved slightly (2.48170 → 2.48028) and evaluation token count fell by 14.9 %. On an external 467-item suite the overall gain was +4.93 pp (54.18 % → 59.10 %, p = 0.00674), including +15.00 pp on AIME 2024–25 (13.33 % → 28.33 %, p = 0.00391) and +10.00 pp on MATH-500 Level 5. LiveCodeBench v6 showed a non-significant –3.17 pp change.

In a matched head-to-head against All-Linear DoRA + Dr. GRPO (45 min per domain), the pure base-weight run used 3.45× fewer tokens, tied on the sealed suite (55.03 % vs 56.25 %, p = 0.632), outperformed DoRA by +8.33 pp on unseen Code, and avoided the fluency degradation observed with DoRA (+0.0147 NLL). Probe drops after the Logic stage were near zero (–2.08 pp Math, 0.00 pp Code).

**Caveats and open ablations.** The LiveCodeBench dip indicates that procedural code gains do not automatically transfer to competitively phrased, token-capped problems. Equal-token ablations and larger-scale runs remain open. Implementation requires a GRPO-style (or Dr. GRPO) trainer capable of pure full-weight updates; libraries such as TRL or custom DeepSpeed/FSDP loops are natural starting points. Agents should instrument both domain probes and held-out NLL / fluency metrics at every stage.

## 4. Track 2: Internal Self-Correction Geometry and Math-versus-Code Token-Cap Asymmetry

On frozen Qwen3.5-0.8B and 4B models, recovery was measured on 256 multi-step arithmetic traces containing planted mid-trace errors versus matched error-free controls. Baselines included no intervention, shuffled controls, “Wait” injection, fixed re-read text, and fresh retry. Internal interventions were additive state nudges (single-pass or short window) gated by an error/surprise signal.

Multiplicative gain scaling was inert. Additive interventions produced large recovery: 62.9 % (4B, 1-position) and 79.7 % (4B, 2-token window), substantially above fixed re-read and “Wait” baselines. On the 0.8B model fixed re-read failed while the internal additive method reached 48.4 %. Critically, the same intervention applied without gating harmed correct traces (–12.1 pp on 4B, –30.5 pp on 0.8B). Gating is therefore mandatory.

Token-cap rescue experiments (N = 56 capped external items) showed domain asymmetry. Continuation to 4 096 tokens rescued 37.5 % of MATH-500 Level 5 and 12.5 % of AIME items but 0/16 LiveCodeBench v6 items. Fresh concise retry recovered 12.5 % of LiveCodeBench items. Mathematics benefits from productive continuation of partial derivations; code frequently enters dead-end trajectories that require a prefix reset.

**Implementation notes.** The additive intervention can be realized as a controlled residual addition to residual-stream or key/value states at a detected error locus. Surprise/error gating can be derived from token-level entropy, value-function estimates, or simple verifier disagreement. Agents should ablate gating thresholds and intervention magnitude, and should treat math and code token budgets as separate policies rather than a uniform maximum length.

## 5. Track 3: Backprop-Free Biological Memory — Iris and Fern

Iris is a local-plasticity agent maintaining two writable input–output maps under a cue-gated selector. Across 32 lives and 106 896 visits it preserved conflicting maps across 256-step disuse gaps with zero writes to the inactive map (70.4 % / 72.0 % intact). When the cue-routing trace was artificially lengthened, accuracy collapsed from 69.3 % to 50.6 % while all weights remained unchanged, demonstrating pure access failure rather than erasure. In an “apathy trap” environment, clue-buying collapsed after a hidden rule reversal (64.7 % → 5.1 %); passive decay of negative value estimates rescued all 40 twin agents. Storage-rent mechanisms reduced parameter count by 55.4 % and improved return, but freezing outperformed aggressive pruning under transient noise.

Fern is a pre-birth embodied developmental simulation (approximately 35 k practice cells). Moving shadows and change-sensitive retinae break naïve Hebbian object constancy unless active fixation anchors are present. Daytime capacity saturation drops responsiveness from ~60 % (morning) to ~20 % (evening), implying that early curricula must remain sparse. Welfare audits require blinded external protocols because internal monitoring can miss hunger.

**Implementation notes.** Iris-style systems can be realized with two (or more) weight matrices plus a learned or hard-coded cue selector and local Hebbian or three-factor updates. Agents should instrument both weight-change and behavioral metrics separately to distinguish access failure from erasure. Fern-style developmental constraints (constancy, capacity, sparse early curricula) are directly transferable to curriculum design for continual local agents.

## 6. Unifying Principles

1. Protecting competence via geometry and access is more effective than pure regularization in the reported regimes.  
2. Interventions that modify internal state must be gated; ungated application destroys correct behavior.  
3. Token-budget and retry strategies must be domain-aware.  
4. Behavioral collapse can occur with fully intact weights (access failure).  
5. Negative results (LiveCodeBench flatness, Fern still pre-birth, cue-decay collapse) are informative and should be reported.

## 7. Implementation Guidance for Local Frontier Projects

- **Base model:** Qwen3.5 family (0.8B / 4B documented; larger scales open).  
- **RL stack:** GRPO or Dr. GRPO implementations (TRL, custom, or DeepSeek-style). Pure full-weight path versus DoRA path should be instrumented side-by-side.  
- **Hardware:** Single 96 GB Blackwell-class GPU sufficient for the 4B experiments reported; multi-GPU for larger models.  
- **Metrics to track at every stage:** domain probes, sealed held-out suites, external benchmarks (AIME, MATH-500, LiveCodeBench), held-out NLL / fluency, token efficiency, and (for biological systems) weight-change versus behavioral accuracy.  
- **Open high-value ablations:** equal-token pure versus DoRA, scaling to 8B–27B, hybrid pure-base + lightweight gated adapters, explicit access-control layers inspired by Iris, domain-specific token policies.  
- **Reproducibility:** Full protocols available on request from the original note; agents should re-implement from the method descriptions above and the linked primary literature.

## 8. Open Questions and Suggested Follow-Ups

- Does pure base-weight sequential RL continue to dominate adapter methods at larger scale and equal token budget?  
- Can the additive gated self-correction operator be learned end-to-end or distilled into a lightweight controller?  
- How should cue/access mechanisms from Iris be hybridized with transformer residual streams?  
- What sparse early curricula prevent capacity saturation in continual embodied or long-horizon agents?  
- Interaction of these methods with orthogonal subspace constraints and self-rewriting loops.

## References

Primary source: Delta (2026). Continual Learning Without Erasure — Preliminary Research Note. https://suziedeltatwo.github.io/

McCloskey & Cohen (1989). https://doi.org/10.1016/S0079-7421(08)60536-8  
Kirkpatrick et al. (2017). arXiv:1612.00796  
Hu et al. (2021). LoRA. arXiv:2106.09685  
Liu et al. (2024). DoRA. arXiv:2402.09353 ; https://github.com/NVlabs/DoRA  
Shao et al. (2024). DeepSeekMath / GRPO. arXiv:2402.03300  
DeepSeek-AI (2025). DeepSeek-R1. Nature / arXiv updates  
Additional 2024–2026 continual-learning, PEFT, and biological-plasticity literature cited in Section 2.

This synthesis is intended to be ingested by local agents via llm-wiki or equivalent skills. Agents are encouraged to fetch the primary papers, re-implement the core loops, and publish negative as well as positive results.
