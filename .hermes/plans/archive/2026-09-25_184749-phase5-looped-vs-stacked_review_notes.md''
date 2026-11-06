# Phase 5 Plan Review Notes

**Date:** 2026-09-25
**Plan:** 2026-09-25_184749-phase5-looped-vs-stacked.md
**Verdict:** REVISE PLAN

## Criteria

- [FAIL] All file paths exist in the repo — Modify/Test targets exist. Create targets (`bench/looping_benchmark.py`, `m2r/tests/test_looping_benchmark.py`) correctly do not exist yet.
- [PASS] Line numbers match actual source — sandwich branch, phase4_kwargs, build_model call, parse_args, sandwich ctor, YAML comment block all land on the cited code.
- [PASS] No two tasks modify the same file without merge instructions — each Modify file is owned by exactly one task (Task 1.1 is the only `train.py` editor).
- [FAIL] Verification commands are correct for this environment — `uv run` from `m2r/` is right, pytest is installed, dry-run flags exist; **expected param inequalities are false** (see Issues C1).
- [PASS] Code snippets are syntactically valid — YAML block parses; standalone Python files (Task 5.1, 6.1) `ast.parse`; insertion snippets parse after `textwrap.dedent`. Sandwich `elif` fragment is not a standalone module (expected).
- [PASS] `v0-looped-sandwich` is in `--model` choices — `train.py:935`.
- [PASS] `build_model(config, args.model, **phase4_kwargs)` — `train.py:590`. New sandwich kwargs **must** join `phase4_kwargs`.
- [PASS] Sandwich constructor still takes `prelude_layers`, `core_blocks`, `R`, `coda_layers` — `sandwich_model.py:90-96`.
- [PASS] Parent-plan "≈24 effective depth" for B is wrong — formula is `prelude + core_blocks * R + coda`. B = 2+4*12+2 = 52. C = 2+2*24+2 = 52.
- [PASS] Task 3.1 and Task 4.1 touch different `launch.py` files — package `tinylab/bench/launch.py` vs top-level `tinylab/bench/launch.py`.
- [PASS] Task 1.1 is the only task that edits `train.py`.
- [PASS] Verification commands use `uv run` from the m2r code root.
- [PASS] `parse_args()` reads `sys.argv` — `return p.parse_args()` at `train.py:1057` with no explicit argv. Task 6.1 sys.argv swap is valid.
- [PASS] `REPO_YAML = Path(__file__).resolve().parents[2] / "bench" / "experiments.yaml"` from `tinylab/tests/` resolves to `tinylab/bench/experiments.yaml`.
- [PASS] Top-level launcher verification `sys.path.insert(0, 'bench'); import launch` will not collide with `m2r.bench` — different module names (`launch` vs `m2r.bench.launch`); top-level `bench/` has no `__init__.py`.

## Line-number audit

| File | Cited | Actual | Match |
|------|-------|--------|-------|
| `tinylab/train.py` sandwich branch | 231-250 | 231-250 `elif model_type == "v0-looped-sandwich":` hardcoded 2/4/4/2, `stored_params()`, return | Y |
| `tinylab/train.py` phase4_kwargs | 544-572 | 544-572 dict build; `max_r` at 567-568; sandwich print at 570-571 | Y |
| `tinylab/train.py` build_model call | ~590 | 590 `model = build_model(config, args.model, **phase4_kwargs)` | Y |
| `tinylab/train.py` `--model` choices | ~935 | 935 includes `"v0-looped-sandwich"` | Y |
| `tinylab/train.py` parse_args end | 1051-1057 | 1051-1056 `--max-r`; 1057 `return p.parse_args()` — insert **before return**, do not replace `--max-r` | Y |
| `tinylab/model/sandwich_model.py` ctor | ~90-150 | `__init__` 90-163; signature 90-104; LoopBlock 143-150 | Y |
| `tinylab/model/core.py` `Model.__init__` | (check `stored_params`) | `Model.__init__` at 253. **No `stored_params` method on `Model`.** Count via `sum(p.numel()...)`. `ModelConfig.stored_params()` and `SandwichModel.stored_params()` exist. | Y (gotcha correct) |
| `tinylab/config.py` `ModelConfig` | — | `@dataclass` at 24; `n_layers=6`; `layer_types` mixed lin/swa default; `__post_init__` requires `len(layer_types)==n_layers` | Y |
| `tinylab/bench/experiments.yaml` | 220-226 | 220-226 comment block `# === New looping architectures` through `# - v0-rlt (Phase 12)` | Y |
| `tinylab/bench/launch.py` `build_command` | before `return cmd` | def at 48; `return cmd` at 97 | Y |
| `tinylab/bench/launch.py` `build_train_args` | before `return args` | def at 38; `return args` at 92 | Y |
| `tinylab/tests/` | list | Exists. Current tests: `test_d_ff_override.py`, `test_dataset_tokenizer_types.py`, `test_depth_sampler.py`, `test_gradient_checkpointing.py`, `test_loop_block.py`, `test_rope_looping.py`, `test_sandwich_model.py`, `test_seq_len_cap.py`, `test_unicode_tokenizer.py`, `test_v1_model.py`. No `test_looping_benchmark.py` yet. | Y |

`build_model` signature (`train.py:105`): `def build_model(config: Config, model_type: str, **kwargs)`. Already pulls `depth_sampler` / early-exit / `max_r` from kwargs at 107-111. Sandwich shape kwargs via `kwargs.get` is the right pattern.

## Issues

### C1 — critical — Task 5.1 expected output + Task 6.1 `test_looped_fewer_params_than_stacked_6`

**Location:** plan lines 420, 516-519.

**Fact (formula + `ModelConfig.stored_params()`, d_model=256, d_ff=640, vocab=16384):**

| Model | Unique SWA | Params |
|-------|------------|--------|
| A stacked-6l-allswa | 6 | 7,441,664 |
| B looped-2-4-2-r12 | 8 (2+4+2) | 8,524,034 |
| C looped-2-2-2-r24 | 6 (2+2+2) | 7,441,666 |

`B < A` is **False**. `C < A` is **False** (C = A + 2 LoopBlock α/β scalars). `C < B` is True. `eff_d` B=C=52 is True. `R` does not change stored params (True).

Existing `test_sandwich_model.py:365-368` already documents default sandwich 2+4+2 is **more** params than V0 6-layer.

Copy-paste of Task 6.1 will fail:

```python
looped = SandwichModel(..., prelude_layers=2, core_blocks=4, R=12, coda_layers=2)
assert _numel(looped) < _numel(stacked)  # 8.52M < 7.44M → FAIL
```

Task 5.1 helper **code** is fine (it only prints). The **expected output sentence** is wrong.

**Fix for plan author:**

1. Task 5.1 expected: `C params < B params`. `B` and `C` `eff_d` both 52. **Do not** require `B params < A params`. State actual order: `A ≈ C << B` (A=7,441,664; C=A+2; B=8,524,034).
2. Replace `test_looped_fewer_params_than_stacked_6` with assertions that match reality, e.g.:
   - `_numel(cmod) < _numel(b)` (already in `test_fewer_core_blocks_fewer_params`)
   - `_numel(c_looped) == _numel(stacked) + 2` (param-matched A vs C)
   - `_numel(b_looped) > _numel(stacked)` (B has 8 unique SWA vs 6)
3. Rename the test. Parent-plan "matched parameter budgets" holds for **A vs C only**, not A vs B.

Parent-plan numbers to discard alongside the depth bug: B "4.0M params" and C "2.7M params" are also wrong.

### M1 — medium — `stacked-6l-allswa` duplicates existing `allswa-6l`

**Location:** Task 2.1 YAML; existing `bench/experiments.yaml:142-155`.

`allswa-6l` already uses `model: v0-allswa` with the same dtype/seq/tokens/lr/warmup/tokenizer/data as the planned A entry.

**Fix:** Either reuse `allswa-6l` as experiment A (and point tests at that name), or keep `stacked-6l-allswa` as an alias and note the duplicate. Do not delete `allswa-6l` (constraint: keep existing all-SWA experiments). Current experiment count = 13; adding 3 → 16 (≥15 still holds if A is skipped).

### M2 — medium — Task 1.1 Files section points tests at the wrong task

**Location:** plan line 63.

Says `test_looping_benchmark.py` is "created in Task 5.1". It is created in **Task 6.1**. Task 5.1 creates `bench/looping_benchmark.py`.

**Fix:** change the Test: line to "created in Task 6.1; run after that task".

### L1 — low — Phase 0 extra-check numbering vs actual tasks

**Location:** plan line 44.

Phase 0 text says "Tasks 3.1 and 3.2". Actual tasks are **3.1** (package launcher) and **4.1** (top-level launcher). Body of the plan is correct.

**Fix:** s/3.1 and 3.2/3.1 and 4.1/.

### L2 — low — Task 6.1 does not cover the top-level launcher

Package launcher is tested. Top-level `bench/launch.py` is only covered by Task 4.1's `python -c`. Not blocking; Task 4.1 verification is sufficient if it stays.

### L3 — low — top-level launcher still ignores YAML `lr` / `warmup`

Pre-existing: `tinylab/bench/launch.py` `build_command` only appends `--lr`/`--warmup` from function args, not `exp.get("lr")`. Package launcher **does** forward them. Out of scope for this harness (no 30-step train), but host runs of A/B/C via the top-level file will silently drop YAML lr. No plan change required unless Phase 5 later uses that launcher for real runs.

### Notes that do **not** need a plan change

- `--loop-r` dest is `loop_r` (argparse hyphen→underscore). Do not use `--R`.
- Sandwich extras (`iterative_supervision`, `supervision_gamma`, Phase 4 kwargs) stay at constructor defaults when omitted. Good.
- `ModelConfig()` for sandwich is OK: SandwichModel ignores `layer_types` and always builds SWA blocks. Stacked helper correctly passes `n_layers=6` + all-swa `layer_types` so `__post_init__` length check passes.
- `phase4_kwargs` carrying sandwich shape is acceptable (plan already says so).
- Package dry-run: `python -m m2r.bench.launch --dry-run` exists (`tinylab/bench/launch.py:149-184`) and prints `build_train_args` joined with spaces (`--loop-r 12`).
- Top-level verification expects `--loop-r=24` (equals form). argparse accepts both.
- `uv` is at `/usr/local/bin/uv`; `pytest` 9.1.1 is available via `uv run`.
- Create paths do not exist yet: correct.

## Task merge conflicts

None. File ownership:

| Task | File | Mode |
|------|------|------|
| 1.1 | `tinylab/train.py` | Modify (three sites, one task) |
| 2.1 | `tinylab/bench/experiments.yaml` | Modify |
| 3.1 | `tinylab/bench/launch.py` | Modify `build_train_args` |
| 4.1 | `tinylab/bench/launch.py` | Modify `build_command` |
| 5.1 | `tinylab/bench/looping_benchmark.py` | Create |
| 6.1 | `tinylab/tests/test_looping_benchmark.py` | Create |

Do not split Task 1.1. Do not edit the other launcher in 3.1/4.1.

## Extra-check evidence (requested)

- **v0-looped-sandwich in choices:** `train.py:935` yes.
- **kwargs must join phase4_kwargs:** `train.py:590` `build_model(config, args.model, **phase4_kwargs)`. Insert sandwich keys after `max_r` (568) and before the sandwich print (570).
- **Sandwich ctor:** `prelude_layers=2, core_blocks=4, R=4, coda_layers=2` plus Phase 3/4 extras. Plan's `R=loop_r` mapping is correct.
- **Effective depth:** inner LoopBlock runs **all** `core_blocks` SWA layers per round (`_CoreBlockWrapper`). Depth = `prelude + core_blocks * R + coda`. B=52, C=52. Parent ≈24 / ≈48 is wrong.
- **Two launchers:** confirmed distinct files and insert points (`return args` L92 vs `return cmd` L97).
- **Task 1.1 only train.py:** confirmed.
- **uv from m2r code root:** matches environment.
- **sys.argv swap:** valid.
- **REPO_YAML parents[2]:** `tinylab/tests` → `m2r/m2r` → `m2r` + `bench/experiments.yaml`. Exists.
- **`import launch` after `sys.path.insert(0, 'bench')`:** loads `tinylab/bench/launch.py` as top-level `launch`. Package remains `m2r.bench.launch`. No collision.

## Verdict reason

Line numbers, paths, launcher split, CLI wiring, and depth formula are solid. **Do not implement until C1 is fixed:** the copy-paste Task 6.1 assertion and Task 5.1 expected output claim `B params < A params`, but default sandwich 2+4+2 has **8** unique SWA blocks vs stacked 6, so B is ~8.52M vs A ~7.44M. Serial SDD will red-fail after Task 6.1. Also apply M1/M2 (duplicate YAML name; Task 5.1 vs 6.1 pointer) in the same revise.
