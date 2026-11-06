---
title: "Fix 46 failing train-all experiments"
author: "0xgang"
date: "2026-10-14"
status: "draft"
---

# Fix 46 Failing Train-All Experiments

## Problem

46 out of 222 `make train-all` experiments fail with ~1 second elapsed time
(essentially instant crash). 181 experiments succeed.

## Root Causes (confirmed by investigation)

### Bug 1: `v0-rlt` hangs during training (Step 0)

`v0-rlt` (RLTModel) has a recurrent encoder-decoder architecture. The encoder
runs full self-attention on the input sequence. With the default
`sequence_length=16384`, the encoder attention matrix is 16384x16384. On Apple
Silicon CPU, this is extremely slow and causes the training loop to hang at
Step 0 after computing loss.

**Evidence:** Direct test with `total_tokens=128`, `seq-len=1024`, `lr=0.0003`
hangs after 120 seconds. The loss computes (9.8972) but then the training loop
hangs. Also hangs with `lr=0.0001` and `lr=0.0005`.

**Fix:** Override `seq_len` to 512 for `v0-rlt` in `MODEL_FIELDS`. This reduces
the encoder attention from 16384x16384 to 512x512, which is fast on CPU.

**Files:** `m2r/catalog.py` — add `seq_len: 512` to `v0-rlt` MODEL_FIELDS.

**Also affects:** `v0-fprm` and `v0-looped-sandwich` — these models also use
full attention on long sequences and may hang. Need to test and apply same fix.

### Bug 2: `lr` sweep variants crash for ALL model types

All model types have `lr` sweep variants (`grid-{model}-lr-0p0001`, etc.) that
crash with ~1 second elapsed. The base configs succeed.

**Evidence:**
- `v0-allswa-3l` base: SUCCESS (94s)
- `v0-allswa-3l-lr-0p0001`: FAILED (1.1s)
- Direct test `v0-allswa-3l` with `lr=0.0001`: **SUCCESS**

So the crash is NOT in `train.py` or the model code. It's in `launch.py`'s
experiment invocation.

**Hypothesis:** The `lr` sweep variants have a different `seq_len` or other
param that causes the crash. The `grid_rows()` function in `launch.py` generates
sweep variants by copying the base config and changing only `lr`. But the base
config from `FAMILY_AXES` may have different defaults than non-axis models.

**Fix needed:** Debug `launch.py` to find why `lr` sweep variants crash. Likely
a missing CLI arg or incorrect param combination.

### Bug 3: `v2` d_model sweep variants crash

`grid-v2-d_model-192`, `grid-v2-d_model-256`, `grid-v2-d_model-512` crash
with ~1.5 seconds elapsed. Base `grid-v2` succeeds.

**Hypothesis:** Same as Bug 2 — a bug in `launch.py`'s handling of `d_model`
sweep params for `v2`.

**Fix needed:** Debug and fix.

### Bug 4: COMBOS experiments crash

`looped-2-4-2-r12` and `looped-2-2-2-r24` crash with ~1.5 seconds elapsed.
These use `SandwichModel` with `loop_r=12` or `loop_r=24`.

**Evidence:** SandwichModel with R=12 builds fine (8.5M params). So the crash
is NOT during model construction. It's likely during data loading or training.

**Hypothesis:** The COMBOS experiments have `dtype: bf16` which may not be
supported on Apple Silicon CPU. Or the `seq_len_cap: 4096` and
`tokens_per_step: 16384` combination causes issues.

**Fix needed:** Debug and fix.

## Fix Plan

### Phase 1: Fix `v0-rlt` hang (high confidence)

1. Add `seq_len: 512` to `v0-rlt` in `MODEL_FIELDS` in `m2r/catalog.py`
2. Test `v0-rlt` directly with `seq-len 512` to confirm it doesn't hang
3. Verify all `v0-rlt` grid experiments complete

### Phase 2: Fix `v0-fprm` and `v0-looped-sandwich` hangs (if needed)

1. Test `v0-fprm` directly to see if it also hangs
2. If yes, add `seq_len: 512` to `v0-fprm` in `MODEL_FIELDS`
3. Test `v0-looped-sandwich` with `seq_len: 512`
4. If yes, add `seq_len: 512` to COMBOS configs

### Phase 3: Debug `lr` sweep crash (needs investigation)

1. Run `launch.py --dry-run` for a failing `lr` sweep experiment
2. Compare with a successful base experiment
3. Identify the difference in CLI args or experiment params
4. Fix the root cause

### Phase 4: Debug `v2` d_model crash (needs investigation)

1. Run `launch.py --dry-run` for `grid-v2-d_model-192`
2. Compare with successful `grid-v2-base`
3. Identify and fix the crash

### Phase 5: Debug COMBOS crash (needs investigation)

1. Run `launch.py --dry-run` for `looped-2-4-2-r12`
2. Test directly with the same params
3. Identify the crash cause
4. Fix the root cause

## Files to Modify

1. `m2r/catalog.py` — Add `seq_len: 512` to `v0-rlt` (and possibly `v0-fprm`)
2. `tinylab/bench/runners/launch.py` — Fix sweep param handling if needed
3. `tinylab/bench/experiments_grid_all.yaml` — May need regeneration after catalog fix

## Verification

After all fixes:
1. Run `make train-all` with `--total-tokens 128` (smoke test)
2. Verify all 222 experiments complete (no crashes, no hangs)
3. Verify metrics are harvested correctly for all experiments
