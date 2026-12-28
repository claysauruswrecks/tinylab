---
title: LiFT — Loop Flow Transformers
created: 2026-10-13
updated: 2026-12-27
type: concept
tags: [looped-transformer, flow-matching, diffusion-transformer, recurrent-depth, trajectory-supervision, depth-extrapolation, test-time-compute, image-generation]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [looped-transformer, recurrent-depth, sandwich-looping, deeploop, looped-diffusion-transformer, elastic-looped-transformers, flow-matching, diffusion-transformer, test-time-compute, depth-generalization, universal-transformer, deep-supervision, rectified-flow]
state: current
---
---

# LiFT — Loop Flow Transformers

## Definition

LiFT (Loop Flow Transformers) partitions a Diffusion Transformer into a fixed prelude, a shared recurrent core, and a coda. Each loop is supervised on a depth-indexed point along the straight path from the model's own initial velocity estimate to the conditional flow-matching target. Training with as few as 2 loops improves when unrolled to 8–16 loops at inference.

Slogan: **"Loop in depth, flow in time."** Recurrent depth becomes a second inference-time knob that can be increased after training without early-exit heads or retraining.

**Status (added 2026-12-27):** Preprint (arXiv:2610.05538v1, submitted 4 Oct 2026). **Not peer-reviewed.** Single-run results on class-conditional ImageNet-256 only. Suitable as a starting point for frontier efficiency / test-time compute scaling experiments, not as a drop-in SOTA recipe.

**Authors (added 2026-12-27):** Derakhshani & Curvo (equal co-authorship); supervision: Burghouts, van de Meent, Snoek (equal). VISLab / AMLab, University of Amsterdam; TNO Intelligent Imaging.

**Links (added 2026-12-27):** [alphaXiv](https://www.alphaxiv.org/abs/2610.05538) · [HF Papers](https://huggingface.co/papers/2610.05538) · Author thread: Pedro Curvo on X, search "LiFT: Loop Flow Transformers" (Oct 2026).

## Core mechanism

### Architecture partition
- **Prelude P_θ:** embedding + first 4 unique blocks. Produces h₀ once per evaluation.
- **Core R_θ:** L_R shared blocks, applied K times. Depth-conditioned via e_s(s_k).
- **Coda D_θ:** linear readout head. No state update.

Recurrence with **prelude reinjection**:

h₀ = P_θ(x_t, c)
h_k = R_θ(RMSNorm(h_{k-1}) + h₀, c + e_s(s_k))

The boundary op is RMSNorm of the previous core state plus **reinjection of the prelude state h₀** (residual skip around the loop). This reinjection is critical — missing it is a common failure mode in looped transformers.

### Trajectory supervision (the contribution)

Instead of asking every loop for the final target u*, define a stop-gradient anchor b = sg(u₀) and a straight path:

ū_s = (1-s)b + s u*,  s ∈ [0,1]

Sample K_train - 1 random coordinates from U(0,1), sort, append endpoints. Supervise loop k at s_k:

L_LiFT = E[ (1/(K_train·d)) Σ || u_k - ((1-s_k)b + s_k u*) ||₂² ]

Final loop (s=1) recovers ordinary flow matching. Prelude loss keeps the anchor from drifting (λ = 0.01).

Key design choice: targets are **fractional corrections** (1-s)b + s u*, not full u* at every depth. This distinguishes LiFT from naive deep supervision.

## Reported results (ImageNet-256, no CFG)

- **Depth extrapolation:** LiFT-XL/2-R12 trained at 2 loops: FID 17.07 → 9.31 at 16 loops (8× training depth).
- **Efficiency:** LiFT-L/2 (~270 M, 8 loops, 50 steps, ~28.2 TFLOPs) reaches FID 10.95 vs dense DiT-XL/2 (~675 M, 250 steps, ~59.3 TFLOPs) FID 14.30. ~60% fewer parameters, ~32% fewer training FLOPs, ~52% fewer inference FLOPs.
- **Scale caveat:** at B/2 the dense model remains stronger. Gains appear at L/2 and XL/2.
- **Grid sensitivity:** random grids are more robust than fixed grids at large inference K.
- **Figure 1 (added 2026-12-27):** plots FID vs inference FLOPs for B/2, L/2, XL/2; marker area encodes parameter count, color encodes inference loop count.

## Relation to prior work

### Flow matching backbone

LiFT operates on the [[flow-matching]] framework (Lipman et al., ICLR 2023) with a [[diffusion-transformer|DiT]] backbone (Peebles & Xie, ICCV 2023). The velocity-field objective L_FM(θ) = E[||v_θ(x,t) - u*||²] is standard; LiFT changes what happens inside each velocity network call. Flow matching is closely related to rectified flow (iterative trajectory straightening); stochastic interpolants is a related general transport framework.

### Looping strategies compared

|| Method | Supervision | Teacher | Depth extrapolation |
||--------|-------------|---------|---------------------|
|| **LiFT** | Fractional path (1-s)b + s u* | None (self-anchor) | Yes (2→16 loops) |
|| **ELT** (Goyal et al.) | Full target via intra-loop self-distillation (ILSD) | Detached full-depth teacher | Limited (image) |
|| **Looped-DiT** (Chng et al.) | Full u* at every depth | None | Limited (spatial detail erodes) |
|| **Universal Transformer** (Dehghani et al.) | Full target | None | Yes (algorithmic tasks) |

LiFT positions itself between ELT (no teacher-student distillation, continuous depth coordinate) and Looped-DiT (fractional targets, not full u*). Looped-DiT code: https://github.com/OpenSenseNova/Looped-DiT (linked from the arXiv HTML; arXiv:2609.40305).

**Name-collision caveat (added 2026-12-27):** LiFT's related-work text also discusses a "LoopDiT" (Chai, 2026) — text-to-image looping with prelude/core/coda and MeanFlow final loss, claiming a 260M looped model beats a ~6.5× larger model at ~4.9× lower inference compute. Treat that citation as a **distinct or overlapping system**; verify the PDF bibliography before equating the two.

### Deep supervision variants

Naive deep supervision asks every loop to predict the same target u*, which works but degrades past training depth. Iterative supervision supervises every loop step but with identical targets. LiFT's trajectory supervision is a third option: each loop gets a different fractional target (1-s)b + s u*, enabling depth generalization without a teacher.

### Relation to language looped transformers

LiFT shares the prelude/core/coda partition pattern with [[looped-transformer]] and [[recurrent-depth]] work in language models. The key difference: language looped transformers typically supervise every loop on the same target (the next token or full sequence). LiFT supervises each loop on a **different point along a chord** from the prelude prediction to the final target, enabling depth extrapolation without early-exit heads.

This is analogous to [[iterative-supervision]] (supervise every loop step, not just final output) but with a structured target progression rather than identical targets at each step.

**Rule of thumb (added 2026-12-27):** LiFT cites recent language looped-transformer scaling work (Geiping et al. 2025; SMELT compute-matched MoE looped transformers, arXiv:2609.01343) for the empirical rule that **shared recurrence is worth on the order of half a unique block** under iso-depth comparisons.

## Limitations

- Only class-conditional ImageNet 256, no CFG, one run per config, analytical FLOPs only.
- B/2 dense baseline still wins; method is scale-dependent.
- Sequential recurrence may lose wall-clock even when FLOPs drop.
- Unspecified behavior under CFG, text tokens, video, higher resolution, or few-step distillation.
- Inference grid is prescribed (uniform). No learned halting or adaptive allocation.
- **No public training code as of 8 Oct 2026** (added 2026-12-27).
- Validate any numerical claim against a **matched dense DiT** before attributing gains to the trajectory loss (added 2026-12-27).

## One-sentence summary

LiFT trains a looped DiT with trajectory supervision (fractional targets along a chord from the model's own prelude prediction to the flow-matching target), enabling depth extrapolation from 2 to 16 loops and beating a 2.5× larger dense DiT on ImageNet-256 with ~60% fewer parameters and ~50% fewer inference FLOPs.
