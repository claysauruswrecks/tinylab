# Plan: Extend Grid Bench to Compose All R&D Components

**Phase**: 19
**Scope**: Extend `m2r/bench/grid.py` to exercise all R&D components across composable axes.
**Risk**: Low — all components already tested individually; this adds composition, not new code.

## Phase 0: Source Review

1. Read `m2r/bench/grid.py`, `m2r/bench/grid_bench.py`, `m2r/bench/certification_bench.py` — understand current architecture.
2. Read `m2r/config.py` — understand `ModelConfig` and all model type flags.
3. Read `m2r/model/core.py` — understand `build_model` dispatch table for all model types.
4. Read `m2r/train.py` — understand training method flags and elicitation playbook.
5. Read `m2r/model/composition_model.py` — understand `CompositionModel` interface.
6. Read `m2r/model/adaptive_softmax.py` — understand `AdaptiveSoftmaxHead` interface.
7. Read `m2r/model/coconut_model.py`, `m2r/model/lotus_model.py`, `m2r/model/codi_model.py`, `m2r/model/simcot_model.py`, `m2r/model/rlt_model.py`, `m2r/model/fprm_model.py` — understand each model's forward signature.
8. Read `m2r/model/sandwich_model.py` — understand `SandwichModel`.
9. Read `m2r/elicitation/` — understand tracer/filter/retrain loop interface.
10. Verify all models implement `body()`/`tied_logits()` or have known alternate interfaces.

## Phase 1: Build — Grid Bench Extension

### Task 1: Model Architecture Axis (Suite 4)

**File**: `m2r/bench/grid.py` (new suite), `m2r/bench/model_variants.py` (read existing)

Add **Suite 4: Model Architecture Comparison** that runs each model type through the same minimal training loop:

- **Models to include** (from commit history and codebase):
  - `v0` — baseline AMX model
  - `v1` — optimized banded SWA
  - `sandwich` — prelude/core/coda (Phase 5)
  - `composition` — Sandwich+MoR+DeepLoop combined (Phase 16)
  - `rlt` — causal encoder + recurrent decoder + SW KV cache (Phase 12)
  - `coconut` — latent token looping (Phase 7)
  - `lotus` — latent-CoT (Phase 11)
  - `codi` — latent-CoT (Phase 11)
  - `simcot` — latent-CoT (Phase 11)
  - `fprm` — fixed-point adaptive halting (Phase 9)

- **For each model**:
  - Build model via `build_model()` or direct constructor
  - Run 10 training steps on arithmetic corpus (same as cert bench)
  - Record: first loss, last loss, avg loss, throughput, params, forward_ms, backward_ms
  - Handle models with non-standard interfaces (e.g., RLT needs mask, Coconut needs latent steps)

- **Configurable params** (CLI args):
  - `--model-types` — comma-separated list, default all
  - `--arch-total-tokens` — total tokens per model
  - `--arch-d-model`, `--arch-n-layers`, `--arch-seq-len`, `--arch-vocab-size`

### Task 2: Training Method Axis (Suite 5)

**File**: `m2r/bench/grid.py` (new suite)

Add **Suite 5: Training Method Comparison** that runs each training method on a fixed model:

- **Methods to include** (from Phase 13):
  - `standard` — baseline cross-entropy training
  - `tpt` — Think-Prune-Train (Phase 13)
  - `quiet-star` — generate traces only for uncertain predictions (Phase 13)
  - `grpo` — GRPO-like with score_center normalization (Phase 13)
  - `critic-free` — GRPO without critic (Phase 13)

- **For each method**:
  - Build standard model (v1 recommended)
  - Run training via the appropriate trainer class
  - Record: loss convergence, trace stats (for TPT/Quiet-Star), reward stats (for RL)
  - Handle methods that require extra components (ScoreCenter, trace generation)

- **Configurable params**:
  - `--method-types` — comma-separated list, default all
  - `--method-total-tokens` — tokens per method
  - `--method-model` — model to use, default v1

### Task 3: Optimization Features Axis (Suite 6)

**File**: `m2r/bench/grid.py` (new suite)

Add **Suite 6: Optimization Feature Comparison** that tests each optimization flag:

- **Features to include**:
  - `bf16` — mixed precision training (Phase 1)
  - `gradient-checkpointing` — memory-efficient backprop (Phase 1/3)
  - `d_ff_override` — reduced MLP intermediate dimension (Phase 1)
  - `rope_looping` — cyclic positional encoding (Phase 1)
  - `depth_sampling` — variable depth training (Phase 4)
  - `seq_len_cap` — document chunking (Phase 1)
  - `iterative-supervision` — iterative supervision (Phase 3)

- **For each feature**:
  - Build model with flag enabled
  - Run same baseline training loop
  - Compare throughput vs standard (no flags)
  - Verify loss convergence is not degraded

- **Configurable params**:
  - `--opt-features` — comma-separated list, default all
  - `--opt-model` — model type, default v1

### Task 4: Loss Function Axis (Suite 7)

**File**: `m2r/bench/grid.py` (new suite)

Add **Suite 7: Loss Function Comparison**:

- **Losses to include**:
  - `cross-entropy` — standard CE loss
  - `adaptive-softmax` — AdaptiveSoftmaxHead (Phase 15)

- **For each loss**:
  - Build model with appropriate loss routing
  - Run training loop
  - Compare throughput (adaptive softmax should be faster for large vocab)

### Task 5: Elicitation Loop Axis (Suite 8)

**File**: `m2r/bench/grid.py` (new suite), uses `m2r/elicitation/`

Add **Suite 8: Elicitation Playbook**:

- **Loop**: generate traces → score → filter → retrain
- **Components from Phase 18**: `tracer.py`, `filter.py`, `retrain.py`
- **For each configuration**:
  - Run full elicitation loop (generate, score, filter top-k, fine-tune)
  - Record: pre-loop loss, post-loop loss, trace stats, filter stats
  - Compare against baseline (no elicitation)

### Task 6: MD Report Extension

**File**: `m2r/bench/grid.py` — `_write_md_report()`

Extend the MD report generator to include:
- Section for Model Architecture comparison table
- Section for Training Method comparison table
- Section for Optimization Feature comparison table
- Section for Loss Function comparison table
- Section for Elicitation Playbook results
- Summary table across ALL suites with columns: Suite, Component, Metric, Value

## Task List Summary

1. Read source files for Phase 0 review
2. Build Suite 4: Model Architecture Comparison (10 model types)
3. Build Suite 5: Training Method Comparison (5 methods)
4. Build Suite 6: Optimization Feature Comparison (7 features)
5. Build Suite 7: Loss Function Comparison (2 losses)
6. Build Suite 8: Elicitation Playbook (tracer/filter/retrain)
7. Extend MD report with new suite sections
8. Update CLI args for all new axes
9. Test with `--dry-run` on small corpus

## Acceptance Criteria

- All 10 model types run in Suite 4 (some may skip gracefully if not importable)
- All 5 training methods run in Suite 5
- All 7 optimization features run in Suite 6
- Loss functions run in Suite 7
- Elicitation loop runs in Suite 8
- MD report includes tables for all suites
- CSV output includes all rows from all suites
- `--dry-run` passes in under 120 seconds (with minimal configs: d_model=16, n_layers=1, seq_len=32, vocab_size=64, 2 steps per model)
- All existing tests still pass

## Risk Assessment

- **Low**: All components already exist and are individually tested
- **Risk**: Some models (RLT, Coconut) have non-standard forward signatures — need to handle via introspection or try/except
- **Risk**: Elicitation loop may be slow — use small corpus + few traces for dry-run
- **Mitigation**: Each suite is independent with try/except; failed suites don't block others
