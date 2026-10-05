---
title: Build sweep for novel breakthroughs
date: 2026-10-04
author: couchetard
status: draft
---

## Goal

Systematically sweep model architectures, attention patterns, and hyperparameters to find configurations that beat the v0 baseline.

## Three-tier strategy

### Tier 1: Smoke (1M tokens) — already done
- All 26 models, 1M tokens, seq_len=1024
- Validates the next-token shift works across all architectures
- **Result:** lotus 4.91, hybrid 5.01, v1 5.22, v2 5.30, v0 6.06

### Tier 2: Small run (20M tokens) — in progress
- Catalog grid profile: 222 experiments
- One row per axis value (not full cross product)
- Each experiment varies one axis from the baseline
- **Purpose:** find which axes matter (width, depth, attention, LR)
- **Estimate:** ~9 min/experiment × 222 = ~33-37 hours wall time
- **Currently running:** proc_75be4e1289c3, first experiment (v0-base) at step 1000, loss 3.5

### Tier 3: Full sweep (100M+ tokens) — after tier 2 results
- Focused on the winning axes from tier 2
- Finer granularity around promising regions
- Multi-axis combinations (COMBOS) for top configurations
- **Purpose:** confirm breakthroughs, find optimal configs

## Baseline

From the 1M smoke run (next-token loss, all 26 passed):

| Model | Final Loss |
|-------|-----------|
| lotus | 4.91 |
| hybrid | 5.01 |
| v1 | 5.22 |
| v2 | 5.30 |
| simcot | 5.34 |
| v0-looped-sandwich | 5.71 |
| v0 | 6.06 |
| v0-rlt | 9.20 |
| v0-fprm | 10.81 |

## Sweep axes

### Architecture axes (keep as-is from catalog)

- **Model family:** v0, v1, v2, lotus, simcot, hybrid, codi, composition, coconut, rlt, fprm
- **Attention pattern:** full, sliding_window (64/128/256), all-swa, looped-sandwich
- **Width (d_model):** 128, 192, 256, 512
- **Depth (n_layers):** 2, 3, 4, 6, 12
- **FFN width (dff):** default, 2x, 4x

### Hyperparameter axes

- **Learning rate:** 0.0001, 0.0003, 0.0005, 0.001
- **Sequence length:** 512, 1024
- **Warmup steps:** 100, 1000, 2000
- **Weight decay:** 0.01, 0.1

### Loss/optimization axes (sweep, not delete)

- **Answer-only mask:** full sequence, answer span only
- **Last-token loss:** disabled, enabled (RLT-style)
- **Sampled softmax:** disabled (exact), enabled (v0 BPE family only, 128 unigram negatives)
- **MoE balance:** disabled, enabled

### Tokenizer

- **v0 family (v0, v0-*, v0-rlt):** amx_bpe (matches paper)
- **All others:** unicode (UBE)

## Sweep strategy

### Phase 0: Source review

1. Read `m2r/catalog.py` — understand AXES, FAMILY_AXES, COMBOS, trainable_names()
2. Read `m2r/bench/suites/training_grid.py` — understand how suites build experiments
3. Read `m2r/bench/runners/launch.py` — understand grid_rows() and smoke_config()
4. Read `m2r/bench/experiments_grid_all.yaml` — understand the full grid structure

### Phase 1: Design sweep grid

Create a focused sweep that covers:

1. **Architecture sweep:** v0, v1, v2 across width/depth/attention combinations
2. **Hyperparameter sweep:** same architectures across lr/warmup/wd combinations
3. **Loss variant sweep:** answer-mask, last-token, sampled-softmax as orthogonal axes
4. **Novelty sweep:** lotus, simcot, hybrid, codi, composition (already beat v0 in smoke)

Do NOT build a full cross product. Use the catalog's existing structure:
- One row per axis value (not full cross)
- COMBOS for multi-axis configurations
- Skip disabled experiments

### Phase 2: Implement sweep config

Create `m2r/bench/experiments_sweep_breakthroughs.yaml` with:

1. **Primary sweep:** v0, v1, v2 × d_model(128,256,512) × n_layers(2,4,6) × window(64,128,256)
2. **LR sweep:** same architectures × lr(0.0001,0.0003,0.0005,0.001)
3. **Seq len sweep:** same architectures × seq_len(512,1024)
4. **Novelty sweep:** lotus, simcot, hybrid, codi × d_model(128,256) × n_layers(2,4)
5. **Loss variant sweep:** v0 × answer_mask(full,span) × last_token(on,off)

Total: ~200-300 experiments (manageable for a few days of training)

### Phase 3: Run sweep

1. Dry-run to verify experiment count and configs
2. Launch with `--profile grid` or `--config experiments_sweep_breakthroughs.yaml`
3. Monitor W&B for early signals
4. Report top performers

## Why not full cross product?

Full cross at 20M = ~16,000 experiments = ~240 days wall time.
- Width and depth are correlated (same parameter count, different shapes)
- At 20M, many configs haven't converged — measuring convergence speed, not capability
- Diminishing returns on redundant combinations

**Instead:** one row per axis value (catalog's existing pattern), COMBOS for multi-axis configs we care about, iterative refinement after tier 2 results.

## Execution

1. **Tier 1 (1M smoke):** ✅ Done — all 26 passed
2. **Tier 2 (20M grid):** 🔄 Running — 222 experiments, ~33-37 hours
3. **Tier 3 (100M+):** ⏳ After tier 2 results — focused sweep on winning axes

## Verification

- Tier 1: 26/26 passed, valid loss values
- Tier 2: dry-run passes, first experiment converging (v0: 10.2 → 3.5)
- Tier 3: will design after tier 2 analysis
