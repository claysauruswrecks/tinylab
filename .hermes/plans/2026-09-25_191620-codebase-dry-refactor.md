# Codebase DRY Refactor Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Remove duplicated launchers, all-SWA `build_model` branches, and YAML experiment boilerplate before Phase 6 (MoR). Do not change model math or training behavior.

**Architecture:** Keep public CLI names. Collapse 14 copy-paste `build_model` clones into one table. Keep `python -m m2r.bench.launch` as the only launcher. Make top-level `bench/launch.py` a shim. Use YAML anchors for shared bench fields. Do not merge `sampled_loss` or LoopBlock.

**Tech Stack:** Python 3.12, pytest, uv, PyYAML anchors, existing SandwichModel / Model.

**Status:** COMPLETE

**Plan slug:** `2026-09-25_191620-codebase-dry-refactor`

**Insert point:** After Phase 5 (looped vs stacked harness, HEAD `692ad38`). Before Phase 6 MoR.

**Repo root:** `/home/hermes/workspace/private/littlemachines`

**Code root:** `/home/hermes/workspace/private/littlemachines/m2r`

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source code at every file path listed below
2. Verify line numbers are correct
3. Check that file paths exist and are reachable
4. Confirm each task's constraints are feasible
5. Write findings to `.hermes/plans/2026-09-25_191620-codebase-dry-refactor_review_notes.md`

**Review criteria:**
- [ ] All file paths exist in the repo
- [ ] Line numbers match actual source
- [ ] No two tasks modify the same file without clear merge instructions
- [ ] Verification commands are correct for this environment
- [ ] Code snippets are syntactically valid (ast.parse / rustc / node --check)

**Extra checks:**
- [ ] `LAYER_VARIANTS` table lists every current `elif model_type == "v0-allswa..."` plus `v0-d192`
- [ ] `v0-d192` does **not** force all-SWA (mixed layer_types stay)
- [ ] `v0-allswa-2l-d128` sets `d_model=128` and `d_ff=512`
- [ ] Package launcher is `m2r/m2r/bench/launch.py`. Top-level is `m2r/bench/launch.py`
- [ ] Tests import `from m2r.bench.launch import build_train_args` — that name must stay
- [ ] YAML has 15 experiments today. After anchors, still 15 names
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Characterization tests

One file. Pin current behavior before any DRY edit.

### Task 1.1: Pin every `--model` variant still builds

**Objective:** A failing-first test file lists every CLI model name and checks `build_model` returns a module.

**Files:**
- Create: `/home/hermes/workspace/private/littlemachines/m2r/m2r/tests/test_build_model_variants.py`

**Code (complete, copy-paste):**

```python
"""Pin build_model CLI names before the DRY table refactor."""
from __future__ import annotations

import torch.nn as nn

from m2r.config import Config
from m2r.train import build_model, parse_args


# Must match train.py --model choices (except we read them from argparse).
def _model_choices() -> list[str]:
    import sys
    old = sys.argv
    sys.argv = ["train", "--help"]
    try:
        # parse_args() with --help SystemExits. Read the parser instead.
        pass
    finally:
        sys.argv = old
    import argparse
    from m2r import train as train_mod
    # Rebuild the same parser by calling parse_args is messy.
    # Instead pass each known name into build_model.
    return [
        "v0", "v1", "v2", "hybrid",
        "v0-allswa", "v0-allswa-4l", "v0-allswa-3l", "v0-allswa-2l",
        "v0-allswa-2l-d128", "v0-allswa-2l-f1024", "v0-allswa-2l-w128",
        "v0-d192", "v0-allswa-2l-w64", "v0-allswa-2l-w128-f1024",
        "v0-allswa-3l-w128", "v0-allswa-6l-d192", "v0-allswa-2l-d192",
        "v0-allswa-1l", "v0-looped-sandwich",
    ]


class TestBuildModelVariants:
    def test_every_cli_name_builds(self):
        c = Config()
        for name in _model_choices():
            m = build_model(c, name)
            assert isinstance(m, nn.Module), name

    def test_allswa_6_is_all_swa(self):
        m = build_model(Config(), "v0-allswa")
        assert m.c.layer_types == tuple("swa" for _ in range(6))
        assert m.c.n_layers == 6

    def test_d192_keeps_mixed_layers(self):
        m = build_model(Config(), "v0-d192")
        assert m.c.d_model == 192
        assert "lin" in m.c.layer_types

    def test_sandwich_defaults(self):
        m = build_model(Config(), "v0-looped-sandwich")
        assert m.prelude_layers == 2 and m.core_blocks == 4 and m.R == 4
```

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
uv run python -m pytest m2r/tests/test_build_model_variants.py -v
```

Expected: all PASS against current `elif` chain (before table refactor).

**Constraints:** Do not edit `train.py` in this task. Do not train. Do not commit wandb/.

---

## Phase 2: YAML anchors

### Task 2.1: One shared bench block

**Objective:** Stop copying dtype/seq/tokens/lr/data 15 times.

**Files:**
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/bench/experiments.yaml`

**Code (complete, copy-paste):**

Replace the file contents with:

```yaml
# M2R Benchmark Experiments
# Usage:
#   python -m m2r.bench.launch
#   python -m m2r.bench.launch --name v0-bf16-cp
#   python -m m2r.bench.launch --dry-run
#
# All experiments run sequentially (L3 contention protocol).

bench: &bench
  dtype: bf16
  seq_len_cap: 4096
  seq_len: 4096
  total_tokens: 491520
  tokens_per_step: 16384
  lr: 5.0e-4
  warmup: 200
  tokenizer_type: amx_bpe
  wandb_project: m2r-bench
  data_source: huggingface
  dataset_name: littlelearner/LittleCurriculum-Chat
  dataset_config: math

experiments:

  - name: "v0-bf16-cp"
    <<: *bench
    model: v0
    use_checkpointing: true
    weight_decay: 0.1
    grad_clip: 1.0

  - name: "allswa-1l"
    <<: *bench
    model: v0-allswa-1l

  - name: "allswa-2l"
    <<: *bench
    model: v0-allswa-2l

  - name: "allswa-2l-w64"
    <<: *bench
    model: v0-allswa-2l-w64
    window: 64

  - name: "allswa-2l-w128"
    <<: *bench
    model: v0-allswa-2l-w128
    window: 128

  - name: "allswa-2l-f1024"
    <<: *bench
    model: v0-allswa-2l-f1024
    dff: 1024

  - name: "allswa-2l-d128"
    <<: *bench
    model: v0-allswa-2l-d128

  - name: "allswa-3l"
    <<: *bench
    model: v0-allswa-3l

  - name: "allswa-6l"
    <<: *bench
    model: v0-allswa

  - name: "v0-d192"
    <<: *bench
    model: v0-d192

  - name: "allswa-2l-d192"
    <<: *bench
    model: v0-allswa-2l-d192

  - name: "allswa-6l-d192"
    <<: *bench
    model: v0-allswa-6l-d192

  - name: "v1-bf16-cp"
    <<: *bench
    model: v1
    use_checkpointing: true
    tokenizer_type: unicode

  # Phase 5: looped vs stacked. A = allswa-6l
  - name: "looped-2-4-2-r12"
    <<: *bench
    model: v0-looped-sandwich
    prelude_layers: 2
    core_blocks: 4
    loop_r: 12
    coda_layers: 2

  - name: "looped-2-2-2-r24"
    <<: *bench
    model: v0-looped-sandwich
    prelude_layers: 2
    core_blocks: 2
    loop_r: 24
    coda_layers: 2
```

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
uv run python -c "
import yaml
from pathlib import Path
d = yaml.safe_load(Path('bench/experiments.yaml').read_text())
exps = d['experiments']
names = [e['name'] for e in exps]
assert len(exps) == 15, len(exps)
assert 'allswa-6l' in names and 'looped-2-4-2-r12' in names
by = {e['name']: e for e in exps}
assert by['looped-2-4-2-r12']['loop_r'] == 12
assert by['allswa-6l']['model'] == 'v0-allswa'
assert by['v1-bf16-cp']['tokenizer_type'] == 'unicode'
assert by['allswa-2l']['lr'] == 5.0e-4
print('yaml ok', names)
"
uv run python -m pytest m2r/tests/test_looping_benchmark.py::TestExperimentsYaml -v
```

Expected: `yaml ok` with 15 names. YAML tests PASS.

**Constraints:** Do not add or remove experiment names. Do not edit train.py.

---

## Phase 3: Table-driven `build_model`

One file: `train.py`. Includes rename of `phase4_kwargs` → `model_kwargs`.

### Task 3.1: Replace all-SWA elif clones with a table

**Objective:** One helper builds every layer-config variant. CLI names stay the same.

**Files:**
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/m2r/train.py` (`build_model` 105-290, `phase4_kwargs` ~551-605, `--model` choices ~950)

**Code (complete, copy-paste):**

Place this dict and helper **above** `build_model`:

```python
# Layer-config variants. Keys are --model names.
# all_swa=True replaces layer_types with n_layers copies of "swa".
# v0-d192 keeps mixed layer_types.
LAYER_VARIANTS: dict[str, dict] = {
    "v0-allswa": {"all_swa": True},
    "v0-allswa-4l": {"all_swa": True, "n_layers": 4},
    "v0-allswa-3l": {"all_swa": True, "n_layers": 3},
    "v0-allswa-2l": {"all_swa": True, "n_layers": 2},
    "v0-allswa-2l-d128": {"all_swa": True, "n_layers": 2, "d_model": 128, "d_ff": 512},
    "v0-allswa-2l-f1024": {"all_swa": True, "n_layers": 2, "d_ff": 1024},
    "v0-allswa-2l-w128": {"all_swa": True, "n_layers": 2, "window": 128},
    "v0-d192": {"d_model": 192, "d_ff": 512},
    "v0-allswa-2l-w64": {"all_swa": True, "n_layers": 2, "window": 64},
    "v0-allswa-2l-w128-f1024": {"all_swa": True, "n_layers": 2, "window": 128, "d_ff": 1024},
    "v0-allswa-3l-w128": {"all_swa": True, "n_layers": 3, "window": 128},
    "v0-allswa-6l-d192": {"all_swa": True, "n_layers": 6, "d_model": 192, "d_ff": 512},
    "v0-allswa-2l-d192": {"all_swa": True, "n_layers": 2, "d_model": 192},
    "v0-allswa-1l": {"all_swa": True, "n_layers": 1},
}


def _variant_config(base: ModelConfig, spec: dict) -> ModelConfig:
    cfg = ModelConfig(**vars(base))
    if "n_layers" in spec:
        cfg.n_layers = spec["n_layers"]
    if spec.get("all_swa"):
        cfg.layer_types = tuple("swa" for _ in range(cfg.n_layers))
    for key in ("d_model", "d_ff", "window"):
        if key in spec:
            setattr(cfg, key, spec[key])
    return cfg
```

Replace the body of `build_model` after the sandwich kwargs reads (`depth_sampler` … `max_r`) with:

```python
    if model_type == "v0":
        return Model(config.model)
    if model_type == "v1":
        # keep the existing V1Config block unchanged (lines 115-148)
        ...
    if model_type == "v2":
        return V2Model(config.model)
    if model_type == "hybrid":
        return HybridModel(config.model)
    if model_type == "v0-looped-sandwich":
        # keep the existing sandwich block (prelude/core/loop_r/coda kwargs)
        ...
    if model_type in LAYER_VARIANTS:
        cfg = _variant_config(config.model, LAYER_VARIANTS[model_type])
        print(f"{model_type}: layers={cfg.layer_types}, d_model={cfg.d_model}, d_ff={cfg.d_ff}, window={cfg.window}")
        return Model(cfg)
    raise ValueError(f"Unknown model type: {model_type}")
```

Keep the current V1 block and sandwich block text. Do not rewrite V1.

`--model` choices (line 950) become:

```python
        choices=["v0", "v1", "v2", "hybrid", *LAYER_VARIANTS.keys(), "v0-looped-sandwich"],
```

Rename `phase4_kwargs` → `model_kwargs` everywhere in `train()`. Same dict, new name. Print string: `print(f"Model kwargs: {model_kwargs}")`.

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
python3 -c "import ast; ast.parse(open('m2r/train.py').read()); print('ast ok')"
uv run python -m pytest m2r/tests/test_build_model_variants.py m2r/tests/test_looping_benchmark.py -v
```

Expected: `ast ok`. All those tests PASS. `v0-d192` still has a `lin` layer. Sandwich defaults still 2/4/4/2.

**Constraints:** Do not change LoopBlock or SandwichModel. Do not add CUDA. Do not delete CLI names. Do not edit launchers in this task.

---

## Phase 4: One launcher

This task owns **both** launcher files. Do not split.

### Task 4.1: Package launcher is source of truth. Top-level is a shim.

**Objective:** Stop forwarding sandwich flags in two files. Keep `build_train_args` name.

**Files:**
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/m2r/bench/launch.py`
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/bench/launch.py` (replace with shim)

**Code (complete, copy-paste):**

Keep `build_train_args` in the package file as it is after Task 3.1 (sandwich keys already forwarded).

Copy `extract_metrics` from top-level `m2r/bench/launch.py` (function starting `def extract_metrics`) into the package file.

In package `main()`, after a successful run, if you already print a summary, also write CSV as the top-level file does (`/tmp/benchmark_results.csv`). If adding CSV is more than 40 lines, skip CSV in this task and only shim. **YAGNI:** metrics CSV is not required for Phase 6. Prefer the shim. Do not port `--steps` overrides unless they already exist on the package parser.

Replace **entire** top-level `/home/hermes/workspace/private/littlemachines/m2r/bench/launch.py` with:

```python
"""Shim. Use: uv run python -m m2r.bench.launch

Kept so old docs that say `python bench/launch.py` still start the package launcher.
"""
from m2r.bench.launch import main

if __name__ == "__main__":
    main()
```

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
python3 -c "import ast; ast.parse(open('m2r/bench/launch.py').read()); ast.parse(open('bench/launch.py').read()); print('ast ok')"
uv run python -m m2r.bench.launch --config bench/experiments.yaml --name looped-2-4-2-r12 --dry-run
uv run python -m pytest m2r/tests/test_looping_benchmark.py::TestLauncherForwardsFlags -v
```

Expected: dry-run still prints `--loop-r 12`. Launcher test PASS. No training.

**Constraints:** Do not add a third launcher. Do not add parallelism. Do not delete `build_train_args`.

---

## Phase 5: Refactor Review

**After all implementation tasks are done**, dispatch a refactor review subagent to:
1. Read all modified files
2. Check for code duplication, dead code, inconsistencies
3. Verify no unintended side effects (read callers, check imports)
4. Write findings to `.hermes/plans/2026-09-25_191620-codebase-dry-refactor_refactor_plan.md`

**Review criteria:**
- [ ] No duplicated logic across modified files
- [ ] All imports are correct and unused imports removed
- [ ] Error handling is consistent
- [ ] No hardcoded values replaced by configuration
- [ ] Follows project conventions (naming, structure, style)
- [ ] Only one real launcher remains
- [ ] `LAYER_VARIANTS` has 14 keys (all former elif clones)
- [ ] Full `pytest m2r/tests/ -q` still green

---

## Phase 6: Refactor Implementation

**If the refactor review found issues**, dispatch a refactor implementation subagent to:
1. Apply the changes listed in `2026-09-25_191620-codebase-dry-refactor_refactor_plan.md`
2. Re-run all verification from implementation phases
3. Write to `.hermes/plans/2026-09-25_191620-codebase-dry-refactor_refactor_handoff.md` with what changed

If clean, write `skipped: no issues` in that handoff file.

---

## Handoff

**Final checklist before marking COMPLETE:**
- [ ] All implementation tasks verified (commands run, tests pass)
- [ ] Refactor review completed (or skipped if clean)
- [ ] Refactor implementation applied (if needed)
- [ ] Full test suite passes (`pytest m2r/tests/ -q`)
- [ ] No unintended files modified (git diff --stat reviewed)
- [ ] New files committed
- [ ] Review notes file exists at `.hermes/plans/2026-09-25_191620-codebase-dry-refactor_review_notes.md`
- [ ] Handoff document written (what was done, known issues, next steps)

Write handoff to `.hermes/plans/2026-09-25_191620-codebase-dry-refactor_handoff.md`.

Next after this plan: Phase 6 MoR in `.hermes/plans/looping-benchmark-13-phase.md`.

---

## Key Findings / Gotchas

- [ ] Two launchers today: package `m2r/m2r/bench/launch.py` (`python -m m2r.bench.launch`) and top-level `m2r/bench/launch.py`. Sandwich flags were added to both in Phase 5.
- [ ] Top-level launcher drops YAML `lr` / `warmup` unless CLI overrides. Package launcher forwards them. After merge, package behavior wins.
- [ ] `build_model` has 14 nearly identical `ModelConfig(**vars(config.model))` clones (all-SWA + `v0-d192`) at train.py 155-288.
- [ ] `v0-d192` is mixed lin/swa. Do not set `all_swa` for it.
- [ ] YAML copies the same 11 keys on every experiment. 15 experiments now.
- [ ] `phase4_kwargs` also carries sandwich shape. Rename to `model_kwargs`.
- [ ] Do not DRY `SandwichModel.sampled_loss` vs `Model.sampled_loss` in this plan (high risk, not needed for MoR).
- [ ] Do not change LoopBlock math.
- [ ] Parent 15-phase plan still says B=4.0M params. Measured B=8,524,034. Out of scope here.

---

## Git History

```
692ad38 test: Phase 5 Task 6.1 - looped vs stacked harness tests
eb8b191 feat: Phase 5 Task 5.1 - looping vs stacked param table helper
c82ea31 feat: Phase 5 Task 4.1 - top-level launcher forwards sandwich flags
69299c4 feat: Phase 5 Task 3.1 - package launcher forwards sandwich flags
1ddf900 feat: Phase 5 Task 2.1 - YAML experiments B/C for looped sandwich
61472eb docs: Phase 5 SSDD plan + Phase 0 review notes
f87f0ff feat: Phase 5 Task 1.1 - sandwich CLI flags and build_model kwargs
2b46f56 fix: Phase 4 review — C1/H1/H2/M2/H3 fixes
```

---

## To Pass to Next Agent

1. [ ] Phase 0 review notes must exist before any code edit
2. [ ] Task 1.1 characterization tests first (they must pass on current elifs)
3. [ ] Then YAML, then train.py table, then launcher shim
4. [ ] Parent verifies pytest after each task
5. [ ] After handoff, start looping Phase 6 (MoR) — not before
