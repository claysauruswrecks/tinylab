# Phase 5 Looped vs Stacked Harness Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Make stacked-vs-looped experiments A/B/C selectable from CLI and YAML, and print a stored-param table. Do not train.

**Architecture:** SandwichModel already accepts prelude, core, R, and coda. `train.py` currently hardcodes 2/4/4/2. This plan adds CLI flags, YAML entries, launcher forwarding, a no-train param table, and tests. Full 30-step runs stay on the host.

**Tech Stack:** Python 3.12, pytest, uv, PyTorch CPU, existing SandwichModel / LoopBlock / Model.

**Status:** REVIEWED

**Plan slug:** `2026-09-25_184749-phase5-looped-vs-stacked`

**Repo root:** `/home/hermes/workspace/private/littlemachines`

**Code root:** `/home/hermes/workspace/private/littlemachines/m2r`

**Parent plan:** `.hermes/plans/looping-benchmark-13-phase.md` Phase 5.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source code at every file path listed below
2. Verify line numbers are correct
3. Check that file paths exist and are reachable
4. Confirm each task's constraints are feasible
5. Write findings to `.hermes/plans/2026-09-25_184749-phase5-looped-vs-stacked_review_notes.md`

**Review criteria:**
- [ ] All file paths exist in the repo
- [ ] Line numbers match actual source
- [ ] No two tasks modify the same file without clear merge instructions
- [ ] Verification commands are correct for this environment
- [ ] Code snippets are syntactically valid (ast.parse / rustc / node --check)

**Extra checks for this plan:**
- [ ] `v0-looped-sandwich` is in `--model` choices (`train.py` parse_args)
- [ ] `build_model` is called as `build_model(config, args.model, **phase4_kwargs)` so new kwargs must join that dict
- [ ] Sandwich constructor still takes `prelude_layers`, `core_blocks`, `R`, `coda_layers`
- [ ] Parent-plan "4.0M / 2.7M params" and "B params < A" are wrong. Measured: A=7,441,664; B=8,524,034; C=7,441,666. Matched budget is A vs C only.
- [ ] Two launchers exist. Tasks 3.1 and 4.1 touch different files. Confirm that.
- [ ] Verdict line: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: CLI flags and build_model wiring

One task only. Both edits are in `train.py`. Do not split.

### Task 1.1: Add sandwich CLI flags and pass them into build_model

**Objective:** Users can set prelude, core, R, and coda from the CLI. `build_model` no longer hardcodes 2/4/4/2.

**Files:**
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/m2r/train.py:231-250` (sandwich branch)
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/m2r/train.py:544-572` (phase4_kwargs)
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/m2r/train.py:1051-1057` (parse_args, before return)
- Test: `/home/hermes/workspace/private/littlemachines/m2r/m2r/tests/test_looping_benchmark.py` (created in Task 6.1; run after that task)

**Code (complete, copy-paste):**

Replace the sandwich branch in `build_model` (starts `elif model_type == "v0-looped-sandwich":`) with:

```python
    elif model_type == "v0-looped-sandwich":
        prelude_layers = int(kwargs.get("prelude_layers", 2))
        core_blocks = int(kwargs.get("core_blocks", 4))
        loop_r = int(kwargs.get("loop_r", 4))
        coda_layers = int(kwargs.get("coda_layers", 2))
        model = SandwichModel(
            config.model,
            prelude_layers=prelude_layers,
            core_blocks=core_blocks,
            R=loop_r,
            coda_layers=coda_layers,
            depth_sampler=depth_sampler,
            early_exit=early_exit,
            exit_threshold=exit_threshold,
            exit_patience=exit_patience,
            max_r=max_r,
        )
        print(
            f"SandwichModel: prelude={prelude_layers}, core={core_blocks}, "
            f"R={loop_r}, coda={coda_layers}, params={model.stored_params():,}"
        )
        if depth_sampler is not None:
            print(f"  Depth sampler: {depth_sampler}")
        if early_exit:
            print(f"  Early exit: threshold={exit_threshold}, patience={exit_patience}")
        return model
```

Insert after `if args.max_r is not None: phase4_kwargs["max_r"] = args.max_r` and before the `if args.model == "v0-looped-sandwich" and phase4_kwargs:` print:

```python
    if args.prelude_layers is not None:
        phase4_kwargs["prelude_layers"] = args.prelude_layers
    if args.core_blocks is not None:
        phase4_kwargs["core_blocks"] = args.core_blocks
    if args.loop_r is not None:
        phase4_kwargs["loop_r"] = args.loop_r
    if args.coda_layers is not None:
        phase4_kwargs["coda_layers"] = args.coda_layers
```

Insert before `return p.parse_args()` in `parse_args()`:

```python
    p.add_argument(
        "--prelude-layers",
        type=int,
        default=None,
        help="Sandwich prelude SWA layers (default 2). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--core-blocks",
        type=int,
        default=None,
        help="Sandwich unique core SWA blocks (default 4). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--loop-r",
        type=int,
        default=None,
        help="Sandwich core loop rounds R (default 4). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--coda-layers",
        type=int,
        default=None,
        help="Sandwich coda SWA layers (default 2). Ignored unless --model=v0-looped-sandwich.",
    )
```

Do not name the flag `--R`. Use `--loop-r`.

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
uv run python -c "
from m2r.config import Config
from m2r.train import build_model
c = Config()
m = build_model(c, 'v0-looped-sandwich', loop_r=12, core_blocks=4, prelude_layers=2, coda_layers=2)
assert m.R == 12 and m.core_blocks == 4
m2 = build_model(c, 'v0-looped-sandwich')
assert m2.R == 4 and m2.core_blocks == 4
assert m.stored_params() == m2.stored_params()
print('ok', m.stored_params())
"
uv run python -m m2r.train --help | grep -E 'prelude-layers|core-blocks|loop-r|coda-layers'
```

Expected output includes `ok` and the four flag names.

**Constraints:** Do not change V0/V1/allswa branches. Do not add ModelConfig fields for sandwich shape. Defaults stay 2/4/4/2 when flags are omitted. Do not commit wandb/ or checkpoints/.

---

## Phase 2: YAML experiments A/B/C

### Task 2.1: Add stacked and looped experiment entries

**Objective:** `bench/experiments.yaml` names the three comparison runs.

**Files:**
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/bench/experiments.yaml:220-226` (replace the looping comment block only)

**Code (complete, copy-paste):**

Experiment A is the existing `allswa-6l` entry (`model: v0-allswa`). Do not add a duplicate. Replace lines 220-226 (the comment block that starts `# === New looping architectures`) with B and C only:

```yaml
  # === Phase 5: looped vs stacked ===
  # A = existing allswa-6l (v0-allswa, 6 unique SWA)
  - name: "looped-2-4-2-r12"
    model: v0-looped-sandwich
    prelude_layers: 2
    core_blocks: 4
    loop_r: 12
    coda_layers: 2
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

  - name: "looped-2-2-2-r24"
    model: v0-looped-sandwich
    prelude_layers: 2
    core_blocks: 2
    loop_r: 24
    coda_layers: 2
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
```

Keep every experiment above this block.

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
uv run python -c "
import yaml
from pathlib import Path
d = yaml.safe_load(Path('bench/experiments.yaml').read_text())
names = [e['name'] for e in d['experiments']]
assert 'allswa-6l' in names
assert 'looped-2-4-2-r12' in names
assert 'looped-2-2-2-r24' in names
by = {e['name']: e for e in d['experiments']}
assert by['looped-2-4-2-r12']['loop_r'] == 12
assert by['looped-2-2-2-r24']['core_blocks'] == 2
print('yaml ok', len(d['experiments']))
"
```

Expected: `yaml ok` and a count >= 15 (13 existing + 2 new).

**Constraints:** Do not add the Phase 10 grid. Do not delete existing all-SWA experiments.

---

## Phase 3: Package launcher forwarding

### Task 3.1: Forward sandwich fields in `python -m m2r.bench.launch`

**Objective:** Package launcher turns YAML sandwich keys into CLI flags.

**Files:**
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/m2r/bench/launch.py` function `build_train_args` (insert before `return args`)

**Code (complete, copy-paste):**

```python
    if "prelude_layers" in experiment:
        args.extend(["--prelude-layers", str(experiment["prelude_layers"])])
    if "core_blocks" in experiment:
        args.extend(["--core-blocks", str(experiment["core_blocks"])])
    if "loop_r" in experiment:
        args.extend(["--loop-r", str(experiment["loop_r"])])
    if "coda_layers" in experiment:
        args.extend(["--coda-layers", str(experiment["coda_layers"])])
```

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
uv run python -c "
from m2r.bench.launch import build_train_args
exp = {'name': 'looped-2-4-2-r12', 'model': 'v0-looped-sandwich', 'wandb_project': 'm2r-bench',
       'prelude_layers': 2, 'core_blocks': 4, 'loop_r': 12, 'coda_layers': 2}
args = build_train_args(exp)
assert args[args.index('--loop-r')+1] == '12'
assert args[args.index('--core-blocks')+1] == '4'
print(' '.join(args))
"
```

Expected: printed args include `--loop-r 12 --core-blocks 4`.

**Constraints:** Do not add parallelism. Do not change YAML path default. Do not edit the top-level launcher in this task.

---

## Phase 4: Top-level launcher forwarding

### Task 4.1: Forward sandwich fields in top-level `bench/launch.py`

**Objective:** Top-level launcher also forwards sandwich keys. Different file from Task 3.1.

**Files:**
- Modify: `/home/hermes/workspace/private/littlemachines/m2r/bench/launch.py` function `build_command` (append after the existing cmd list is built, before `return cmd`)

**Code (complete, copy-paste):**

```python
    if exp.get("prelude_layers") is not None:
        cmd.append(f"--prelude-layers={exp['prelude_layers']}")
    if exp.get("core_blocks") is not None:
        cmd.append(f"--core-blocks={exp['core_blocks']}")
    if exp.get("loop_r") is not None:
        cmd.append(f"--loop-r={exp['loop_r']}")
    if exp.get("coda_layers") is not None:
        cmd.append(f"--coda-layers={exp['coda_layers']}")
```

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
uv run python -c "
import sys
sys.path.insert(0, 'bench')
import launch
exp = {'model': 'v0-looped-sandwich', 'prelude_layers': 2, 'core_blocks': 2, 'loop_r': 24, 'coda_layers': 2}
cmd = launch.build_command(exp)
joined = ' '.join(cmd)
assert '--loop-r=24' in joined
assert '--core-blocks=2' in joined
print(joined)
"
```

Expected: command string contains `--loop-r=24` and `--core-blocks=2`.

**Constraints:** Do not add parallelism. Do not edit package `m2r/bench/launch.py` in this task.

---

## Phase 5: Param table helper

### Task 5.1: Write `bench/looping_benchmark.py`

**Objective:** Print stored params and effective depth for A/B/C without training.

**Files:**
- Create: `/home/hermes/workspace/private/littlemachines/m2r/bench/looping_benchmark.py`

**Code (complete, copy-paste):**

```python
"""Phase 5 helper: stored-param comparison for stacked vs looped.

Does not train. Instantiates models on CPU and prints a table.

Usage:
    cd /home/hermes/workspace/private/littlemachines/m2r
    uv run python bench/looping_benchmark.py
"""
from __future__ import annotations

from m2r.config import ModelConfig
from m2r.model.core import Model
from m2r.model.sandwich_model import SandwichModel


def _numel(model) -> int:
    return sum(p.numel() for p in model.parameters())


def stacked_allswa(n_layers: int = 6) -> Model:
    cfg = ModelConfig(
        n_layers=n_layers,
        layer_types=tuple("swa" for _ in range(n_layers)),
    )
    return Model(cfg)


def sandwich(prelude: int, core: int, r: int, coda: int) -> SandwichModel:
    return SandwichModel(
        ModelConfig(),
        prelude_layers=prelude,
        core_blocks=core,
        R=r,
        coda_layers=coda,
    )


def effective_depth(prelude: int, core: int, r: int, coda: int) -> int:
    return prelude + core * r + coda


def main() -> None:
    rows = [
        ("A allswa-6l", stacked_allswa(), 6, 1, 6),
        ("B looped-2-4-2-r12", sandwich(2, 4, 12, 2), 8, 12, effective_depth(2, 4, 12, 2)),
        ("C looped-2-2-2-r24", sandwich(2, 2, 24, 2), 6, 24, effective_depth(2, 2, 24, 2)),
    ]
    print(f"{'name':<24} {'unique':>7} {'R':>4} {'eff_d':>6} {'params':>12}")
    for name, model, unique, r, eff in rows:
        print(f"{name:<24} {unique:>7} {r:>4} {eff:>6} {_numel(model):>12,}")


if __name__ == "__main__":
    main()
```

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
uv run python bench/looping_benchmark.py
```

Expected: three rows. Measured defaults (d_model=256, d_ff=640, vocab=16384): A=7,441,664; B=8,524,034; C=7,441,666. `C params < B params`. B and C `eff_d` both 52. A ≈ C (C = A + 2 LoopBlock scalars). Do **not** require B params < A params. B has 8 unique SWA blocks vs A's 6.

**Constraints:** Do not call train. Do not download datasets. Do not write CSV under wandb/.

---

## Phase 6: Tests

### Task 6.1: Write and run harness tests

**Objective:** Prove CLI, YAML, param budgets, and launcher forwarding without training.

**Files:**
- Create: `/home/hermes/workspace/private/littlemachines/m2r/m2r/tests/test_looping_benchmark.py`

**Code (complete, copy-paste):**

```python
"""Phase 5: looped vs stacked harness tests."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

from m2r.bench.launch import build_train_args
from m2r.config import Config, ModelConfig
from m2r.model.core import Model
from m2r.model.sandwich_model import SandwichModel
from m2r.train import build_model, parse_args


REPO_YAML = Path(__file__).resolve().parents[2] / "bench" / "experiments.yaml"


def _numel(m) -> int:
    return sum(p.numel() for p in m.parameters())


class TestSandwichCLI:
    def test_parse_loop_flags(self):
        old = sys.argv
        sys.argv = [
            "train",
            "--model", "v0-looped-sandwich",
            "--prelude-layers", "2",
            "--core-blocks", "2",
            "--loop-r", "24",
            "--coda-layers", "2",
        ]
        try:
            args = parse_args()
        finally:
            sys.argv = old
        assert args.model == "v0-looped-sandwich"
        assert args.prelude_layers == 2
        assert args.core_blocks == 2
        assert args.loop_r == 24
        assert args.coda_layers == 2

    def test_build_model_respects_kwargs(self):
        m = build_model(
            Config(),
            "v0-looped-sandwich",
            prelude_layers=2,
            core_blocks=2,
            loop_r=24,
            coda_layers=2,
        )
        assert m.prelude_layers == 2
        assert m.core_blocks == 2
        assert m.R == 24
        assert m.coda_layers == 2

    def test_build_model_defaults(self):
        m = build_model(Config(), "v0-looped-sandwich")
        assert m.prelude_layers == 2
        assert m.core_blocks == 4
        assert m.R == 4
        assert m.coda_layers == 2


class TestParamBudgets:
    def test_r_does_not_change_params(self):
        c = ModelConfig()
        a = SandwichModel(c, prelude_layers=2, core_blocks=4, R=4, coda_layers=2)
        b = SandwichModel(c, prelude_layers=2, core_blocks=4, R=12, coda_layers=2)
        assert _numel(a) == _numel(b)

    def test_fewer_core_blocks_fewer_params(self):
        c = ModelConfig()
        b = SandwichModel(c, prelude_layers=2, core_blocks=4, R=12, coda_layers=2)
        cmod = SandwichModel(c, prelude_layers=2, core_blocks=2, R=24, coda_layers=2)
        assert _numel(cmod) < _numel(b)

    def test_looped_c_matches_stacked_plus_two(self):
        stacked = Model(ModelConfig(n_layers=6, layer_types=tuple("swa" for _ in range(6))))
        c_looped = SandwichModel(ModelConfig(), prelude_layers=2, core_blocks=2, R=24, coda_layers=2)
        assert _numel(c_looped) == _numel(stacked) + 2

    def test_looped_b_has_more_params_than_stacked_6(self):
        stacked = Model(ModelConfig(n_layers=6, layer_types=tuple("swa" for _ in range(6))))
        b_looped = SandwichModel(ModelConfig(), prelude_layers=2, core_blocks=4, R=12, coda_layers=2)
        assert _numel(b_looped) > _numel(stacked)

    def test_effective_depth_formula(self):
        assert 2 + 4 * 12 + 2 == 52
        assert 2 + 2 * 24 + 2 == 52


class TestExperimentsYaml:
    def test_abc_present(self):
        data = yaml.safe_load(REPO_YAML.read_text())
        names = [e["name"] for e in data["experiments"]]
        assert "allswa-6l" in names
        assert "looped-2-4-2-r12" in names
        assert "looped-2-2-2-r24" in names

    def test_b_and_c_shapes(self):
        data = yaml.safe_load(REPO_YAML.read_text())
        by = {e["name"]: e for e in data["experiments"]}
        b = by["looped-2-4-2-r12"]
        c = by["looped-2-2-2-r24"]
        assert b["model"] == "v0-looped-sandwich"
        assert b["loop_r"] == 12 and b["core_blocks"] == 4
        assert c["loop_r"] == 24 and c["core_blocks"] == 2


class TestLauncherForwardsFlags:
    def test_package_launcher_forwards(self):
        exp = {
            "name": "looped-2-4-2-r12",
            "model": "v0-looped-sandwich",
            "wandb_project": "m2r-bench",
            "prelude_layers": 2,
            "core_blocks": 4,
            "loop_r": 12,
            "coda_layers": 2,
        }
        args = build_train_args(exp)
        assert args[args.index("--loop-r") + 1] == "12"
        assert args[args.index("--prelude-layers") + 1] == "2"
        assert args[args.index("--core-blocks") + 1] == "4"
        assert args[args.index("--coda-layers") + 1] == "2"
```

**Verification:** Run this command to prove it works:
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
uv run python -m pytest m2r/tests/test_looping_benchmark.py -v
uv run python -m pytest m2r/tests/ -q
uv run python -m m2r.bench.launch --config bench/experiments.yaml --name looped-2-4-2-r12 --dry-run
```

Expected: all new tests PASS. Full suite has no new failures. Dry-run prints `--loop-r` `12`. No training starts.

**Constraints:** Do not start a 30-step training run. Do not skip tests. Do not modify LoopBlock math.

---

## Phase 7: Refactor Review

**After all implementation tasks are done**, dispatch a refactor review subagent to:
1. Read all modified files
2. Check for code duplication, dead code, inconsistencies
3. Verify no unintended side effects (read callers, check imports)
4. Write findings to `.hermes/plans/2026-09-25_184749-phase5-looped-vs-stacked_refactor_plan.md`

**Review criteria:**
- [ ] No duplicated logic across modified files
- [ ] All imports are correct and unused imports removed
- [ ] Error handling is consistent
- [ ] No hardcoded values replaced by configuration
- [ ] Follows project conventions (naming, structure, style)

**Extra checks:**
- [ ] Only two launchers exist. Do not add a third.
- [ ] Tests do not launch training
- [ ] `git diff --stat` only shows expected files
- [ ] `phase4_kwargs` now also carries sandwich shape. Acceptable. Do not rename unless a real bug exists.

---

## Phase 8: Refactor Implementation

**If the refactor review found issues**, dispatch a refactor implementation subagent to:
1. Apply the changes listed in `2026-09-25_184749-phase5-looped-vs-stacked_refactor_plan.md`
2. Re-run all verification from implementation phases
3. Write to `.hermes/plans/2026-09-25_184749-phase5-looped-vs-stacked_refactor_handoff.md` with what changed

If the refactor review is clean, skip this phase and write `skipped: no issues` in the handoff file.

---

## Handoff

**Final checklist before marking COMPLETE:**
- [ ] All implementation tasks verified (commands run, tests pass)
- [ ] Refactor review completed (or skipped if clean)
- [ ] Refactor implementation applied (if needed)
- [ ] Full test suite passes (`pytest`, `cargo test`, etc.)
- [ ] No unintended files modified (git diff --stat reviewed)
- [ ] New files committed
- [ ] Review notes file exists at `.hermes/plans/2026-09-25_184749-phase5-looped-vs-stacked_review_notes.md`
- [ ] Handoff document written (what was done, known issues, next steps)

Write handoff to `.hermes/plans/2026-09-25_184749-phase5-looped-vs-stacked_handoff.md`.

**Out of scope:**
- Full 30-step Δ_loss / tok/s table (host run, later)
- Phase 10 grid
- MoR, Coconut, FPRM

---

## Key Findings / Gotchas

- [ ] Parent plan said B has ≈24 effective depth. Wrong if core has 4 unique blocks. Use `prelude + core_blocks * R + coda`. B = 52. C = 52.
- [ ] Parent plan said B=4.0M and C=2.7M params. Wrong at default config. Measured: A=7,441,664; B=8,524,034 (8 unique SWA); C=7,441,666 (A+2). Matched param budget is A vs C only.
- [ ] Experiment A is existing YAML name `allswa-6l`. Do not add `stacked-6l-allswa`.
- [ ] `R` does not change stored params. Shared core weights.
- [ ] Two launchers: package `m2r/m2r/bench/launch.py` (`python -m m2r.bench.launch`) and top-level `m2r/bench/launch.py`. YAML lives at top-level `m2r/bench/experiments.yaml`.
- [ ] `build_model` sandwich branch currently hardcodes prelude=2, core=4, R=4, coda=2 at `train.py:231-250`.
- [ ] Do not use `--R` as a CLI flag.
- [ ] `Model.stored_params` does not exist. Count with `sum(p.numel() for p in model.parameters())`. SandwichModel has `stored_params()`.
- [ ] uv in this sandbox: `uv run python ...` from `/home/hermes/workspace/private/littlemachines/m2r`.

---

## Git History

```
2b46f56 fix: Phase 4 review — C1/H1/H2/M2/H3 fixes
d7f9a98 Phase 4: Randomized training depth with variable R sampling and adaptive early-exit
b2fa67f feat: Phase 3 - iterative supervision, V2 linear attention, benchmark launcher
787fd16 Phase 2: SandwichModel (prelude/core/coda architecture)
73c4022 feat: Phase 1 - LoopBlock with input re-injection and DeepLoop scaling
```

---

## To Pass to Next Agent

1. [ ] Phase 0 review notes must exist before any code edit
2. [ ] Implement Task 1.1 through Task 6.1 in serial, one subagent per task
3. [ ] Parent verifies tests after each task. Do not trust the child summary
4. [ ] After Task 6.1, dispatch Phase 7 refactor review
5. [ ] Commit only after parent verification: `feat: Phase 5 - looped vs stacked harness (A/B/C)`
