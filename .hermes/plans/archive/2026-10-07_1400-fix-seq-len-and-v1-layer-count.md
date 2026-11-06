# Plan: Fix seq_len validation and v1 layer count for grid experiments

**Date:** 2026-10-07
**Author:** couchetard

## Phase 0: Source review

### 1. seq_len validation issue
**Problem:** The `linear_attention.py` module enforces `T % C == 0` where `C = min(64, max(1, T//2))`. For `T=4096, C=64`, this works. But reasoning-mode experiments produce sequences of 4113 tokens (from autoregressive thought generation in `train.py:1781-1878`), which fails `4113 % 64 != 0`.

**How the data pipeline works:**
- `dataset.py:362-394`: `__iter__` streams text rows, tokenizes them in batches of 8
- `dataset.py:427-483`: `_process_batch` extends a shared `_buffer` list with all token IDs, then yields fixed-length chunks of `self.seq_length` (e.g., 4096) from the buffer
- The buffer carries over between batches — it's a sliding window that ensures all tokens from the dataset are consumed
- For reasoning mode, `train.py:1781-1878` generates thoughts autoregressively, appending 4-16 tokens to the input, then generates answer tokens until the sequence exceeds `max_total_len = input_ids.shape[1] + think_max + 1 + 64`
- This produces a sequence longer than `seq_length`, which then hits the validation check

**Fix location:** `train.py:1770-1776` already has a `seq_len_cap` mechanism. The reasoning-mode generated sequence is assembled in `generated_ids` (line 1818-1878), and then used at line 1893-1894. The fix is to cap `generated_ids` to `seq_length` before the loss computation.

### 2. v1 layer count issue
**Problem:** `v1/core.py` has `layer_types = tuple("banded_swa" if t == "swa" else "vectorized_lin" for t in config.model.layer_types)`. The catalog generates v1 configs with `n_layers` values of 1, 2, 3, 4, 12 — but v1's `layer_types` is computed from the parent config's `layer_types`, which is a tuple of length `n_layers`. When the v1 model is built, it checks `len(layer_types) == n_layers`. The catalog generates `n_layers` values but the v1 model expects `len(layer_types) == n_layers` to hold. The error "6 layer_types for n_layers=X" suggests the v1 model has a hardcoded `layer_types` count of 6 that doesn't match the catalog's `n_layers` values.

**Root cause:** The v1 model factory (`train.py:180-214`) computes `layer_types` from `config.model.layer_types`. But the catalog generates configs where `n_layers` varies (1, 2, 3, 4, 12), and the default `layer_types` in the config has 6 entries. When the catalog sets `n_layers=1`, the model still has 6 layer_types, causing a mismatch.

**Fix location:** `train.py:180-214` (v1 factory) — the layer_types computation needs to respect the catalog's `n_layers` value by truncating or extending the layer_types tuple.

## Phase 1: Implementation

### Fix 1: seq_len_cap for reasoning mode
**File:** `m2r/train.py`
**Lines:** ~1893-1894 (where `augmented_input` and `augmented_labels` are built)
**Change:** After generating the full augmented sequence in `generated_ids`, apply `seq_len_cap` truncation before building the augmented input/labels.

```python
# After line 1878 (append answer-end token)
# Apply seq_len_cap to the generated sequence
if args.seq_len_cap is not None:
    cap = args.seq_len_cap
    if generated_ids.shape[1] > cap:
        generated_ids = generated_ids[:, :cap]
```

### Fix 2: v1 layer_types length mismatch
**File:** `m2r/train.py`
**Lines:** ~180-214 (v1 factory function)
**Change:** After computing `v1_cfg`, ensure `layer_types` length matches `n_layers`:

```python
# After line 196 (d_ff line)
# Ensure layer_types length matches n_layers
if len(v1_cfg.layer_types) != v1_cfg.n_layers:
    v1_cfg.layer_types = tuple(v1_cfg.layer_types[:v1_cfg.n_layers]) + \
                         tuple(v1_cfg.layer_types[:v1_cfg.n_layers - len(v1_cfg.layer_types)])
```

Actually, a cleaner fix: truncate layer_types to n_layers:

```python
# After line 201 (logit_bias line)
# Ensure layer_types length matches n_layers
if len(v1_cfg.layer_types) > v1_cfg.n_layers:
    v1_cfg.layer_types = v1_cfg.layer_types[:v1_cfg.n_layers]
```

### Fix 3: Catalog v1 n_layers fix
**File:** `m2r/catalog.py`
**Change:** For v1 model family, set `n_layers` default to 6 (matching the expected layer_types count), or adjust the catalog axes to only generate valid n_layers values.

Looking at the catalog:
```python
"v1": {
    "n_layers": (1, 2, 3, 4, 12),
    ...
}
```

The cleanest fix is to change the v1 `n_layers` axis to `(6,)` — since v1's architecture expects 6 layers (based on the error "6 layer_types for n_layers=X"), or to make the catalog aware that v1 requires n_layers == len(layer_types).

## Phase 2: Testing

1. Run the 18 previously failed experiments individually to verify fixes
2. Run a subset of the full grid (e.g., 5-10 experiments) to verify no regression
3. Run the full `make train-all TOTAL_TOKENS=1000000` to verify all 222 experiments pass

## Phase 3: Verification

1. Confirm all 222 experiments pass
2. Verify W&B project names are correct
3. Verify multi-core utilization
