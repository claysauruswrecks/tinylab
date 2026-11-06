# Phase 0 review: codebase-dry-refactor

**Verdict: PROCEED TO PHASE 1**

Read live source. Did not edit product code.

## Extra checks

- [x] `LAYER_VARIANTS` lists every current `elif model_type == "v0-allswa..."` plus `v0-d192`
- [x] `v0-d192` does **not** force all-SWA (mixed `layer_types` stay)
- [x] `v0-allswa-2l-d128` sets `d_model=128` and `d_ff=512`
- [x] Package launcher is `tinylab/bench/launch.py`. Top-level is `tinylab/bench/launch.py`
- [x] Tests import `from tinylab.bench.launch import build_train_args` — keep that name
- [x] YAML has 15 experiments today. After anchors, still 15 names
- [x] Verdict: `PROCEED TO PHASE 1`

## Plan review criteria

- [x] All file paths exist
- [x] Line numbers match live source
- [x] No two tasks edit the same file without merge rules (Phase 4 owns both launchers)
- [x] Verify commands are `cd …/m2r` + `uv run pytest` / `python -m m2r.bench.launch`
- [x] Task 1.1 / 2.1 / 4.1 snippets parse. Task 3.1 body uses `...` on purpose — do **not** paste Ellipsis; keep current V1 and sandwich blocks

## Line numbers (live)

| Claim | Live |
|---|---|
| `train.py` 1102 lines | yes |
| `build_model` 105–290 | yes (105–290) |
| all-SWA elifs 155–288 | yes; sandwich sits **in the middle** at 231–256, not after all SWA |
| sandwich at 231 | yes |
| `phase4_kwargs` 551–605 | yes (dict 551–583, print 585–586, `build_model(..., **phase4_kwargs)` 605) |
| `--model` choices ~950 | line 950, 19 names |
| package launcher 218 lines | yes |
| top-level launcher 293 lines | yes |

`--model` names (argparse): `v0`, `v1`, `v2`, `hybrid`, 14 layer variants, `v0-looped-sandwich`. Matches Task 1.1 list.

## LAYER_VARIANTS vs elifs (14 keys)

Live elifs that become table rows (not sandwich):

1. `v0-allswa`
2. `v0-allswa-4l`
3. `v0-allswa-3l`
4. `v0-allswa-2l`
5. `v0-allswa-2l-d128` — `d_model=128`, `d_ff=512`
6. `v0-allswa-2l-f1024`
7. `v0-allswa-2l-w128`
8. `v0-d192` — `d_model=192`, `d_ff=512` only; **no** `all_swa`; default mixed `("lin","swa","swa","lin","swa","lin")`
9. `v0-allswa-2l-w64`
10. `v0-allswa-2l-w128-f1024`
11. `v0-allswa-3l-w128`
12. `v0-allswa-6l-d192`
13. `v0-allswa-2l-d192` — `d_model=192` only (no `d_ff` change; matches live)
14. `v0-allswa-1l`

`v0-looped-sandwich` stays a special branch. Do not put it in `LAYER_VARIANTS`.

`_variant_config` order (set `n_layers` then `all_swa`) matches live: `n_layers` then `layer_types = ("swa",) * n`. `ModelConfig.__post_init__` checks `len(layer_types)==n_layers` only on construct; later field sets are fine if `all_swa` always follows `n_layers` (true for this table).

## YAML (15 names)

Live names: `v0-bf16-cp`, `allswa-1l`, `allswa-2l`, `allswa-2l-w64`, `allswa-2l-w128`, `allswa-2l-f1024`, `allswa-2l-d128`, `allswa-3l`, `allswa-6l`, `v0-d192`, `allswa-2l-d192`, `allswa-6l-d192`, `v1-bf16-cp`, `looped-2-4-2-r12`, `looped-2-2-2-r24`.

Plan YAML keeps those 15. Extra keys that stay per-row: `window` / `dff` / sandwich shape / `tokenizer_type: unicode` / checkpoint+wd+clip on `v0-bf16-cp`. Package `build_train_args` still does **not** forward `window` or `dff` (same as today; model type already encodes them).

## Launchers

- Tests: `m2r/tests/test_looping_benchmark.py` line 9 `from tinylab.bench.launch import build_train_args`. Keep name.
- Package already forwards sandwich flags. Top-level has `extract_metrics` + CSV + `--steps`. Plan YAGNI: skip CSV/`--steps` unless cheap. After shim, package wins (forwards YAML `lr`/`warmup`; no `--steps`). Already in plan gotchas.

## Task notes (not blockers)

1. Task 1.1 `_model_choices` has dead `--help` / `pass` code. Hardcoded list is enough. Sandwich attrs `prelude_layers` / `core_blocks` / `R` exist. `Model.c` exists (`self.c = c`).
2. Task 3.1: keep V1 (115–148) and sandwich (232–256) verbatim. Rename `phase4_kwargs` only in `train()` (14 uses, all in that function). Print becomes `Model kwargs:`.
3. Characterization tests first, then YAML, then table, then shim.

## File overlap

- 1.1 create tests only
- 2.1 YAML only
- 3.1 `tinylab/train.py` only
- 4.1 both launchers in one task

No conflict.
