---
title: Phobos Compact Othello Engine (MCTS Alignment + ARM64 NEON)
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [othello, mcts, arm64-neon, int8, quantization, policy-value-alignment, physics-inspired, spinor-dynamics, llg-equation, efficiency]
sources: [raw/articles/phobos-compact-othello-engine-report-2026.md]
confidence: low
related_entities: [marshallbanang, cirnosad]
related: [mars-v4-spinor-othello-engine, spinorflow-core-architecture, guided-capacity-expansion, llg-and-living-bonds]
---

# Phobos Compact Othello Engine (MCTS Alignment + ARM64 NEON)

Phobos: a ~20.7 KB INT8 Othello (Reversi) engine that reportedly went 55–5–40 (57.5%, +53 Elo) in 100 games against [[mars-v4-spinor-othello-engine|MarsV4]] using ~5× fewer simulations on 4 ARM64 phone cores. Source: public technical notes (Gemini-generated addenda to Phobos runs) shared by [[marshallbanang]], analyzed in a 2026-12-27 technical report for local-agent research.

**Status:** all Phobos performance numbers are self-reported from shared notes; the primary notes were not independently located during ingest (the report itself flags this: "primary sources should be consulted for exact numbers and code"). Treat as ablation hypotheses, not a specification.

## The Four Analysis Domains

### 1. Policy Sharpness vs Value Calibration in MCTS

- **Failure mode (v4.0):** more simulations (175 vs 154/move) coincided with *worse* 0-ply win rate (27% → 16%). Signature of value-head/prior mismatch under the PUCT constant c_puct: with weak priors and miscalibrated values, deeper expansion amplifies poor branches instead of pruning them.
- **Dissociation result (v3.4 Ep2 vs v3.3 Ep2, 50-game pairs):** much better 0-ply policy (42% vs 24%) and better average disc difference only *modestly* improved equal-clock MCTS win rate. Strong raw policy priors do not translate proportionally into MCTS Elo.
- **Depth-sweep fragility:** both epochs peaked sharply at the training tick count K; zero-shot extrapolation beyond the training horizon degrades even with contractive LLG steps.
- **Implications:** monitor 0-ply policy strength separately from MCTS strength; consider policy–value alignment losses or value-informed selection; match training horizons to intended search depths (curriculum tick counts).

### 2. Inner-Loop Transcendentals on ARM64 NEON

- Scalar `std::tanh` (libm) inside the K-tick spinor loop (~8,000 calls/board eval) broke vectorization: throughput dropped 776 → 473 sims/move (**−41.5%**, 100-game run).
- **Fix with exact equivalence:** the damping term 0.85×tanh(g_m) depends only on static per-head parameters at inference → precompute at weight-load time. Recovered 748 sims/move (4.57× MarsV4) plus modest Elo gain.
- Quantization discipline: S² norm/equivariance preserved; FP64 gradient checks; INT8 (20.73 KB) tracked FP32 within ~0.3 pp value accuracy / 0.000x MAE on probe sets.
- Guidance: vectorized tanh approximations (ncnn `neon_mathfun_tanh.h`, Arm Compute Library, XNNPACK); hoist static per-head/per-channel nonlinearities out of the hot loop; NEON (128-bit) remains dominant for narrow board features vs SME2/AMX.

### 3. Adaptive-K Early Exit — Returned 0.0%

Early-exit never triggered across tolerance ranges. Candidate causes: metric mismatch (mean-squared per-spin delta stays above naive tolerance even after policy/value logits converge); threshold/patch-order coupling; the `break` may not even execute in the compiled binary; single 50-game sweeps are noisy (win rates bounced 46–54% at identical wall time).
**Next checks:** compute convergence on quantities that affect final policy/value (logits or visit-weighted Q), not raw spinor deltas; verify the early-exit path is live (compiler barriers/logging/forced-exit tests); confirm speedups with paired 100-game runs; use relative or per-head adaptive thresholds respecting SO(3) equivariance.

### 4. Carry-Over from SpinorFlow / Geometric Notes

High-fit ideas: Woinowsky–Krieger-style spatial stiffening (zero extra weights on contested frontiers — see [[spinorflow-core-architecture]]); glial/field-norm telemetry as uncertainty signal; one-way active / zero-shock expansion from a converged seed (see [[guided-capacity-expansion]]).
Explicit caveats for Othello: external memory "cartridges" solve long-horizon recall, not the Markovian 64-square board; BAOAB (μ=6.0) and solid-ball frustration melting deserve isolated 1-variable ablations (especially if K=6 collapse persists); "zero buried MLPs" is a useful baseline constraint, not dogma.

## Verification Status (2026-12-27)

| Claim | Status |
|---|---|
| arXiv 2310.19387 "Othello is Solved" (Takizawa) | ✓ real via API — **wording flagged**: abstract says "Othello is now solved; perfect play leads to a draw", not "weakly solved… 36 empty squares" as the report states |
| arXiv 2103.17228 OLIVAW (Norelli, Panconesi) | ✓ real via API |
| arXiv 1711.06583 Liskowski et al. "Learning to Play Othello with Deep NNs" | ✓ real via API |
| MarsV4 specs (32,666 params, 31.9 KB INT8, Cayley–Möbius LLG, 128-SM unified GPU-MCTS) | ✓ match existing page + GitHub README (evaccorp/MarsMV4) |
| Edax (Delorme, abulmo/edax-reversi), Egaroucid, Olivaw | ✓ known real projects |
| Phobos numbers (20.7 KB, 55–5–40, +53 Elo, 776→473→748 sims/move, 0.0% early exit) | ✗ self-reported; primary notes not independently located |

## Research Value for Local Agents

The report's framing is sound: treat the notes as (a) policy–value alignment diagnostics, (b) vectorization-preserving transcendental approximations, (c) early-exit criteria that don't destroy equivariance or INT8 fidelity, (d) manifold-preserving dynamics eliminating LayerNorm/post-hoc renormalization. Priority ablations: precomputed vs in-loop damping; horizon-matched vs extrapolated K; policy-only vs joint objectives; verified-live early exit; single stiffening/frustration term. Evaluation protocol: 0-ply accuracy + value MAE, 100+ equal-clock games colors-swapped no book, throughput on target hardware, Elo CIs with disc-difference secondary.

## See Also

[[mars-v4-spinor-othello-engine]] · [[spinorflow-core-architecture]] · [[guided-capacity-expansion]] · [[llg-and-living-bonds]] · [[marshallbanang]] · [[cirnosad]]