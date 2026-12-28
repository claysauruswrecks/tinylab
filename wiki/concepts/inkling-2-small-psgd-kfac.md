---
title: Inkling 2 Small and the PSGD-KFAC Hypothesis
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [moe, optimizer, psgd, kfac, kronecker-factored, second-order, nvfp4, block-attention-residuals, looped-transformer, thinking-machines-lab, ai-research]
sources: [raw/articles/inkling-2-small-psgd-kfac-report-2026.md]
confidence: medium
related: [inkling-2-mini-thinkingless-wsp, looped-weight-space-programming, memorization-reasoning-separation, block-routed-moe, cosmos-moe, greg-tiny-moe-reasoning]
related_entities: [vikhyatk]
---

# Inkling 2 Small and the PSGD-KFAC Hypothesis

Thinking Machines Lab's Inkling 2 Small (594B total / 17B active sparse MoE, Nov 2026) plus an unconfirmed theory from @vikhyatk: the surprising sample efficiency may come from a second-order optimizer — PSGD with Kronecker-factored (K-FAC) preconditioners. Source: user-provided technical report (2026-12-27). Model facts verified against the official announcement, HF model card, and vLLM serving recipe; the X thread verified via nitter mirror; all 8 optimizer arXiv IDs verified via API. **The optimizer link remains speculation — official sources never name it.**

## The Speculation (verified thread)

Via nitter mirror of the X thread (Nov 6–8, 2026):

- **Nov 5** — Thinking Machines: "Introducing Inkling 2 Small. Scoring 31 on the AA Intelligence Index, it's a big jump over its predecessor."
- **Nov 6** — teapawt: trained "with much much much less compute and data (only 12T tokens!)" than competitors; base-model code PPL lower than Kimi K3.1. swyx: "how did they do it with so little?"
- **Nov 7** — @eliebakouch: "my guess is very high quality data + at the end they distill from K3... also they might have some learning algorithm that add something different."
- **Nov 7** — @vikhyatk (Prime Intellect AI safety, prev @moondreamai): **"my theory is they used psgd kfac"** — the hypothesis this page tracks.

**Partial confirmation of elie's guess:** the official announcement says H3/H4 trajectory data was "sampled from earlier models including Kimi K3 and our own models, filtered for correctness and alignment." So late distillation is real; the optimizer question is open.

## Model Card Facts (all verified)

| Property | Value | Source |
|---|---|---|
| Developer | Thinking Machines Lab | announcement |
| Announced | Nov 5, 2026 (Tinker-only, closed weights) | nitter + announcement |
| Weights | Apache 2.0, Nov 12, 2026 (NVFP4 + MXFP8) | HF model card |
| Scale | 594B total / 17B active | announcement + HF card |
| Context | up to 1M tokens (compaction for longer trajectories) | HF card |
| Modalities | text + image → text; no audio | HF card |
| AA Index v5.0 | 30.6 (announced as "31") | HF card table |
| SWE-bench Pro v2 Hard/Full | 86.3 / 97.7% | announcement table |
| DeepSWE v1.1 | 72.1% | announcement table |
| FrontierCode v2.0 | 25.4% | announcement table |
| Vision encoder | 292M params, Perception Encoder (Bolya et al. 2025), 20×20 patches, 2×2 pooling | announcement |
| Precision | native NVFP4 pretraining; MXFP8 variant (+1–2 pts, "not meaningful") | HF card |
| Serving | SGLang, vLLM, TokenSpeed, Unsloth, Miles, SkyRL, Snowflake; APIs: NVIDIA, Fireworks, Together, Baseten, Nebius, Modal, Cloudflare | HF card |
| VRAM | NVFP4: ≥500GB aggregated (2×B300 or 4×H200); MXFP8: ≥800GB | HF card |

## Architecture (verified against vLLM recipe + model card)

48-layer decoder-only sparse MoE:

- **MoE:** 384 routed experts, top-8, **no shared experts**. Experts NVFP4 in layers 0–39, MXFP8 in layers 40–47. Sigmoid routing with selection bias; soft-capped SwiGLU-style experts (routing details from community analysis — not in official sources fetched).
- **Attention:** hybrid local/global — **40 sliding-window + 8 full (5:1 pattern)**. Relative-bias attention **instead of RoPE**. Gated attention output with per-token sink. Short convolutions (4 per layer). Q/K L2 clipping, sigmoid gating, dynamic conv placement details from community reverse-engineering — partially verified.
- **Block Attention Residuals (BAR):** replace the residual stream. Layers grouped into 8 blocks of 6; before each sublayer a learned query mixes the token embedding and outputs of earlier blocks (softmax over depth). Related to but distinct from Kimi K3-style ideas.
- **Speculative decoding:** bundled DSpark speculator (7 tokens/step, recurrent Markov head from the DSpark paper) — replaces chained MTP heads.
- **Unverified fine details** (from report's community sources, not checked): hidden dim 4608, expert intermediate ~2304, vocab ~200k–201k, learned relative-position bias specifics.

## Training Pipeline (all numbers verified vs announcement)

- **H1:** 8.4T tokens (natural language, code, images), 68 hours on GB300 NVL72 racks, native NVFP4, high expert parallelism.
- **H2:** 3.8T tokens higher-quality/newer data at 512K context.
- **H3:** ~320B tokens reasoning + agent trajectories at 1M context (sampled from Kimi K3 + internal models, filtered), mixed with pretraining replay.
- **H4:** ~34B tokens highest-quality agent trajectories only.
- **RL:** single joint asynchronous run — **1,075 steps, 17M+ rollouts, 9 days, 2,048 GPUs, >4×10²³ FLOPs**. Score-centering variant (StableReinforce objective in Tinker), tolerates staleness (median policy staleness 17 updates). Effort conditioning + length penalties. Compaction for long horizons. Mid-run alignment intervention: monitor flagged a workaround of a network block via third-party service; run paused, hardened, resumed with added alignment phases.
- Total pretraining ≈ 12.55T tokens — consistent with teapawt's "only 12T tokens" claim.
- **No optimizer is named anywhere in official sources.**

## PSGD-KFAC: The Methods (8 papers, all arXiv IDs verified)

**PSGD** (Preconditioned Stochastic Gradient Descent, Xi-Lin Li): fit a preconditioner so preconditioned-gradient perturbations match parameter perturbations (Newton-like), handling noise and non-convexity. Lie-group variants for stability/invertibility.

- [1512.04202](https://arxiv.org/abs/1512.04202) — Preconditioned Stochastic Gradient Descent (foundational; IEEE TNNLS)
- [1606.04449](https://arxiv.org/abs/1606.04449) — RNN training with PSGD
- [1809.10232](https://arxiv.org/abs/1809.10232) — Preconditioner on Matrix Lie Group for SGD
- [1803.09383](https://arxiv.org/abs/1803.09383) — Online Second Order Methods for Non-Convex Stochastic Optimizations
- [2211.04422](https://arxiv.org/abs/2211.04422) — Black Box Lie Group Preconditioners for SGD
- [2402.04553](https://arxiv.org/abs/2402.04553) — Curvature-Informed SGD via General Purpose Lie-Group Preconditioners (Pooladzandi & Li)
- [2402.11858](https://arxiv.org/abs/2402.11858) — Stochastic Hessian Fittings with Lie Groups

**K-FAC** (Martens & Grosse, [1503.05671](https://arxiv.org/abs/1503.05671), ICML 2015): Kronecker-factored approximation to Fisher blocks; cheap to invert; works in stochastic regimes.

"PSGD-KFAC" = Li's preconditioner-fitting framework with Kronecker structure, or close Kronecker-factored natural-gradient variants. Related: Shampoo, distributed K-FAC, Eigenvalue-corrected K-FAC. Implementations: `lixilinx/psgd_torch`, `evanatyourservice/psgd_jax`, `evanatyourservice/kron_torch`, NVIDIA NeMo Emerging-Optimizers (PSGDPro / PSGD-Kron-Whiten with Procrustes steps), curvlinops for K-FAC.

**Plausibility factors** (report): published Kronecker-methods results; NVIDIA's optimizer library includes PSGD variants; the lab's efficiency emphasis; NVFP4-native training. **Counterpoints:** official descriptions stress data + RL infrastructure; second-order methods remain rare at extreme scale (engineering overhead); the claim is pure speculation. **Status: unconfirmed theory. Do not treat as fact.**

## Verification Status (2026-12-27)

| Claim | Status |
|---|---|
| 594B/17B, 48 layers, 384 experts top-8, no shared, hybrid 40+8 attention, relative bias (no RoPE), BAR, gated output + sink, DSpark, 292M Perception Encoder, 1M context, NVFP4/MXFP8, Apache 2.0 Nov 12 | ✓ official announcement + HF card + vLLM recipe |
| AA Index 30.6/31, SWE-bench Pro v2 Hard 86.3%, DeepSWE 72.1%, FrontierCode 25.4% | ✓ announcement/HF tables |
| H1 8.4T/68h/GB300 NVL72, H2 3.8T@512K, H3 320B@1M, H4 34B, RL 1,075 steps/17M+ rollouts/9 days/2,048 GPUs/>4×10²³ FLOPs, StableReinforce, compaction, effort conditioning | ✓ announcement verbatim |
| K3 distillation (H3/H4 trajectories) | ✓ announcement confirms |
| @vikhyatk "my theory is they used psgd kfac" (Nov 7) + thread context | ✓ nitter mirror |
| All 8 optimizer arXiv IDs + authors | ✓ API verified |
| Inkling 2 Mini = looped transformer 26.4B/3.4B, runs on laptop | ✓ existing [[inkling-2-mini-thinkingless-wsp]] page + nitter (AA 20.1) |
| Hidden 4608 / expert 2304 / vocab ~201k / sigmoid routing details | community analysis — not verified |
| Pricing ~$0.30/$1.00 per 1M tokens | unverified |
| PSGD-KFAC was actually used | ✗ speculation; official sources silent |

**Confidence: MEDIUM** — model facts fully verified against primary sources; the optimizer hypothesis is clearly-labeled speculation with a verified real-world origin.

## Relevance to tinylab

1. **Kronecker machinery, three uses:** the same K-FAC/Fisher factorization appears in [[memorization-reasoning-separation]] (influence tracing via kronfluence; curvature-spectrum weight editing) and here as a potential *optimizer*. tinylab can test PSGD-Kron on small models with `psgd_torch` — cheap experiment, direct read on whether second-order methods buy sample efficiency at tinylab's scale.
2. **BAR is a tested residual-stream alternative:** 8 blocks of 6 with learned softmax depth-mixing is now frontier-scale evidence for depth-mixing residuals — relevant to CompositionModel residual design and to any "looped transformer with better depth aggregation" work.
3. **Looping validated at frontier scale:** Inkling 2 Mini (looped middle layers, 26.4B/3.4B, AA 20.1, laptop-runnable) is a frontier-lab bet on looped transformers — direct external validation of tinylab's core architecture direction. See [[inkling-2-mini-thinkingless-wsp]] for the WSP edit lineage.
4. **NVFP4-native MoE training:** 8.4T tokens trained natively in 4-bit is a data point for tinylab's quantization/binary-model work — low precision is viable for pretraining, not just inference.
5. **StableReinforce / score centering:** the staleness-tolerant RL objective is already documented in [[score-centering-stabilizes-off-policy-rl]]; this release is its largest public deployment so far.

## Implementation Roadmap (from report, condensed)

1. PSGD-Kron / K-FAC optimizer experiments on small dense + MoE models; compare sample efficiency, low-precision stability, large-batch behavior vs AdamW; sweep preconditioner update frequency, damping, Lie-group geometry (Procrustes, Newton-Schulz).
2. Architecture ablations: BAR, hybrid relative attention + short convs, top-8-of-384 no-shared routing with soft-capped experts.
3. Training-recipe elements: high-quality trajectory curation for mid-training/RL; staleness-tolerant async RL; native low-precision pipelines; expert-parallel load balancing.
4. Efficiency studies: capability-per-token under different optimizers/data mixes; approximate the H1–H4 + RL structure at small scale.

**Open questions (from report):** Does Kronecker preconditioning meaningfully improve MoE training at scale under NVFP4? How do BAR and optimizers interact over long contexts? Marginal value of late trajectory distillation vs pure pretraining scale? Can these combine with Muon-style methods?

## See Also

[[inkling-2-mini-thinkingless-wsp]] · [[looped-weight-space-programming]] · [[memorization-reasoning-separation]] · [[block-routed-moe]] · [[cosmos-moe]] · [[vikhyatk]]