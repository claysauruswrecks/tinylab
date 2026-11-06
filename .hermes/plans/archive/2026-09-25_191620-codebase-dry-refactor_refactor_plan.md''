# Phase 5.5 DRY refactor review

**Repo:** `/home/hermes/workspace/private/tinylab` HEAD `e446f37`  
**Scope:** read-only review of `train.py` LAYER_VARIANTS table, launchers, YAML anchors, characterization tests.  
**Product code not edited.**

## Verdict: CLEAN

Acceptance criteria all hold. No further DRY product-code fixes required for Phase 5.5.

## Criteria

| Check | Result |
|-------|--------|
| No duplicated `build_model` all-SWA clones | PASS — 14 variants in one table + `_variant_config` |
| Imports correct | PASS — shim `from tinylab.bench.launch import main`; tests `from tinylab.bench.launch import build_train_args` |
| One real launcher | PASS — `tinylab/bench/launch.py` is the only implementation; `tinylab/bench/launch.py` is an 8-line shim |
| `LAYER_VARIANTS` 14 keys | PASS — counted at runtime |
| `pytest m2r/tests -q` | PASS — **191 passed** in 25.15s |

## LAYER_VARIANTS (14)

`v0-allswa`, `v0-allswa-4l`, `v0-allswa-3l`, `v0-allswa-2l`, `v0-allswa-2l-d128`, `v0-allswa-2l-f1024`, `v0-allswa-2l-w128`, `v0-d192`, `v0-allswa-2l-w64`, `v0-allswa-2l-w128-f1024`, `v0-allswa-3l-w128`, `v0-allswa-6l-d192`, `v0-allswa-2l-d192`, `v0-allswa-1l`

- `v0-d192` has **no** `all_swa` (mixed `layer_types` preserved).
- `v0-allswa-2l-d128` sets `d_model=128`, `d_ff=512`.
- CLI `--model` choices: `v0|v1|v2|hybrid` + `*LAYER_VARIANTS.keys()` + `v0-looped-sandwich`.
- Remaining `elif` branches are the non-clone types only (`v1`, `v2`, `hybrid`, sandwich).

## Launchers

- Real: `tinylab/bench/launch.py` (`build_train_args`, `run_experiment`, `main`).
- Shim: `tinylab/bench/launch.py` re-exports `main`.
- `search_files` found exactly one `def build_train_args`.

## YAML

- `tinylab/bench/experiments.yaml` uses `bench: &bench` + `<<: *bench`.
- **15** experiment names (same count as pre-anchor).

## Tests

- `tinylab/tests/test_build_model_variants.py` pins all 19 CLI names + all-SWA / mixed d192 / sandwich defaults.
- Suite: `uv run python -m pytest m2r/tests -q` → 191 passed.

## Residual (not blockers)

- YAML still has `window` / `dff` on a few rows; `build_train_args` does not emit `--window` / `--dff`. Those values are already baked into `LAYER_VARIANTS` for the matching `--model` names, so behavior is unchanged vs table-driven train.py.
- Shared `total_tokens: 250000` in YAML (not the 491520 from an earlier plan snippet). Out of DRY scope.

No issues to fix for this phase.
