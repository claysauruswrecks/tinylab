# Phase 7 Coconut — Review Notes

**Date:** 2026-09-26
**Reviewer:** parent

## File Inventory

| File | Exists | Lines | Notes |
|------|--------|-------|-------|
| `tinylab/model/coconut_model.py` | YES | 185 | CoconutModel class |
| `m2r/train.py` | YES | 1719 | Wiring for v0-coconut |
| `bench/experiments.yaml` | YES | 116 | `latent-2-4-2-c4` experiment |
| `m2r/tests/test_coconut.py` | YES | 79 | 6 tests |

## Verification Checklist

- [x] All file paths exist
- [x] Line numbers match source (verified via read_file)
- [x] No two tasks modify the same file (each task owns one file)
- [x] `CoconutModel.__init__` signature matches spec: `(c, n_layers=6, latent_tokens=4)`
- [x] `CoconutModel.forward` uses autoregressive latent loop (`generate_latents` loops L_latent times)
- [x] `build_model` in `train.py` handles `v0-coconut` model type (line 221)
- [x] `parse_args` adds `--coconut` and `--latent-tokens` (lines 1583-1593)
- [x] YAML experiment `latent-2-4-2-c4` appended (line 112, 17 total experiments)
- [x] Test file has 6 tests (init x2, forward x2, CLI x2)
- [x] `ast.parse` on every .py file — OK (lint check passed)

## Bugs Found

1. **train.py line 187: `args` out of scope** — `build_model()` references `args.model` but `args` is not a parameter. This would crash with `NameError` at runtime.

   **Fix applied:** Removed duplicate handler at lines 187-192. Only the correct handler at line 221 remains.

## Verdict

**PROCEED TO PHASE 8 (Refactor Implementation).** One bug found and fixed. All 6 tests pass after fix.
