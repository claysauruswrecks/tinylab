---
title: "Phase 5 — Model core unit tests"
author: couchetard
created: "2026-10-12"
status: draft
---

# Phase 5: Model core unit tests

## Goal

Add unit tests for the fundamental model building blocks that have zero dedicated tests. These are fast, isolated tests that verify correctness of individual components used by all model variants.

## Scope

Test the following modules with focused unit tests:

1. **`model/core.py`** — Base Model class, tied_logits, loss computation
2. **`model/linear_attention.py`** — Linear attention forward pass, chunking
3. **`model/rope.py`** — RoPE embedding rotation, position indexing
4. **`model/sliding_window_cache.py`** — Sliding window cache management, eviction
5. **`model/mlp.py`** — MLP forward pass, activation functions

## Constraints

- No HF downloads, no model training, no W&B
- Use small configs (d_model=32, n_layers=2) for speed
- All tests must run in <30 seconds total
- Use `torch.randn` for input tensors, no real data needed

## Tests per module

### model/core.py (6 tests)
1. `test_tied_logits_shape` — tied_logits returns [B, T, vocab] or [B, vocab]
2. `test_loss_computation` — loss is scalar, positive, decreases with better predictions
3. `test_body_output_shape` — body returns correct hidden shape for standard and 2D models
4. `test_compile_enabled` — model.enable_compile() sets internal flag
5. `test_count_params` — count_params returns (total, trainable) matching torch sum
6. `test_model_dtype_conversion` — model.to(dtype) converts all parameters

### model/linear_attention.py (5 tests)
1. `test_linear_attn_forward` — forward pass produces correct output shape [B, T, D]
2. `test_linear_attn_chunking` — chunk_size parameter affects internal computation
3. `test_linear_attn_zero_input` — zero input produces zero output (no NaN)
4. `test_linear_attn_multiple_chunks` — handles sequences longer than chunk_size
5. `test_linear_attn_mask_integration` — SWA mask is applied correctly

### model/rope.py (5 tests)
1. `test_rope_rotation` — rotation matrix is orthogonal (R^T R = I)
2. `test_rope_position_dependency` — different positions produce different rotations
3. `test_rope_head_separation` — different heads have different rotation angles
4. `test_rope_integration_with_attention` — RoPE applied before attention produces shifted queries
5. `test_rope_length_scaling` — rope_base parameter scales frequencies correctly

### model/sliding_window_cache.py (5 tests)
1. `test_cache_write_read` — write then read returns same values
2. `test_cache_eviction` — oldest entries evicted when cache full
3. `test_cache_contiguous_write` — writes at contiguous positions
4. `test_cache_non_contiguous_write` — writes at arbitrary positions within window
5. `test_cache_empty_read` — reading from empty cache returns zeros

### model/mlp.py (4 tests)
1. `test_mlp_forward` — forward pass produces [B, T, d_ff] output
2. `test_mlp_gelu_activation` — gelu activation is non-linear (not identity)
3. `test_mlp_zero_input` — zero input produces zero output
4. `test_mlp_dimension_consistency` — output dim matches d_ff config

## Total: 25 tests

## Implementation approach

- Create `tests/test_model_core.py` with all 25 tests
- Use `torch.randn` for inputs, no real data needed
- Use minimal configs: `d_model=32, n_layers=2, d_ff=64, window=64`
- Import directly from `m2r.model.*` modules
- Use `@pytest.fixture` for reusable small model instances

## Verification

```bash
PYTHONPATH=.. .venv/bin/python -m pytest tests/test_model_core.py -v
PYTHONPATH=.. .venv/bin/python -m pytest tests/test_build_run_slug.py tests/test_select_fastest.py tests/test_dataset.py tests/test_model_core.py -v
```

Expected: 98 tests pass (73 existing + 25 new).
