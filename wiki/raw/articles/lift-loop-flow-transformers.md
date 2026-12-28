---
title: LiFT — Loop Flow Transformers
created: 2026-10-13
updated: 2026-12-27
type: raw article
tags: [looped-transformer, flow-matching, diffusion-transformer, recurrent-depth, trajectory-supervision, depth-extrapolation, test-time-compute, image-generation]
sources: [https://arxiv.org/abs/2610.05538]
confidence: medium
sha256: 94168f4f0d0ea6e431005f7e5e7e5c5fe488d040515c02c0da98308191d4a023
ingested: 2026-10-12
---

# LiFT — Loop Flow Transformers

**Paper:** Derakhshani, Curvo, Burghouts, van de Meent, Snoek. "LiFT: Loop Flow Transformers." arXiv:2610.05538, submitted 4 Oct 2026.
**Affiliation:** VISLab / AMLab, University of Amsterdam; TNO Intelligent Imaging.
**Canonical sources:**
- Abstract: https://arxiv.org/abs/2610.05538
- PDF: https://arxiv.org/pdf/2610.05538
- HTML: https://arxiv.org/html/2610.05538
- DOI: https://doi.org/10.48550/arXiv.2610.05538

## One-line claim

Partition a DiT into a fixed prelude, a shared recurrent core, and a coda; supervise every loop on a depth-indexed point along the straight path from the model's own initial velocity estimate to the conditional flow-matching target. A checkpoint trained with as few as 2 loops improves when unrolled to 8–16 loops at inference, beating a larger dense DiT on ImageNet-256 with substantially fewer parameters and inference FLOPs.

## Problem framing

Generative flow / diffusion models have two independent compute axes:
1. **Generative time (t):** number of ODE/SDE integration steps T.
2. **Network depth:** unique or executed transformer blocks per evaluation.

Dense DiTs scale depth by adding parameters (Peebles & Xie, ICCV 2023). Naive weight-shared looping often hurts quality when inference depth exceeds training depth (documented for ELT and Looped-DiT).

LiFT's slogan: **"Loop in depth, flow in time."** Recurrent depth becomes a second inference-time knob that can be increased after training without early-exit heads or retraining.

## Prerequisites

### Conditional flow matching (rectified-flow special case)
Lipman et al., ICLR 2023 (arXiv:2210.02747); Liu et al. rectified flow (arXiv:2209.03003); Albergo & Vanden-Eijnden stochastic interpolants (arXiv:2303.08797).

Independent draws x₀ ~ N(0,I), x₁ ~ p_data, t ~ U(0,1):

x_t = (1-t)x₀ + t x₁,  u* = x₁ - x₀

Standard objective:

L_FM(θ) = E[ (1/d) || v_θ(x_t, t) - u* ||₂² ]

Euler integration uses T calls to the velocity network. LiFT changes what happens inside each call.

### DiT backbone
Peebles & Xie 2023 (arXiv:2212.09748). Operate on SD-VAE latents (Rombach et al., arXiv:2112.10752), patch size 2, class conditioning via adaLN-Zero.

| Config | Executed blocks (dense) | Approx. params |
|--------|-------------------------|----------------|
| DiT-B/2 | 12 | ~130 M |
| DiT-L/2 | 24 | ~458 M |
| DiT-XL/2 | 28 | ~675 M |

LiFT reuses the same block design but shares the core.

## Architecture

### Partition
- **Prelude P_θ:** embedding + first L_P=4 unique blocks. Produces h₀ once per evaluation.
- **Core R_θ:** L_R shared blocks, applied K times. Depth-conditioned.
- **Coda D_θ:** linear (or light) prediction head, L_D=0 transformer blocks. Readout only.

Recurrence:

h₀ = P_θ(x_t, c)
h_k = R_θ(RMSNorm(h_{k-1}) + h₀, c + e_s(s_k))
u_k = D_θ(h_k, c)

for k=1,...,K. Conditioning c = e_t(t) + e_y(y). e_s(s_k) is a depth embedding added to the condition. Boundary op is RMSNorm of previous core state plus **reinjection of the prelude state h₀** (residual skip around the loop).

Parameter naming: LiFT-L/2-R10 means L-scale width, core of 10 blocks, trained so that executed depth during training matches a dense counterpart when multiplied by K_train.

Reported sizes:
- LiFT-B/2-R1: ~57 M
- LiFT-B/2-R4: ~89 M
- LiFT-L/2-R5: ~176 M
- LiFT-L/2-R10: ~270 M
- LiFT-XL/2-R8: ~294 M
- LiFT-XL/2-R12: ~390 M

## Trajectory supervision (the contribution)

Do **not** ask every loop for the final u*. Define a stop-gradient anchor b = sg(u₀) and a straight path in velocity space:

ū_s = (1-s)b + s u*,  s ∈ [0,1]

Sample a random grid: draw K_train - 1 coordinates from U(0,1), sort, and append endpoints so s₀=0 < s₁ < ... < s_{K_train}=1. Supervise loop k only at s_k:

L_LiFT = E[ (1/(K_train·d)) Σ_{k=1}^{K_train} || u_k - ((1-s_k)b + s_k u*) ||₂² ]

Final loop (s=1) recovers ordinary flow matching. Auxiliary prelude loss keeps the anchor from drifting:

L_prelude = E[ (1/d) || u₀ - u* ||₂² ]
L_train = L_LiFT + λ·L_prelude,  λ = 0.01

Ablation:
- λ=0: anchor RMS grows (~3.4 vs ~0.93), hurts targets
- λ=0.01: sufficient
- Larger λ: no further improvement
- Random grids are more robust than fixed grids at large inference K (fixed-grid FID degrades sharply past training depth; random-grid degrades mildly)

## Inference

No architectural change. Choose K_inf (can be >> K_train) and a uniform depth grid s_k = k/K_inf (endpoints included so the last readout is at s=1). Outer sampler remains Euler (or any ODE solver) with T steps.

Best quality at a fixed FLOP budget comes from **balancing** T and K_inf, not maximizing either.

Sketch (per integration step):

```
h0 = Prelude(xt, c)
u0 = Coda(h0, c)          # not used as the sample velocity
h  = h0
for k in 1..K_inf:
    s = k / K_inf
    h  = Core(RMSNorm(h) + h0, c + DepthEmbed(s))
u  = Coda(h, c)           # velocity used by the ODE step
xt = xt + dt * u
```

## Training recipe

- Data: class-conditional ImageNet-1k 256×256, SD-VAE latents 4×32×32 (256 tokens/image)
- Token budget: D = 3.2768×10¹⁰ latent-patch tokens (matched to dense baselines)
- Optimizer: AdamW, lr 10⁻⁴, global batch 256, 500k updates
- K_train ∈ {2, 3, 4} depending on config (XL/2-R12 and several L/2 runs use 2)
- No classifier-free guidance (CFG) in the reported numbers
- Metrics: FID (primary), also sFID / IS; 50k samples

## Reported results

All numbers are the authors' own dense DiT re-runs under the same token budget, **without CFG**. Absolute FID is higher than CFG-tuned public DiT numbers; the comparison is internal.

- **Depth extrapolation:** LiFT-XL/2-R12 trained at 2 loops: FID 17.07 at 2 loops → 9.31 at 16 loops (8× training depth). LiFT-L/2-R10: improves from training-depth FID ~20.3 to 10.95 at 8 loops.
- **Efficiency headline:** LiFT-L/2 (~270 M, 8 loops, 50 steps, ~28.2 TFLOPs/image) reaches FID 10.95 vs dense DiT-XL/2 (~675 M, 250 steps, ~59.3 TFLOPs) FID 14.30. Authors state ~60% fewer parameters, ~32% fewer training FLOPs, ~52% fewer inference FLOPs, and FID 3.34 lower.
- **Scale caveat:** at B/2 the dense model remains stronger. Gains appear at L/2 and XL/2.
- **Compute allocation:** LiFT-L/2-R10 at 25 steps × 4 loops can beat dense L/2 at 50 steps at similar or lower FLOPs.
- **Intermediate predictions:** track the supervised chord (α_k ≈ s_k) with small residuals (order 6–8% of final norm). Final velocity is stable across reasonable grids (cosine similarity >0.999).

## Limitations

- Only class-conditional ImageNet 256, no CFG, one run per config, analytical FLOPs only.
- B/2 dense baseline still wins; method is scale-dependent.
- Inference grid is prescribed (s_k = k/K). No learned halting, no adaptive allocation of loops vs steps.
- Sequential recurrence may lose wall-clock even when FLOPs drop.
- Unspecified behavior under CFG, text tokens, video, higher resolution, or few-step distillation.
- Anchor quality depends on the small prelude loss; implementations that drop sg() or λ will not match the paper.

## Implementation checklist

1. Start from a known-good latent flow-matching DiT. Confirm dense B/2 reproduces a sane FID before touching recurrence.
2. Split blocks: 4 unique prelude, shared core of size L_R, readout head. Keep adaLN / residual gates inside the core.
3. Add a scalar depth embedding e_s(s) summed into the condition vector (same channel as time embedding).
4. Implement the loop boundary exactly: RMSNorm(h_{k-1}) + h₀. Missing the reinjection is a common failure mode.
5. Training loop: sample t, form x_t and u*; run prelude; stop-gradient u₀; sample and sort random s_k; unroll K_train core steps; MSE each u_k to (1-s_k)b + s_k u*; add λ=0.01 prelude loss. Average over loops and dimension.
6. Do **not** backprop through the anchor b.
7. Inference sweep: grid over T ∈ {10, 25, 50, 100, 250} and K_inf ∈ {1, 2, 4, 8, 16, 32}. Log FID and analytical FLOPs. Expect a ridge, not a monotone improvement in both axes.
8. Ablate before claiming the method: (a) λ=0, (b) fixed vs random s-grid, (c) supervise every loop on full u* (naive deep supervision), (d) no h₀ reinjection.
9. Match token budget, latent VAE, patch size, and absence/presence of CFG when comparing to the paper.
10. FLOPs in the paper are analytical. Measure wall-clock, peak memory, and kernel efficiency separately; recurrent steps are sequential and may under-utilize GPUs.

Suggested first reproduction target: LiFT-B/2 or LiFT-L/2-R10, K_train=2, ImageNet-256 latent, 50–100k steps smoke test on FID trend vs K_inf, then full 500k if the trend is positive.

## Extension ideas

- Port the trajectory loss onto an existing Looped-DiT or ELT codebase and ablate fractional targets vs full-target deep supervision vs ILSD.
- Joint sweep of T and K_inf under a hard latency budget (not just FLOPs) on a single GPU.
- Replace the uniform inference grid with a learned or error-based depth schedule while keeping training random on [0,1].
- Apply the same prelude/core/coda + path supervision to video flow models or to the TTS layouts in arXiv:2609.29768.
- Test whether the continuous s coordinate transfers to consistency / mean-flow few-step objectives.

## Prior and related work

### Backbones and objectives
- DiT: Peebles & Xie, ICCV 2023 (arXiv:2212.09748)
- Flow matching: Lipman et al., ICLR 2023 (arXiv:2210.02747)
- Rectified flow: Liu et al. (arXiv:2209.03003)
- Stochastic interpolants: Albergo & Vanden-Eijnden (arXiv:2303.08797)
- Latent diffusion: Rombach et al. (arXiv:2112.10752)

### Looped / recurrent transformers
- Universal Transformers: Dehghani et al. 2019 (arXiv:1807.03819)
- Depth generalization: Schwarzschild et al. 2021 (arXiv:2106.04537)
- Training for longer rollouts: Bansal et al. 2022
- Language looped-transformer scaling: Geiping et al. 2025; SMELT compute-matched MoE looped transformers (arXiv:2609.01343)

### Closest visual generative predecessors
- **ELT: Elastic Looped Transformers** (Goyal, Agrawal et al., arXiv:2604.09168, ECCV 2026): Weight-shared loops + intra-loop self-distillation from a detached full-depth teacher. Any-time inference. Strong parameter reduction (FID 2.0 on ImageNet-256 under iso-inference compute in a MaskGIT setting). On image tasks, quality often worsens past training loop count. LiFT deliberately avoids self-distillation and instead assigns distinct path targets.
- **Looped-DiT** (Chng, Chen et al., arXiv:2609.40305, 30 Sep 2026): Loops shared blocks inside each denoising step for text-to-image. Naive looping fails (spatial detail erodes). Fix: deep supervision on intermediate loops + self-modulating attention. 260M looped model beats a ~6.5× larger model at ~4.9× lower inference compute on T2I benchmarks. Supervision is the flow-matching objective at every depth, not a fractional correction toward u*.
- **DiT-Air** (Chen et al. 2025): Layer sharing inside diffusion transformers, efficiency-oriented, without LiFT's trajectory targets.
- **Depth through recurrence for TTS** (Ai et al., arXiv:2609.29768): Seven reuse layouts at matched executed depth. Order and placement of reuse change WER/similarity differently at 4-step vs 32-step budgets.
- **Thinking with Looped Flows** (arXiv:2609.11801): Recurrence trained with local denoising objectives for reasoning (ARC-AGI), not images.

### How LiFT positions itself
- **Vs ELT:** no teacher-student distillation; continuous depth coordinate; image-domain extrapolation is the headline.
- **Vs Looped-DiT deep supervision:** targets are fractional corrections (1-s)b + s u*, not full u* at every depth; anchor is the model's own prelude prediction.
- **Vs more ODE steps:** at L/2–XL/2, extra loops can be a better use of a fixed inference FLOP budget than extra steps, but the optimum is a balance.

## Minimal citation block

```
Derakhshani, Curvo, Burghouts, van de Meent, Snoek.
LiFT: Loop Flow Transformers. arXiv:2610.05538, 2026.
https://arxiv.org/abs/2610.05538

Peebles & Xie. Scalable Diffusion Models with Transformers. ICCV 2023.
https://arxiv.org/abs/2212.09748

Lipman et al. Flow Matching for Generative Modeling. ICLR 2023.
https://arxiv.org/abs/2210.02747

Goyal, Agrawal et al. ELT: Elastic Looped Transformers for Visual Generation.
arXiv:2604.09168, ECCV 2026. https://arxiv.org/abs/2604.09168

Chng, Chen et al. Looped Diffusion Transformer. arXiv:2609.40305, 2026.
https://arxiv.org/abs/2609.40305
```

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]


---

## Supplement 2026-12-27 — second report attachment (merged)

Source: user-provided LiFT report attachment (sha256 ac27f80563cdb633...). Items below were NOT in the original 2026-10-13 capture; merged into `concepts/lift-loop-flow-transformers.md` the same day.

1. **Status:** Preprint (arXiv:2610.05538v1, submitted 4 Oct 2026). Not peer-reviewed. Single-run results on class-conditional ImageNet-256 only.
2. **Authors:** equal co-authorship Derakhshani & Curvo; equal supervision Burghouts, van de Meent, Snoek. VISLab / AMLab, University of Amsterdam; TNO Intelligent Imaging.
3. **Discussion links:** https://www.alphaxiv.org/abs/2610.05538 · https://huggingface.co/papers/2610.05538 · Author thread: Pedro Curvo on X, search "LiFT: Loop Flow Transformers" (Oct 2026).
4. **LoopDiT (Chai, 2026) disambiguation:** LiFT's related-work text discusses a "LoopDiT" with prelude/core/coda + MeanFlow final loss for T2I (claim: 260M looped beats ~6.5× larger at ~4.9× lower inference compute). Distinct or overlapping system — verify PDF bibliography before equating.
5. **Looped-DiT code:** https://github.com/OpenSenseNova/Looped-DiT (arXiv:2609.40305, Chng, Chen et al., 30 Sep 2026).
6. **Figure 1:** FID vs inference FLOPs for B/2, L/2, XL/2; marker area = parameter count; color = inference loop count.
7. **Iso-depth rule of thumb:** shared recurrence is worth on the order of half a unique block (cited from Geiping et al. 2025; SMELT, arXiv:2609.01343).
8. **No public training code as of 8 Oct 2026.**
9. **Validation note:** validate any numerical claim against a matched dense DiT before attributing gains to the trajectory loss.
10. **Ingestion preference:** HTML at https://arxiv.org/html/2610.05538 for equations/related-work prose; PDF for Figure 1.
