---
title: Guided Capacity Expansion (SpinorFlow AI)
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [physics-inspired, spinor-dynamics, llg-equation, model-growth, capacity-expansion, baoab, spinor-memory, ood-detection, adaptive-k-inference, efficiency, stability]
sources: [raw/articles/guided-capacity-expansion-spinorflow-report-2026.md, raw/articles/guided-capacity-expansion-spinorflow-xpost-2026.md]
confidence: low
related_entities: [designerofevery, spinor-mind, max-roisch]
related: [zero-shock-growth, llg-and-living-bonds, mars-v4-spinor-othello-engine, platonic-manifold, counting-memory]
---

# Guided Capacity Expansion (SpinorFlow AI)

Online model growth for pure-physics spin networks. Instead of guessing model size upfront, the model starts small, monitors internal physical telemetry, and adds channels, heads, or symmetries only when capacity saturates. Growth is zero-shock (output unchanged at the moment of expansion), followed by whole-system recalibration. Pure factual memorization is offloaded to an external memory cartridge instead of growing the core. "Bucket-to-Ocean" is the author's name for the method.

**Author:** [[designerofevery]] (Andrew | Designer of Everything). **Status:** self-reported results on a single RTX 4060 Laptop (8 GB); no code or checkpoints released. Bare-metal Zig 0.17.0 + NVRTC CUDA (SM_89), no PyTorch, zero LayerNorm/RMSNorm, zero RoPE, zero buried MLPs.

## Core Architecture

- Spins live on S² (or S³ after a Hopf lift); every unit is a unit-length spin vector.
- Dynamics: Landau–Lifshitz–Gilbert (LLG) equation with Seebeck–Faraday pulsed-NMR write gates → mechanism background in [[llg-and-living-bonds]].
- Integration: BAOAB splitting integrator for Langevin dynamics (Leimkuhler & Matthews, J. Chem. Phys. 138, 174102, 2013); critically damped variant μ = 6.0.
- Symmetry injection via topological lifts: Hopf lift S² → S³ for non-Abelian group actions (Mini-Go).
- External memory: 1,442-parameter salience + channel-gated W_mem adapter → LSH/.pbkc cartridge. InfoNCE (τ = 0.06) + Wang–Isola cosine alignment (λ = 2.5). 100% needle recall at 8K–64K tokens, 93.8% unseen-paraphrase recall, 0 B core growth. Kin to [[counting-memory]]: keep facts out of the recurrent core.

## Five Expansion Mechanisms

1. **Zero-shock isometric manifold embeddings.** Copy old weights into the old subspace; zero all outgoing couplings from new channels/heads; exact Seebeck–Faraday compensation cancels mean-tension dilution from silent channels; the polar-column extension theorem places every token exactly on the positive pole of S² after embedding expansion. Reported |ΔL₀| < 1e-5 (isometric head-prepend measured 4.77e-7). This is the spin-manifold instantiation of [[zero-shock-growth]].
2. **One-way active channels.** Incoming pathways into new channels initialize at full O(1) amplitude; outgoing pathways stay at zero. Passive init traps new channels in a second-order wake-up saddle (gradients scale O(ε)); the asymmetry breaks the saddle on step 1 with near-zero loss shock.
3. **Whole-system recalibration.** Bessel ρ-melt: old-parameter stiffness melts to K_new = ρ·K_old with ρ = 0.35; new heads start fully plastic (K = 0). Temporary D'Alembert re-equilibration: equilibrium penalty λ_eq = 1.2 for 350–500 steps. Naive freeze of old weights is forbidden (Trap 1).
4. **Symmetry and percolation thresholds.** Inject enough new symmetry heads to cross percolation: +4 Haar SO(4) heads on S₄×Z₂ jumped 12.5% → 100% (L=16/32/64); +2 heads stayed sub-critical (14.55%). Minimum injection mass matters.
5. **Memory-safe execution.** CPU-staged expansion: download state to host RAM, free GPU, allocate wider engine, upload. Peak VRAM 4,165.5 MiB across three live expansions (2.19M → 10.45M) on an 8 GB GPU.

## Growth Triggers and Health Checks

Live triggers (`computeExpansionDiagnostics`): channel saturation ratio ν_b; depth-extrapolation gap K_gap (K=2×/3× vs 1×); non-local capability drop (cap5_long); ferromagnetic magnetization/tension; D'Alembert equilibrium residual (L_eq, fp).

Post-expansion health: zero-shock continuity (|ΔL₀|, unit-sphere norms 1.0 ± 1e-5); fixed-point tightness and K=2×/3× stability; kick recovery % and Lyapunov exponent; hierarchical block health and Glial sensors; W8A8 quantization parity; adaptive-K decode throughput.

## Empirical Scorecard (self-reported; RTX 4060 Laptop 8 GB)

| Exp | Domain | Growth | Headline result | Trade-off |
|-----|--------|--------|-----------------|-----------|
| E1.1 | Unit gate (5 expansion modes) | — | 5/5 pass, \|ΔL₀\| < 1e-5, unit norms | — |
| E1.2 | S₄×Z₂ group composition | +4 Haar SO(4) heads | 12.5% → 100% (percolation) | +2 heads sub-critical |
| E1.3 | WikiText-2 910K | C=48→64→96 | 16.3% faster; 74.5% of Trap-1 loss cured; K=2× 2.72× tighter | +0.0434 bpb vs scratch in 6.7-min run |
| E1.4 | Mackey–Glass / Lorenz-96 | C=24→48 | 10.1–10.8% faster; matched 4× horizon MSE | higher 1× MSE |
| E2.1 | Mini-Go 5×5→7×7 | S²→S³ Hopf lift | +3.71 pp zero-shot 7×7; 100% PUCT vs MCTS-100 | slower than compact S² |
| E2.2 | CIFAR-10 | 425K→1.59M | 0.9813 Noise OOD AUROC (claimed record); ~25% less wall time | −1.56 pp clean accuracy |
| E2.3 | ETTh1 | C=32→64 | 12.5% faster; tighter K=2× MSE | +0.0049 1× MSE |
| E3.1 | TinyStories fact ocean | W_mem cartridge | 100% 8K–64K needle; 93.8% paraphrase; 0 B core | wd_q must scale with width |
| E3.2 | TinyStories 35-min grand race | 2.19M→10.45M | +32.6% steps; 1.79× tighter fp; 0.9948 contradiction AUROC | lost val bpb 0.7379 vs 0.7239 (Trap 5) |

## Failure Modes and Guardrails

The source documents four failure modes (numbering implies Traps 2–4 exist but are not detailed there):

1. **Trap 1 — never freeze old blocks.** Freezing pre-existing weights costs +0.17 bpb on WikiText-2 and halves kick recovery. Always recalibrate the whole system.
2. **Trap 5 — late-cosine birth tax.** Birthing new heads on a decaying cosine LR tail starves them of high-LR percolation time. Fix: differential-LR birth schedule (new params get fresh peak LR; old params at 0.35× peak) or expand from a converged seed in a second stage.
3. **Sub-critical symmetry injection.** Too few new symmetry heads leave the system stuck in the static attractor; cross the percolation mass.
4. **W_mem regularization must scale with core width.** wd_q = 0.04 worked at D=480 but overfit at D=960; scale wd_q ∝ D/480.

## Lineage and Prior Work

- Function-preserving growth: Net2Net (1511.05641), LLaMA Pro (2401.02415), masked structural growth (2305.02869) — the lineage already tracked in [[zero-shock-growth]].
- Progressive Neural Networks (Rusu et al., 1606.04671): lateral connections, per-task capacity growth.
- DAMG (2612.30244, verified 2026-12-27): difficulty-aware model growth — couples depth/width expansion with difficulty-aware data scheduling; 42.5% fewer FLOPs to target loss vs scratch. Closest published prior art to "grow when saturated."
- External memory: Neural Turing Machines (1410.5401), Differentiable Neural Computers (Nature 2016).
- Spin/LLG physics: NeuralMAG (2410.14986) accelerates demagnetizing fields inside the LLG loop; spherical CNNs (1709.04893); Hopf-fibration embeddings.
- The report also cites "physics-constrained neural flow maps for long-horizon spin dynamics" (2608.22006) — not independently verified.

## Verification Status

- **Report vs primary source (checked 2026-12-27):** the user-provided report matches the fetched X post on every quantitative claim (step-efficiency range, fixed-point tightening, AUROC records, percolation jump, needle recall, Trap 5). The report's sections 6–8 (prior art, implementation notes, links) are the report author's additions, not part of the X post.
- **Independent reproduction: none.** No code or checkpoints released. All numbers are single-author, single-GPU self-reports.
- **Skeptic context:** this author's earlier LLG claims drew community ablations that cut against the LLG-specific story (γ=0 matched γ>0; SwiGLU/GELU beat LLG on three small tasks; K-extrapolation worsened 9.4 → 17.0 PPL; no plain-transformer baseline — see the frontier-physics analysis §8 and [[designerofevery]]). Matched-budget comparisons in the style of [[max-roisch]] are the right bar.
- Confidence LOW until reproduced.

## Relevance to tinylab

- The zero-shock + telemetry-triggered growth pattern is relevant to safe capacity addition in the CompositionModel/LoGo line of work (adding structure without breaking settled gradients).
- The "separate facts from reasoning capacity" rule (external cartridge for recall, compact core for dynamics) echoes the counting-memory / fast-slow-memory design line.
- No tinylab code depends on this page; it is tracked as external research.

## References

- Primary: https://x.com/designerofevery/status/2137280991525757009 (fetched 2026-12-27)
- Leimkuhler & Matthews, J. Chem. Phys. 138, 174102 (2013) — BAOAB
- Rusu et al., arXiv:1606.04671 — Progressive Neural Networks
- Chen et al., arXiv:2612.30244 — DAMG (verified 2026-12-27)
- Graves et al., arXiv:1410.5401 — Neural Turing Machines
- Cohen et al., arXiv:1709.04893 — Spherical CNNs
- NeuralMAG, arXiv:2410.14986 / Nature Machine Intelligence 2024

## See Also

[[zero-shock-growth]] · [[llg-and-living-bonds]] · [[spinor-mind]] · [[mars-v4-spinor-othello-engine]] · [[platonic-manifold]] · [[counting-memory]] · [[designerofevery]]