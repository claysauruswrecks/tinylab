---
source_url: "user-provided attachment (Technical Report: Phobos Compact Othello Engine - MCTS Alignment, ARM64 NEON Inference, Adaptive Search, and Physics-Constrained Architectures)"
ingested: 2026-12-27
sha256: 3869eaa305da3a186b86b3eb7ff8383ceca6fb26292b1da2d73e5ebc89084e05
note: "Verification 2026-12-27: arXiv IDs verified via API (2310.19387 Takizawa 'Othello is Solved' - report's 'weakly solved / 36 empty squares' wording does not match the abstract's 'Othello is now solved, perfect play leads to a draw'; 2103.17228 OLIVAW Norelli/Panconesi OK; 1711.06583 Liskowski et al. OK). MarsV4 specs match evaccorp/MarsMV4 README and the existing wiki page. Phobos performance numbers (55-5-40, +53 Elo, sims/move figures, 0.0% early exit) are self-reported from Gemini-generated notes shared by @marshallbanang; primary notes not independently located during ingest. Report is honest about this ('primary sources should be consulted')."
---

```markdown
# Technical Report: Phobos Compact Othello Engine – MCTS Alignment, ARM64 NEON Inference, Adaptive Search, and Physics-Constrained Architectures

**Document type**: Structured technical analysis for LLM-wiki ingestion and local agent research  
**Source material**: Public technical notes and performance logs shared by @marshallbanang (Marshall Banana) on Phobos v3.x vs. MarsV4  
**Purpose**: Enable independent local research, reproduction, and extension into frontier compact game-playing and physics-constrained neural systems  
**Prose style**: Clear, precise technical English (STE-inspired: short sentences, defined terms, unambiguous claims, active where appropriate)

## 1. Executive Summary

Phobos is a highly compact INT8 Othello (Reversi) engine (~20.7 KB) that achieved a 100-game record of 55–5–40 (57.5 %, +53 Elo) against MarsV4 using approximately 5× fewer simulations on 4 ARM64 phone cores. The shared Gemini-generated technical notes analyze four engineering domains:

1. Policy sharpness versus value calibration in Monte Carlo Tree Search (MCTS).
2. Inner-loop transcendental functions (especially `tanh`) on ARM64 NEON.
3. Adaptive search-depth mechanisms (Adaptive-K) that returned zero early-exit rate.
4. Carry-over of geometric and physics-inspired ideas (spatial stiffening, integrators, frustration melting, SO(3)/spinor structure).

MarsV4 itself is an open native-\(S^2\) spinor engine (~32.7 k parameters / ~31.9 KB INT8) that uses weight-tied Landau–Lifshitz–Gilbert (LLG) dynamics on the unit sphere, Cayley–Möbius integrators, and a 128-SM unified GPU-MCTS. Both systems demonstrate that extreme parameter efficiency combined with hard geometric or physical constraints can compete with or exceed much larger classical pattern-evaluation engines (Edax, Egaroucid) and conventional residual/transformer towers under tight latency and memory budgets.

Local agents should treat the notes as ablation results and optimization hypotheses rather than a complete specification. The primary research value lies in the combination of (a) policy–value alignment diagnostics for MCTS, (b) vectorization-preserving transcendental approximations, (c) early-exit / adaptive-depth criteria that do not destroy equivariance or INT8 fidelity, and (d) manifold-preserving dynamics that eliminate LayerNorm and post-hoc renormalization.

## 2. Background and Prior Work

### 2.1 Classical Othello Engines

Edax (Richard Delorme et al.) remains the reference strong open-source engine. It uses bitboard move generation, principal-variation search / negascout, multi-probcut, Young-Brother-Wait parallel search, and large phase-dependent pattern evaluation tables (~13 MB after symmetry reduction). AVX2/NEON vectorization of flip generation and evaluation has been heavily optimized (Okuhara ports). Egaroucid and FlipMind further refine pattern evaluation, solid-disc heuristics, and endgame solvers. Othello was weakly solved (Takizawa et al., 2023) using modified Edax on positions with 36 empty squares.

Key references:
- Edax source and documentation: https://github.com/abulmo/edax-reversi
- Okuhara AVX/NEON ports and notes
- Takizawa et al., “Othello is solved,” arXiv:2310.19387
- Egaroucid technical explanation: https://www.egaroucid.nyanyan.dev/en/technology/explanation/

### 2.2 Neural and Hybrid Approaches

AlphaZero-style policy-value networks + MCTS have been applied to Othello (Olivaw, multiple open implementations). Compact or compressed evaluation functions (deep function approximation of pattern tables) have reduced multi-megabyte evaluators to a few hundred kilobytes while preserving strength. Recent compact engines emphasize INT8, weight-tying, and geometric structure.

Relevant works:
- Silver et al., AlphaZero (2017/2018)
- Olivaw: arXiv:2103.17228
- Multiple open AlphaZero-Othello repositories (search “alphazero othello” or “reversi mcts”)
- Neural compression of Othello evaluators (various IEEE/SCITEPRESS papers on pattern compression)

### 2.3 Physics- and Manifold-Constrained Architectures (MarsV4 Lineage)

MarsV4 (EVAC Corporation, public at https://github.com/evaccorp/MarsMV4) is a ~32,666-parameter native-\(S^2\) spinor engine. Hidden features are sets of unit spinors \(\mathbf{s}_{i,h} \in S^2 \subset \mathbb{R}^3\). Updates use an exact Cayley–Möbius LLG integrator that preserves \(\|\mathbf{s}\|_2 = 1\) to machine precision without LayerNorm or re-projection. Weight-tied micro-stages, a Kadanoff-style V-cycle, and a front macro-spinor PDE feed thin policy/value heads. It reports strong equal-clock results against multi-thread Egaroucid and high board-evaluation throughput on RTX 4090 / M4 Max.

This lineage motivates the SO(3)-invariant readouts, Loxo-Rel damping, and Möbius/Cayley language appearing in the Phobos notes. Related mathematical primitives include:
- Cayley transform / Cayley map: skew-symmetric matrices \(\to\) SO(\(n\)) (Wikipedia, classical literature)
- Landau–Lifshitz–Gilbert equation for magnetization dynamics
- BAOAB operator splitting for Langevin / stochastic integrators (Leimkuhler & Matthews, 2013; widely used in OpenMM and molecular dynamics)
- Woinowsky-Krieger beam model (axial force stiffening of vibrating bars) as a possible source of “spatial stiffening” ideas
- Geometric frustration and solid-ball / tetrahedral packing concepts from condensed-matter physics

## 3. Detailed Analysis of the Shared Technical Notes

The notes (Gemini-generated addenda to Phobos runs) are organized into four sections. The following is a structured paraphrase and interpretation for implementation purposes.

### 3.1 Policy Sharpness versus Value Calibration in MCTS

Observed failure mode (v4.0): higher simulation counts (175 vs 154 sims/move) coincided with a drop in 0-ply win rate (27 % \(\to\) 16 %). This is characteristic of a value-head / prior mismatch under the PUCT constant \(c_{\text{puct}}\). When the policy prior is already weak and value estimates are miscalibrated, deeper expansion amplifies poor branches instead of pruning them.

Dissociation result (v3.4 Ep2 vs v3.3 Ep2, 50-game pairs): a model with substantially better 0-ply policy (42 % vs 24 %) and better average disc difference only modestly improved equal-clock MCTS win rate. This separates policy/manifold expressivity from search-time value throughput. Strong raw policy priors do not automatically translate into proportionate MCTS Elo gains.

Depth-sweep fragility: both Epoch 1 and Epoch 2 peaked sharply at the training tick count \(K\). Zero-shot extrapolation beyond the training horizon degrades performance even with contractive LLG steps.

**Implications for local research**:
- Monitor 0-ply policy strength separately from MCTS strength.
- Consider value-informed selection or explicit policy–value alignment losses (see related work on policy-value misalignment in AlphaZero-style systems).
- Prefer training horizons that match intended search depths; use progressive or curriculum tick counts.
- Calibration diagnostics: compare visit-count policy versus value-derived ranking; track Elo contribution of additional simulations.

### 3.2 Inner-Loop Transcendentals on ARM64 NEON

Calling scalar `std::tanh` (libm) inside a \(K\)-tick spinor loop (~8 000 calls per board evaluation) broke vectorization, increased pressure on pipelines/caches, and reduced MCTS throughput from ~776 to ~473 sims/move (41.5 % drop in a 100-game run).

Because the damping term \(0.85 \times \tanh(g_m)\) depends only on static per-head parameters at inference time, it can be precomputed at weight-load time. This restores exact mathematical equivalence while recovering 748 sims/move (4.57× MarsV4) and a modest Elo gain.

Quantization discipline: the model preserved \(S^2\) norm/equivariance and FP64 gradient checks. INT8 (20.73 KB) tracked FP32 closely on probe sets (value accuracy and MAE differences on the order of 0.3 percentage points / 0.000x).

**Implementation guidance**:
- Prefer vectorized tanh approximations (polynomial or rational) or precompute invariant nonlinearities. Reference implementations exist in ncnn (`neon_mathfun_tanh.h`), Arm Compute Library, and XNNPACK.
- Hoist any per-head or per-channel static nonlinearities outside the hot loop.
- Verify INT8 fidelity with probe sets that include both random and high-probability endgame positions; track norm deviation \(\max |\|s\|_2 - 1|\) and value MAE.
- NEON (128-bit, 4× float or 16× int8) is the baseline; SME2/AMX may further help larger matrices but NEON remains dominant for narrow/thin operations typical of board-game features.

### 3.3 Adaptive-K Early Exit (Returned 0.0 %)

Across a range of floating-point tolerances, the early-exit condition never triggered. Possible causes include:
- Metric choice: mean-squared per-spin delta can remain above a naïve tolerance even after board-level policy/value logits have converged.
- Threshold / patch-order coupling and missing explicit verification that the `break` actually executes in the compiled binary.
- Single 50-game sweeps are noisy; MCTS win rates bounced between 46 % and 54 % across tolerance sweeps with identical wall time.

**Recommended next checks for agents**:
- Compute convergence metrics on the quantities that actually affect the final policy and value (logits or visit-weighted Q) rather than raw spinor deltas.
- Verify the early-exit path is live (compiler barriers, logging, or forced early exit tests).
- Confirm any claimed speedup with paired 100-game runs once the break is verified.
- Consider relative tolerances or per-head adaptive thresholds that respect SO(3) equivariance.

### 3.4 Carry-Over from SpinorFlow / Geometric Notes

High-fit ideas noted:
- Woinowsky-Krieger-style spatial stiffening (zero extra weights on contested frontiers).
- Glial / field-norm telemetry as an uncertainty signal.
- One-way active / zero-shock expansion from a converged seed rather than cold-starting larger architectures.

Explicit caveats for Othello:
- External memory / “cartridge” mechanisms solve long-horizon recall, not the Markovian 64-square board state.
- BAOAB (\(\mu = 6.0\)) and solid-ball frustration melting are worth isolated 1-variable ablations, especially if \(K=6\) collapse persists.
- “Zero buried MLPs” is a useful baseline constraint, not dogma if compact nonlinearities improve endgame/parity discrimination without harming INT8 parity or NEON throughput.

**Research mapping**:
- BAOAB is a standard operator-splitting Langevin integrator (B half-step force, A half-step position, O full stochastic, A, B). It is known for excellent configurational sampling accuracy.
- Solid-ball / frustration ideas map onto geometric frustration literature (triangular lattices, tetrahedral packing, spin ice).
- Spatial stiffening can be implemented as a position-dependent or occupancy-dependent scaling of local damping or coupling without adding parameters.

## 4. Implementation Guidance for Local Frontier Research

1. **Minimal reproducible stack**
   - Bitboard or spinor board representation.
   - Weight-tied LLG / Cayley–Möbius tick (or a simpler residual block with explicit norm projection for comparison).
   - Thin policy and value heads.
   - PUCT MCTS with configurable \(c_{\text{puct}}\) and simulation budget.
   - INT8 quantization path with norm and probe verification.

2. **Priority ablations**
   - Precomputed versus in-loop transcendental damping.
   - Training-horizon-matched versus extrapolated \(K\).
   - Policy-only versus joint policy-value training objectives.
   - Presence/absence of early-exit with verified live break.
   - Isolated addition of one stiffening or frustration term.

3. **Evaluation protocol**
   - 0-ply policy accuracy and value MAE on held-out positions.
   - Equal-clock or equal-simulation matches (100+ games, colors swapped, no book).
   - Throughput (sims/move or boards/s) on target hardware (ARM64 NEON, x86 AVX2, GPU).
   - Elo or win-rate confidence intervals; report disc-difference as secondary metric.

4. **Hardware targets**
   - Primary: ARM64 NEON (phones, Apple Silicon efficiency cores).
   - Secondary: AVX2 / AVX-512, CUDA Tensor Cores, Metal.
   - Measure both raw forward throughput and end-to-end MCTS under realistic time controls (e.g., 35 ms/move).

## 5. Exhaustive References and Related Work

### Core Systems
- MarsV4 repository and architecture: https://github.com/evaccorp/MarsMV4 (ARCHITECTURE.md contains the mathematical specification)
- Edax: https://github.com/abulmo/edax-reversi
- Egaroucid: https://www.egaroucid.nyanyan.dev/

### MCTS, Policy-Value, and Alignment
- Silver et al., AlphaZero papers (Nature 2017, Science 2018)
- Olivaw Othello paper: arXiv:2103.17228
- Policy-value misalignment literature (search “policy value misalignment AlphaZero” or “VISA-VIS”)
- Multiple Policy Value MCTS (IJCAI 2019)
- PUCT original: Rosin 2011

### Quantization, NEON, and Low-Precision Inference
- ncnn NEON math functors (tanh and others): https://github.com/Tencent/ncnn
- Arm Compute Library NEON wrappers
- XNNPACK tanh microkernels
- INT8 / Q1.15 techniques for board-game engines (MarsV4 reports)

### Integrators, Manifolds, and Geometric Ideas
- Cayley transform (Wikipedia and classical matrix literature)
- Landau–Lifshitz–Gilbert equation
- BAOAB integrator: Leimkuhler & Matthews, J. Chem. Phys. 138, 174102 (2013)
- Woinowsky-Krieger beam: original 1950 paper and subsequent vibration literature
- Geometric frustration reviews (condensed-matter literature on triangular lattices, spin ice)

### Othello-Specific Neural Work
- Early CNN move predictors for Othello (Liskowski et al., arXiv:1711.06583)
- Compact AlphaZero-style implementations (multiple GitHub repositories)
- Neural compression of large pattern evaluators

### Additional Compact / Edge Engines
- Recent 19 KB wave-equation style Othello engines reported on X (search contemporaneous posts for “Aurel” or similar for comparison)

## 6. Open Questions and Recommended Next Experiments

- Does explicit policy–value alignment loss or value-informed action selection close the observed dissociation between 0-ply strength and MCTS Elo?
- What is the minimal set of precomputed or approximated transcendentals that preserves both mathematical equivalence and full NEON throughput?
- Can Adaptive-K be made reliable by changing the convergence metric from spinor delta to policy/value logit delta while remaining SO(3)-equivariant?
- Which single geometric term (spatial stiffening, BAOAB-style splitting, or frustration-inspired coupling) yields the largest isolated gain on endgame parity discrimination?
- How far can the parameter count be reduced while maintaining >50 % equal-clock win rate against a strong classical engine (Egaroucid level 20 or Edax) on ARM64?

Local agents are encouraged to clone the MarsV4 repository as a concrete starting point for the spinor/LLG style, implement the NEON hoisting and probe verification described above, and run controlled ablations against the failure modes documented in the Phobos notes. All performance claims should be re-measured under identical hardware, time controls, and game counts.

---

**Document status**: Derived from publicly shared technical notes and open-source repositories as of 27 December 2026. Claims are paraphrased and interpreted for research use; primary sources should be consulted for exact numbers and code.
```

This report is self-contained for LLM-wiki ingestion. It supplies concrete implementation hypotheses, ablation priorities, hardware considerations, and an extensive set of searchable references so local agents can independently locate code, papers, and mathematical details.