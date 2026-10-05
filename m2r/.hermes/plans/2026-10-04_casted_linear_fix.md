---
title: Fix casted_linear / spectral_norm mutual exclusion warning
date: 2026-10-04
author: couchetard
status: draft
---

## Problem

Every training run prints: `Warning: casted_linear and spectral_norm are mutually exclusive. Using casted_linear.`

This warning appears in every log file across the repo (20+ occurrences). It is noisy and clutters output.

## Root cause

In `m2r/model/v1/config.py` lines 130-133:

```python
if self.casted_linear and self.spectral_norm:
    # Can't use both casted_linear and spectral_norm on the same layer
    # Spectral norm wraps the Linear, casted_linear replaces it
    print("Warning: casted_linear and spectral_norm are mutually exclusive. Using casted_linear.")
    self.spectral_norm = False
```

The warning prints every time both flags are True. This happens because the catalog or config sets both flags as defaults.

## Fix plan

### Phase 0: Source review

1. Read `m2r/model/v1/config.py` — understand the full config class
2. Read `m2r/catalog.py` — check if both flags are set in default config
3. Check all suite files that create V1Model configs — do they set both flags?

### Phase 1: Fix the warning

Two options:

**Option A (preferred):** Suppress the print when both flags are True. The code already handles the conflict by setting `spectral_norm = False`. Just remove the print statement.

**Option B:** Set `spectral_norm = False` by default in the catalog when `casted_linear = True`. This prevents the conflict from occurring in the first place.

Choose Option A — simpler, no catalog changes needed. The warning is not useful because the code already resolves the conflict correctly.

### Phase 2: Verify

1. Run a smoke test and confirm the warning no longer appears
2. Check that `casted_linear` still works (the fallback behavior)
3. Run the suite to confirm no regression

## Trade-offs

- Option A is minimal — one line removed
- Option B would require catalog changes but prevents the conflict upstream
- Either way, the behavior is correct (casted_linear takes precedence)

## Verification

- `pytest tests/test_v1_model.py -q` — all pass
- Smoke run produces zero casted_linear warnings
- No regression in model behavior
