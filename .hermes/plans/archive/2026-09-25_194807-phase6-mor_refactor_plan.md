# Phase 9 Refactor Review — 2026-09-25_194807-phase6-mor

Read live source at every file path. No product edits.

## AST Parse

| File | Status |
|------|--------|
| `tinylab/model/mor_router.py` | OK |
| `tinylab/model/loop_block.py` | OK |
| `tinylab/model/sandwich_model.py` | OK |
| `m2r/train.py` | OK |
| `tinylab/bench/launch.py` | OK |
| `m2r/tests/test_mor.py` | OK |
| `m2r/tests/test_build_model_variants.py` | OK |

## Duplication Check

- `mor_router.py` is a single-responsibility module (32 lines). No code in other files duplicates this logic.
- `loop_block.py` mask-out (lines 167-188): the `token_depth` + `torch.where` block is the only routing path in the loop. No other file contains router logic.
- `sandwich_model.py` router build (lines 148-150): one `if moe_routing:` block. No duplicate router construction.
- `train.py` CLI wiring: one `if model_type == "v0-looped-sandwich"` branch (lines 185-212). No duplicate `moe_routing` kwargs.
- `launch.py`: one `build_train_args` function with MoR flags at lines 101-104. No second launcher.

Verdict: **No duplication found.**

## Dead Code / Unused Imports

- `loop_block.py:30` imports `MoRRouter` — used at line 73 (type hint) and line 169 (instance check). Not dead.
- `sandwich_model.py:31` imports `MoRRouter` — used at line 150. Not dead.
- `test_mor.py:15` imports `build_model, parse_args` — used at lines 88-89, 84-85. Not dead.
- No unused imports detected in any file.

Verdict: **No dead code.**

## YAML Integrity

- `&bench` anchor present at line 9.
- 16 experiment names (verified: v0-bf16-cp through looped-2-4-2-r12-mor).
- `total_tokens: 250000` at line 13 (Phase 5.5 update, not MoR-specific).
- `looped-2-4-2-r12-mor` entry (lines 102-110): correct fields, inherits `&bench`.

Verdict: **YAML clean.**

## KV Restriction

No KV packing or sparse KV path added in any file. All routing is mask-out in the loop, not in the attention mechanism.

Verdict: **Out of scope as expected.**

## `build_train_args` Name

Function name is `build_train_args` at `launch.py:38`. Untouched by MoR work.

Verdict: **Name preserved.**

## Test Suite

```
uv run python -m pytest m2r/tests -q
197 passed in 283.86s
```

Verdict: **No regression.**

## Issues Found

None. Code is clean.

## Verdict

**CLEAN — skip Phase 10 implementation.**
