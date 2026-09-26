---
title: Self-Play Benchmaxxing — 3-Axis Ranking
created: 2026-09-26
updated: 2026-09-26
type: plan
tags: [self-play, benchmaxxing, scaling-laws, curriculum, icl, cpu-training]
---

# Self-Play Benchmaxxing — 3-Axis Ranking

**Goal:** Rank self-play-inspired improvements by implementation ease and benchmaxxing impact across the 3-axis (compute efficiency, emergent capabilities, effective depth utilization).

**3-Axis Definition:**
- **Axis 1 — Compute Efficiency:** Loss per token (alpha exponent from scaling laws). Steeper alpha = more capability per token of compute.
- **Axis 2 — Emergent Capabilities:** ICL emergence (reverse string, stack, sum mod 256). Binary "does it do ICL?" signal at specific compute thresholds.
- **Axis 3 — Effective Depth Utilization:** Loop depth (R) vs layer depth (K) trade-off. Measures whether looping extracts more value per parameter than stacking.

**Ranking Method:**
- Ease: 1 = trivial (20 lines of code), 2 = moderate (1-2 files), 3 = significant (new modules)
- Impact: 1 = incremental, 2 = significant, 3 = transforms the experiment
- Priority = Impact / Ease (higher = better bang for buck)

---

## Rank 1: Track alpha (scaling exponent) every run — Ease 1, Impact 3, Priority 3.0

**What:** Log rolling alpha from the loss curve every 1000 steps. Fit `loss = A × compute^(-alpha)` on a sliding window. Write `alpha` to W&B.

**Why:** Self-play's core insight is that alpha (not final loss) is the scaling signal. Our grid runs 230 experiments but only logs final loss. Computing alpha turns every run into a scaling-law measurement — we can answer "which config has steepest alpha?" before training finishes.

**Cost:** ~20 lines in `train.py` — add a sliding-window log of (compute, loss) pairs, linear regression on log-log scale every 1000 steps, log `alpha` to W&B. No new dependencies.

**Files:** `m2r/train.py` (training loop)

---

## Rank 2: ICL probes after each checkpoint — Ease 2, Impact 3, Priority 1.5

**What:** After every checkpoint (or every N steps), run a tiny ICL probe on a fixed holdout set. Tasks: reverse-string (m=4), sum mod 256 (m=2). Log accuracy to W&B.

**Why:** Self-play shows ICL emerges at specific compute thresholds. We need the same signal to know when our configs cross the ICL emergence boundary. This is the direct bridge between self-play methodology and M2R.

**Cost:** ~150 lines — new module `m2r/icl_probe.py` with reverse-string and sum evaluators, call from training loop after checkpoints.

**Files:** `m2r/icl_probe.py` (new), `m2r/train.py` (call site)

---

## Rank 3: Gradient-overlap metric (productive-data signal) — Ease 2, Impact 2, Priority 1.0

**What:** After each step, compute gradient overlap between the current batch and a recent average. Log as `grad_overlap`. High overlap = data segment that pushes the model along its trajectory (self-play reward proxy).

**Why:** Self-play's reward = |⟨AdamW-preconditioned gradient, recent parameter movement⟩|. We can't compute Adam-preconditioned overlap cheaply, but raw gradient overlap is a useful proxy. We can use it later for data filtering — keep segments with high overlap.

**Cost:** ~40 lines — compute dot product of batch gradient with recent gradient average after each step, log to W&B.

**Files:** `m2r/train.py` (training loop)

---

## Rank 4: LR sweep (1e-4 / 3e-4 / 1e-3) — Ease 1, Impact 2, Priority 2.0

**What:** Add lr=1e-4 and lr=1e-3 arms to the grid. Everything else fixed. Test across all 5 model types.

**Why:** Self-play runs multiple rungs on identical compute. Our grid has fixed lr=3e-4. We don't know if alpha changes with lr, or if optimal lr differs between V0/V1/coconut/looped. A small 15-experiment sweep answers this.

**Cost:** ~15 lines — add entries to `experiments_grid.yaml`, update launch script to handle new configs.

**Files:** `bench/experiments_grid.yaml`

---

## Rank 5: Effective depth alpha tracking (looped models) — Ease 2, Impact 2, Priority 1.0

**What:** For looped-sandwich experiments, compute separate alpha values for different (K, R) pairs. Answer: at what point does adding rounds stop improving alpha vs adding layers?

**Why:** Loop depth (R) vs layer depth (K) is our main differentiator. Without alpha tracking per (K, R) pair, we can't measure effective depth efficiency. This is the core of the curse-of-depth hypothesis.

**Cost:** ~30 lines — modify alpha tracking in `train.py` to tag by (K, R) for looped models, post-process W&B data for analysis.

**Files:** `m2r/train.py` (alpha tracking), analysis notebook (post-grid)

---

## Rank 6: Pure synthetic self-play curriculum pilot — Ease 3, Impact 3, Priority 1.0

**What:** Run a small ablation: train a V0 (128-dim, 2-layer) model on self-play-generated Brainfuck-like programs instead of local synthetic data. Compare alpha and ICL emergence rate vs. our current curriculum.

**Why:** Directly tests the self-play hypothesis in our context. If self-play data produces steeper alpha on our architecture, it validates the approach. If not, it constrains the theory.

**Cost:** Significant — need to adapt the acowsik repo's generator/UTM to our training loop, handle data pipeline changes, new grid experiments (~20 runs).

**Files:** `m2r/self_play_curriculum.py` (new), `bench/experiments_grid.yaml` (new section), data pipeline changes

---

## Priority Order Summary

| # | Improvement | Ease | Impact | Priority | Effort |
|---|---|---|---|---|---|
| 1 | Track alpha every run | 1 | 3 | 3.0 | Low |
| 4 | LR sweep | 1 | 2 | 2.0 | Low |
| 2 | ICL probes | 2 | 3 | 1.5 | Medium |
| 3 | Gradient-overlap metric | 2 | 2 | 1.0 | Low |
| 5 | Effective depth alpha tracking | 2 | 2 | 1.0 | Low |
| 6 | Pure synthetic self-play curriculum | 3 | 3 | 1.0 | High |

**Recommended execution order:** 1 → 4 → 2 → 3 → 5 → 6

Items 1-5 add ~250 lines of code and can be deployed on the current grid. Item 6 is a separate SSDD plan that requires its own research phase.
