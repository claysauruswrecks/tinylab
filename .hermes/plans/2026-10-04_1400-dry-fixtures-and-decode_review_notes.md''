# Phase 0 Review: DRY Fixtures and Decode Functions

**Date:** 2026-10-04
**Reviewer:** Parent agent (manual, subagent stalled)

## File Existence Status

| # | File | Exists | Notes |
|---|------|--------|-------|
| 1 | m2r/tests/conftest.py | ✅ | Has 3 existing fixtures: `coconut_config`, `coconut_model`, `model_config` — no conflict with new `config`/`mask`/`x` fixtures (different names) |
| 2 | m2r/tests/test_depth_sampler.py | ✅ | config fixture at line 32, mask at 47, x at 52 |
| 3 | m2r/tests/test_loop_block.py | ✅ | config at line 26, mask at 41, x at 46 |
| 4 | m2r/tests/test_sandwich_model.py | ✅ | config at line 27, mask at 42, x at 47 |
| 5 | m2r/tests/test_model_components.py | ✅ | 4 x _make_config at lines 33, 132, 365, 440 |
| 6 | m2r/tests/test_pua_decoding.py | ✅ | _ids_to_text_unicode at line 17, _truncate_to_first_sample at line 64 |
| 7 | m2r/train.py | ✅ | ids_to_text_unicode at line 441, ids_to_text_amx at line 524 — both module-level |
| 8 | tinylab/model/coconut_model.py | ✅ | emb at ~71, flat_bias at ~75, tied_logits at ~81 |
| 9 | tinylab/model/codi_model.py | ✅ | emb at ~80, flat_bias at ~84, tied_logits at ~90 |
| 10 | tinylab/model/lotus_model.py | ✅ | emb at ~129, flat_bias at ~133, tied_logits at ~139 |
| 11 | tinylab/model/simcot_model.py | ✅ | emb at ~91, flat_bias at ~95, tied_logits at ~101 |

## Key Findings

### truncate_to_first_sample
**NOT FOUND in train.py.** It does not exist as module-level or nested. It only exists in `test_pua_decoding.py` (line 64) as a local function.
**Plan revision needed for Task 1.3:** Instead of importing from train.py, we should either:
- (a) Extract it to train.py as a module-level function, then import
- (b) Keep it local in test_pua_decoding.py but remove the pua_to_name construction (import SPECIAL_TOKEN_PUA from data/special_tokens.py)

Option (a) is cleaner — extract to train.py alongside the other decode helpers.

### emb/flat_bias/tied_logits identity
**CONFIRMED: byte-for-byte identical across all 4 models.**
- `emb`: `return self._emb` (2 lines each)
- `flat_bias`: 4 lines each — checks `self.c.logit_bias == "none"`
- `tied_logits`: 5 lines each — calls flat_bias, matmul with emb transpose

### conftest.py fixture collision check
conftest.py has `coconut_config`, `coconut_model`, `model_config` — none conflict with `config`, `mask`, `x`. **Safe.**

### _make_config call pattern
All 4 copies use `self._make_config(**overrides)` inside test methods. After extraction to module level, all calls must change from `self._make_config()` to `_make_config()`.

## Line Number Accuracy
Plan line numbers are approximate but close. Actual locations confirmed above.

## Verdict
**PROCEED TO PHASE 1**

## Required Plan Revision
Task 1.3: `truncate_to_first_sample` does not exist in train.py. Must extract it during this task, not import pre-existing.
