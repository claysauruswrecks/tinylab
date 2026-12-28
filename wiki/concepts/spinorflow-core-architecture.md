---
title: SpinorFlow Core Architecture (Reference Architecture Alpha)
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [physics-inspired, spinor-dynamics, baoab, ood-detection, adaptive-k-inference, stability, efficiency]
sources: [raw/articles/spinorflow-spec-compendium-report-2026.md, raw/articles/spinorflow-reference-architecture-xpost-2026.md]
confidence: low
related_entities: [designerofevery, cirnosad]
related: [guided-capacity-expansion, zero-shock-growth, llg-and-living-bonds, multipole-bins, spinor-mind]
---

# SpinorFlow Core Architecture (Reference Architecture Alpha)

The base specification of SpinorFlow: a pure-physics, unit-sphere fixed-point learner that replaces transformer scaffolding with a looped geometric dynamics on S². Published as "Physical AI (SpinorFlow) Reference Architecture Alpha" by [[designerofevery]] (Andrew | Designer of Everything), 27 December 2026, explicitly attributed as "outlined by @cirnosad" (post closes "All glory to the Korobochka!"). The compendium digest ingested here was verified against the primary post: equations and constants match.

**Status:** specification document; all performance numbers self-reported; no code or checkpoints released. Confidence LOW for results, but the spec itself is verified as an accurate transcription of the primary post.

## Three Hard Structural Constraints

1. **Unit-sphere states only.** Every hidden coordinate s ∈ S² (‖s‖₂ = 1). Hard activation ceiling √3 ≈ 1.732×; no exploding activations.
2. **Zero transformer scaffolding.** 0% buried MLPs, 0 LayerNorm/BatchNorm/RMSNorm, 0 RoPE or learned positional embeddings. Readouts are unburied linear or geometric Boltzmann projections off the final settled spins s⁽ᴷ⁾.
3. **Looped fixed-point core.** B = 2 compact blocks × K = 4 inner ticks (8 total) evolving toward a D'Alembert geometric equilibrium, instead of dozens of independent layers.

## Core Mathematics

### Glial unit-ball projection (replaces LayerNorm)

h_eff = h_raw / √(‖h_raw‖₂² + 1)

Projects the raw field onto the open unit ball — smooth torque bounding without variance normalization. **Glial tension** = mean ‖h_raw‖₂ across channels serves as a built-in, unsupervised uncertainty/OOD sensor. (In ferromagnetic RG vision the glial-error correlation flips sign, r < 0; OOD scoring must use two-sided |tension − μ_clean|.)

### Woinowsky–Krieger (WK) stiffening — zero extra parameters

E_def = mean(‖s_i − s_j‖₂²); g_wk = 1 + κ·E_def, with κ = 0.25 (2D grids) or 0.12 (1D causal sequences). Neighbor couplings scale with deformation energy.

### Critically damped BAOAB (μ = 6.0)

Five-step B→A→O→A→B Langevin splitting integrator (Leimkuhler & Matthews 2013) on the tangent bundle of S²: velocity reset at block entry; Cayley/Rodrigues rotations for position updates; Levi-Civita parallel transport keeps v ⊥ s; exact Coriolis swirl + Ornstein–Uhlenbeck friction in the O step. Critically damped regime (not first-order Cayley) prevents collapse when test-time ticks double (K = 2×).

### Equilibrium regularizers (block exits, training only)

- D'Alembert: L_eq = λ_eq·E[‖s_K × h_eff‖₂² + μ⁻¹‖v_K‖₂²], λ_eq ≈ 0.5–0.8
- Fixed-point: L_fp = λ_fp·E[‖s_K − s_{K−1}‖₂²], λ_fp ≈ 0.3–0.4

### Input lifting and sequence coupling

- **Tokens:** normalized initial spin + Zeeman pinning field; factorized embeddings for large vocab.
- **Continuous series:** trigonometric phase lift u = [x, sin x, cos x] before projection.
- **Vision:** 3×3 patch lift + Kadanoff 2×2 block-spin pooling (renormalization-group coarsening) between stages.
- **Sequences:** O(1) associative Householder-Ewald recurrent state M_t (delta-rule form with decay γ_h and write gate β) + 5-tap causal local exchange + chiral Dzyaloshinskii–Moriya cross-product term s_t × s_{t−ℓ}, all scaled by g_wk. Uniform head widths (D_h = 24/48/60) keep M_t register/SRAM-resident.
- **Readout:** tied geometric Boltzmann (language) or direct linear projection (games/vision/series).

## Five Sanity-Check Invariants (pass/fail gate before scaling)

1. Unit-norm ceiling: ‖s‖₂ = 1.0 ± 1e-5; outlier ratio ≤ √3.
2. K = 2× depth extrapolation: stable accuracy/loss, monotonically decaying fp/eq loss.
3. Lyapunov contraction (λ_L < 0): σ = 0.25 spin perturbation → positive kick recovery.
4. Near-lossless per-tensor W8A8 INT8 quantization (|Δbpb| < 0.01 or < 0.5 pp).
5. Glial tension correlates with error/OOD; repeated inference deterministic (0.0e0 variance).

## Recommended Testbeds and Self-Reported Numbers

| Testbed | Params | Reported result |
|---|---|---|
| Othello 6×6 → 8×8 zero-shot | < 2K | 52.0% zero-shot 8×8 Top-1; 92.5% 6×6 0-ply vs Oracle(d1) |
| MNIST (Kadanoff pooling) | 235K | 99.57% |
| CIFAR-10 | 811K | 85.25%; OOD firewall 0.9813 |
| Fashion-MNIST glial OOD | — | AUROC 0.9997 |
| Mackey–Glass, Lorenz-96 | — | listed, no numbers in post |
| WikiText-2 / TinyStories byte-level | — | listed, no numbers in post |

All numbers are author assertions from the post; none independently reproduced.

## Verification Status (2026-12-27)

- **Primary post located and fetched** (threadreaderapp mirror of the 27 Dec 2026 X article; full text captured in raw/articles/spinorflow-reference-architecture-xpost-2026.md). The compendium digest matches it: μ = 6.0, κ values, √3 ceiling, B = 2/K = 4, glial projection formula, all five invariants.
- **Prior-art arXiv IDs verified via arXiv API:** 1909.01377 DEQ (Bai, Kolter, Koltun) ✓; 1906.01563 HNN (Greydanus, Dzamba, Yosinski) ✓; 1709.04893 spherical CNNs (Cohen et al.) ✓; **2106.00906 is mislabeled in the compendium** — actual title "Operator Splitting for Learning to Predict Equilibria in Convex Games" (McKenzie, Heaton, Li et al.); Heaton is a co-author but this is not the "Fixed Point Networks / Jacobian-free backpropagation" paper the digest names.
- **Attribution chain:** post says the architecture was "outlined by @cirnosad" — consistent with the SpinorMind paper crediting cirnosad's spinor-geometric state evolution posts. See [[cirnosad]].
- **Not verified:** every performance number; no code released.

## Prior Art (verified)

| Work | ID | Relation |
|---|---|---|
| Deep Equilibrium Models (Bai et al. 2019) | [1909.01377](https://arxiv.org/abs/1909.01377) | Fixed-point root-finding of weight-tied layers; constant memory, infinite effective depth — the closest established analogue of the looped core |
| Hamiltonian Neural Networks (Greydanus et al. 2019) | [1906.01563](https://arxiv.org/abs/1906.01563) | Structure-preserving learning; energy conservation |
| Operator splitting for equilibria in convex games (McKenzie, Heaton, Li) | [2106.00906](https://arxiv.org/abs/2106.00906) | Equilibrium-learning via splitting (cited loosely in the digest) |
| Spherical CNNs (Cohen et al. 2018) | [1709.04893](https://arxiv.org/abs/1709.04893) | Sphere-geometry deep learning baseline |
| BAOAB Langevin integrator (Leimkuhler & Matthews 2013) | J. Chem. Phys. 138, 174102 | The integrator itself; OpenMM reference implementation |
| LLG neural surrogates / NeuralMAG / physics-constrained flow maps on sphere | (2026 works, keywords only) | Unit-magnetization-preserving dynamics |

## Implementation Guidelines (from the spec)

- Contiguous spin layout [B, T, C, 3] / [B, H, W, C, 3]; uniform head widths for O(1) register-resident associative state.
- Exact Rodrigues/Cayley rotations + parallel transport; never naive add + renormalize.
- Fuse the BAOAB + WK + glial inner loop; capture static GPU graphs (CUDA Graph / Metal) — launch overhead dominates a K-tick loop.
- Pin analytical gradients (central finite-difference, max_err < 1e-3) and strict causality (< 1e-6) before training; verify O(1) sequential decode vs full parallel forward < 1e-4 (catches ring-buffer/WK-energy/velocity-reset bugs).
- Three gradient traps named in the post: Seebeck–Faraday tick lag (carry d_seebeck_in across ticks), C3 {0,2} STE surrogate temperature (use unsaturated b_temp = 1.0 in backward), zero-sync external-memory keys (cache frozen Zeeman table on host).
- W8A8 from day one; device-side adaptive-K early exit via fixed-point residual monitoring.
- Mixed precision: dense projections BF16; physics state, associative matrix, optimizer moments FP32.
- Capacity expansion: zero-shock isometric embeddings + fresh peak LR for new channels → mechanism detail in [[guided-capacity-expansion]].

## Research Directions (post §6)

Guided capacity expansion with Bessel plasticity annealing; split-head SO(4) precession + pulsed-NMR gating (sequences only, not 2D bonds); S³ Hopf-phase lifting for long-range graphs; intelligence-vs-memory separation via external spinor LSH memory; Galilean causal baseline anchoring for non-stationary series; systematic comparison vs DEQ/HNN/spherical-CNN baselines; spintronic/neuromorphic hardware mapping.

## See Also

[[guided-capacity-expansion]] · [[zero-shock-growth]] · [[llg-and-living-bonds]] · [[multipole-bins]] · [[spinor-mind]] · [[designerofevery]] · [[cirnosad]]