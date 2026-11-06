# Phase 5 Refactor Review

**Date:** 2026-09-25
**Plan:** `2026-09-25_184749-phase5-looped-vs-stacked.md`
**Range:** `2b46f56..HEAD`
**Verdict:** CLEAN (skip Phase 8)

Do not edit product code. This file is review-only.

---

## Files read in full

| File | Role |
|------|------|
| `tinylab/train.py` | sandwich branch, `phase4_kwargs`, `parse_args` flags |
| `tinylab/bench/experiments.yaml` | last ~50 lines (B/C entries) |
| `tinylab/bench/launch.py` | `build_train_args` |
| `tinylab/bench/launch.py` | `build_command` |
| `tinylab/bench/looping_benchmark.py` | no-train param table |
| `tinylab/tests/test_looping_benchmark.py` | harness tests |

Also inspected: `SandwichModel.stored_params`, `git diff --stat 2b46f56..HEAD`, argparse both flag styles.

---

## Review criteria

- [x] **No duplicated logic across modified files that needs a patch.** Sandwich flag forwarding is repeated in the two launchers by design (see extra checks). Helper vs tests both construct `SandwichModel`; not a DRY violation worth merging.
- [x] **All imports are correct and unused imports removed.** No new imports in `train.py`. Helper uses `ModelConfig`, `Model`, `SandwichModel`. Tests use every import, including `Config`.
- [x] **Error handling is consistent.** Each launcher follows its own existing key-check style (`"k" in experiment` vs `exp.get(k) is not None`). No new try/except required. Invalid sandwich ints fail at argparse/`int()` the same way other CLI ints do.
- [x] **No hardcoded values that should be configuration.** Sandwich CLI defaults stay 2/4/4/2 in `kwargs.get` when flags are omitted (plan constraint: do not add `ModelConfig` fields). A/B/C shapes live in YAML for training; the helper hardcodes the same A/B/C table as specified in Task 5.1.
- [x] **Follows project conventions.** Flags named `--loop-r` (not `--R`). Sandwich kwargs join `phase4_kwargs` and pass through `build_model(..., **phase4_kwargs)`. YAML B/C copy the existing experiment field set.

---

## Extra checks

- [x] **Only two launchers exist.** Glob of `**/launch*.py` under `m2r/`:
  - `tinylab/bench/launch.py` (`python -m m2r.bench.launch`)
  - `tinylab/bench/launch.py` (top-level)
  - `bench/looping_benchmark.py` is a CPU param table, not a third launcher (no `train`, no subprocess).
- [x] **Tests do not launch training.** `test_looping_benchmark.py` has no `subprocess`, `os.system`, `train()`, or `-m m2r.train`. It calls `parse_args`, `build_model`, `SandwichModel`, YAML load, and `build_train_args`.
- [x] **`git diff --stat 2b46f56..HEAD` only shows expected files:**

```
 .../2026-09-25_184749-phase5-looped-vs-stacked.md  | 654 +++++++++++++++++++++
 ...184749-phase5-looped-vs-stacked_review_notes.md | 155 +++++
 tinylab/bench/experiments.yaml                         |  46 +-
 tinylab/bench/launch.py                                |   9 +
 tinylab/bench/looping_benchmark.py                     |  54 ++
 tinylab/bench/launch.py                            |   9 +
 tinylab/tests/test_looping_benchmark.py            | 127 ++++
 tinylab/train.py                                   |  51 +-
 8 files changed, 1092 insertions(+), 13 deletions(-)
```

Product files match Tasks 1.1–6.1. The two `.hermes/plans/` files are the SDD plan + Phase 0 notes (`61472eb`), not product code.

- [x] **`phase4_kwargs` also carries sandwich shape.** Acceptable. No bug: `build_model` already takes `**kwargs` and sandwich reads `prelude_layers` / `core_blocks` / `loop_r` / `coda_layers` from that dict. Do not rename.

---

## Flagged observations (not patches)

### Config import in tests — used

`from tinylab.config import Config, ModelConfig` is not unused. `Config()` is passed to `build_model` in `test_build_model_respects_kwargs` and `test_build_model_defaults`.

### Sandwich construction duplication — not badly DRY

`looping_benchmark.sandwich()` and `TestParamBudgets` both construct `SandwichModel(ModelConfig(), prelude_layers=..., core_blocks=..., R=..., coda_layers=...)`. Tests do not import the helper. That is normal (CLI script vs pytest). `_numel` is a one-liner in both files. Do not merge.

### Two launcher flag styles — argparse accepts both

Package launcher: `--loop-r 12` (separate argv tokens).
Top-level launcher: `--loop-r=24` (`--flag=value`).

Verified:

```
space 12 4
eq 24 2
argparse both styles OK
```

Leave as-is.

### Print label leftover

`train.py` still prints `Phase 4 kwargs: {phase4_kwargs}` when sandwich flags are set. Plan says do not rename unless a real bug exists. Not a bug.

### Weak formula test (tests only)

`test_effective_depth_formula` asserts `2 + 4 * 12 + 2 == 52` without calling `effective_depth`. Harmless; not product-code debt.

---

## Commits in range

```
692ad38 test: Phase 5 Task 6.1 - looped vs stacked harness tests
eb8b191 feat: Phase 5 Task 5.1 - looping vs stacked param table helper
c82ea31 feat: Phase 5 Task 4.1 - top-level launcher forwards sandwich flags
69299c4 feat: Phase 5 Task 3.1 - package launcher forwards sandwich flags
1ddf900 feat: Phase 5 Task 2.1 - YAML experiments B/C for looped sandwich
61472eb docs: Phase 5 SSDD plan + Phase 0 review notes
f87f0ff feat: Phase 5 Task 1.1 - sandwich CLI flags and build_model kwargs
```

Working tree clean.

---

## Patches

None.

CLEAN (skip Phase 8)
