# Catalog Single Source Implementation Plan

> **For Hermes:** Use serial-subagent-workflow skill to implement this plan task-by-task. One file per task. Parent verifies, then commits. Do not prune model families.

**Goal:** One Python catalog defines every trainable model, its tokenizer, its sweep axes, and its components. Grids, smokes, and benches read that catalog. Old YAML files are archived only after the generator covers their unique axes.

**Architecture:** Add `m2r/catalog.py`. It is the only place that names a model family, a tokenizer rule, a sweep axis, or a component. `train.py` reads it for CLI choices and the tokenizer guard. `launch.py` builds experiment rows from a profile (`smoke` or `grid`). Checked-in YAML is generated output, not a second definition. Suites keep their timing code, but the component name list comes from the catalog.

**Tech Stack:** Python 3.14, PyTorch, PyYAML, pytest. Repo root: `/Users/couchetard/openagent-workspace/private/littlemachines`. Package path: `m2r/`.

**Status:** PLAN. No product code in this file's commit.

**Slug:** `2026-10-03_175351-catalog-single-source`

---

## Board trade-off

The public grid cannot be a hand-copied YAML file. Seven YAML files and three Python lists already disagree. A release that launches `experiments_grid_all.yaml` will fail on start for every `v0-allswa*`, `v0-d192`, `v0-coconut`, and `v0-looped-sandwich` row, because those rows set `amx_bpe` and the guard only allows `amx_bpe` for `v0`, `v0-fprm`, and `v0-rlt`.

The fix is one catalog. Smoke at 1M tokens is the release gate. The full grid stays, but it is generated. We do not delete sweep coverage to make the file smaller.

---

## Phase 0 — source review (live, 2026-10-03)

Do not treat older plans or the wiki as the model list. These line numbers were read from disk.

### Where a model name is defined today

| Site | Path | What it owns | Drift |
|---|---|---|---|
| Layer variants | `m2r/train.py:128-143` | `v0-allswa*` and `v0-d192` only | Not used by YAML generators |
| Registry | `m2r/train.py:162-347` | Factories for v0, v1, v2, hybrid, sandwich, coconut, fprm, rlt, lotus, codi, simcot, composition | CLI list is a second copy |
| CLI choices | `m2r/train.py:1981-1984` | Hand list plus `LAYER_VARIANTS.keys()` | Omits composed models |
| Tokenizer auto-select | `m2r/train.py:1290-1297` | `v0` and `v0-fprm` get `amx_bpe`. All other names get `unicode` | Misses `v0-rlt` and every v0 variant |
| Tokenizer guard | `m2r/train.py:1299-1310` | Allows `amx_bpe` only for `v0`, `v0-fprm`, `v0-rlt` | Rejects legal BPE variants |
| Launcher | `m2r/bench/runners/launch.py:39-180` | Copies YAML keys to CLI flags. Does not check the guard | Dry-run cannot catch the guard bug |
| Suite list | `m2r/bench/runners/grid.py:74-93` | 18 suite keys | Separate from training YAML |
| Component names | `m2r/bench/suites/component_benchmarks.py:16-17` and `four_axis_component.py:20-41` | Two hardcoded lists | GLU-MLP in suite 14 is a local class, not `m2r.model.mlp` |
| Smoke YAML | `m2r/bench/experiments_smoke.yaml` | 3 rows: v0, v1, v0-rlt at 1_000_000 tokens | Not every family |

### Trainable families that use `ModelConfig` (vocab 16384, AMX BPE)

Confirmed in `m2r/config.py:52-53` and the factories in `m2r/train.py`:

- `v0` — `Model(config.model)` at line 175
- `v0-allswa*` and `v0-d192` — `Model(cfg)` at line 346
- `v0-looped-sandwich` — `SandwichModel(config.model, ...)` at line 238
- `v0-coconut` — `CoconutModel(config.model, ...)` at line 267
- `v0-fprm` — `FPRMModel(config.model, ...)` at line 282
- `v0-rlt` — `RLTModel(config.model, ...)` at line 293

These names must use `amx_bpe`. A prefix rule is safer than a 3-name tuple: if the registry key is `v0` or starts with `v0-`, tokenizer is `amx_bpe`.

### Trainable families that must use `unicode`

Factories at `m2r/train.py:178-335`: `v1`, `v2`, `hybrid`, `lotus`, `codi`, `simcot`, `composition`.

### Classes that exist but are not in `MODEL_REGISTRY`

Read from `m2r/model/*.py`. Do not add them to the training grid in this plan. Mark them `trainable=False` so a forward smoke can see them later.

- `BestBlockModel` in `m2r/model/best_block_model.py:140`
- `ChainPoolModel` in `m2r/model/chain_pool_model.py:115`
- `SpecRouterModel` in `m2r/model/spec_router_model.py:86`
- `UltraModel` in `m2r/model/ultra_model.py:145`

### YAML inventory (do not edit these until the generator exists)

| File | Rows | Unique content to keep |
|---|---|---|
| `m2r/bench/experiments_grid.yaml` | 270 | `d_model` 256 and 512, `window` 256, coconut `latent_tokens` 2/4/8, sandwich prelude/core/loop/coda grid, `reasoning_mode`, `self_play_curriculum` |
| `m2r/bench/experiments_grid_lr.yaml` | 242 | `lr` in {0.0001, 0.0003, 0.001} |
| `m2r/bench/experiments_grid_all.yaml` | 74 | All current families, including lotus, codi, simcot, composition, fprm |
| `m2r/bench/experiments.yaml` | 17 | `dtype`, `seq_len_cap`, `tokens_per_step`, `use_checkpointing`, sandwich `moe_routing` |
| `m2r/bench/experiments_rlt_grid.yaml` | 6 | RLT `encoder_layers`/`decoder_layers` pairs include 1+2. `experiments_grid_all.yaml` has 1+1 and 2+2 only |
| `m2r/bench/experiments_smoke.yaml` | 3 | 1_000_000 token budget, seq_len 1024 |
| `m2r/bench/experiments_train_single.yaml` | 1 | One model, keep as a manual override example |

Shared data path in the new grid YAML:

`data_file: ~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet`

`data_source: local`

### Components that suites already time

Suite 14 (`component_benchmarks.py`): SWA `Block`, `LinearAttentionBlock`, a local GLU-MLP, `RMSNorm`, `ScalarRMSNorm`.

Suite 16 (`four_axis_component.py`): `BottleneckFFN`, `QKNorm`, `CastedLinear`, `VectorizedLinearAttention`, `BandedSlidingWindowAttention`, spectral-normed linear, `ScalarRMSNorm`, `PoolAttention`, `MoRRouter`, `LoopBlock`, `AdaptiveSoftmaxHead`. Import of `SlidingWindowAttention` is present. The docstring says 11 components.

Model modules with no suite row yet: `rope.py`, `moe.py`, `depth_sampler.py`, `sliding_window_cache.py`, `lin_attn.py`, `iterative_supervision.py`, `swa.py`. This plan records them in the catalog. It does not invent new timing loops in the first pass. A later task adds a forward call only for modules that already have a public class.

### Release gate

`python -m m2r.bench.runners.launch --config m2r/bench/experiments_smoke.yaml --dry-run` must print one row per trainable family, tokenizer `amx_bpe` for every `v0` / `v0-*` name, tokenizer `unicode` for every other trainable name, and `total_tokens: 1000000`.

Do not start the 20M or 100M grid in this plan.

---

## Execution tracking

| Phase | Status | Commit |
|---|---|---|
| Plan | IN PROGRESS | this file |
| Phase 0 notes | done in this file | — |
| Task 1 catalog module | NOT STARTED | — |
| Task 2 catalog tests | NOT STARTED | — |
| Task 3 train guard | NOT STARTED | — |
| Task 4 CLI choices | NOT STARTED | — |
| Task 5 launch profiles | NOT STARTED | — |
| Task 6 smoke YAML | NOT STARTED | — |
| Task 7 grid YAML | NOT STARTED | — |
| Task 8 archive old YAML | NOT STARTED | — |
| Task 9 component name test | NOT STARTED | — |

---

## Catalog contract

Create `m2r/catalog.py`. Other files import it. They do not copy these tuples.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Family:
    name: str
    tokenizer: str  # "amx_bpe" or "unicode"
    trainable: bool = True


# Order is the smoke order and the CLI order.
FAMILIES: tuple[Family, ...] = (
    Family("v0", "amx_bpe"),
    Family("v0-allswa", "amx_bpe"),
    Family("v0-allswa-1l", "amx_bpe"),
    Family("v0-allswa-2l", "amx_bpe"),
    Family("v0-allswa-2l-d128", "amx_bpe"),
    Family("v0-allswa-2l-d192", "amx_bpe"),
    Family("v0-allswa-2l-f1024", "amx_bpe"),
    Family("v0-allswa-2l-w128", "amx_bpe"),
    Family("v0-allswa-2l-w128-f1024", "amx_bpe"),
    Family("v0-allswa-2l-w64", "amx_bpe"),
    Family("v0-allswa-3l", "amx_bpe"),
    Family("v0-allswa-3l-w128", "amx_bpe"),
    Family("v0-allswa-4l", "amx_bpe"),
    Family("v0-allswa-6l-d192", "amx_bpe"),
    Family("v0-d192", "amx_bpe"),
    Family("v0-coconut", "amx_bpe"),
    Family("v0-fprm", "amx_bpe"),
    Family("v0-looped-sandwich", "amx_bpe"),
    Family("v0-rlt", "amx_bpe"),
    Family("v1", "unicode"),
    Family("v2", "unicode"),
    Family("hybrid", "unicode"),
    Family("lotus", "unicode"),
    Family("codi", "unicode"),
    Family("simcot", "unicode"),
    Family("composition", "unicode"),
    Family("best-block", "unicode", trainable=False),
    Family("chain-pool", "unicode", trainable=False),
    Family("spec-router", "unicode", trainable=False),
    Family("ultra", "unicode", trainable=False),
)

# Axes copied from experiments_grid.yaml, experiments_grid_lr.yaml,
# experiments.yaml, and experiments_rlt_grid.yaml. Do not invent new values.
AXES: dict[str, tuple] = {
    "n_layers": (1, 2, 3, 4, 6),
    "d_model": (128, 192, 256, 512),
    "window": (64, 128, 256),
    "d_ff": (512, 1024),
    "latent_tokens": (2, 4, 8),
    "lr": (0.0001, 0.0003, 0.001),
    "readout": ("tied", "factorized"),
    "encoder_layers": (1, 2),
    "decoder_layers": (1, 2),
}

# Which axes a generated grid may cross for that family.
# Smoke profile ignores this table and emits one row per trainable family.
FAMILY_AXES: dict[str, tuple[str, ...]] = {
    "v0": ("n_layers", "d_model", "window", "lr"),
    "v1": ("n_layers", "d_model", "window", "d_ff", "lr"),
    "v2": ("n_layers", "d_model", "d_ff", "lr"),
    "hybrid": ("n_layers", "d_model", "window", "d_ff"),
    "v0-coconut": ("n_layers", "d_model", "latent_tokens"),
    "v0-looped-sandwich": ("n_layers", "d_model"),
    "v0-rlt": ("readout", "encoder_layers", "decoder_layers"),
    "lotus": ("n_layers", "window"),
    "codi": ("n_layers", "window"),
    "simcot": ("n_layers", "window"),
    "composition": ("n_layers", "window"),
}

# Names already present in suite 14 or suite 16. Do not add a timer here.
COMPONENTS: tuple[str, ...] = (
    "swa_block",
    "linear_attention_block",
    "rmsnorm",
    "scalar_rmsnorm",
    "bottleneck_ffn",
    "qk_norm",
    "casted_linear",
    "vectorized_linear_attention",
    "banded_swa",
    "spectral_normed_linear",
    "pool_attention",
    "mor_router",
    "loop_block",
    "adaptive_softmax_head",
)

SMOKE_TOKENS = 1_000_000
SMOKE_SEQ_LEN = 1024


def family_by_name(name: str) -> Family:
    for family in FAMILIES:
        if family.name == name:
            return family
    raise KeyError(name)


def trainable_names() -> tuple[str, ...]:
    return tuple(f.name for f in FAMILIES if f.trainable)


def tokenizer_for(name: str) -> str:
    return family_by_name(name).tokenizer


def uses_bpe(name: str) -> bool:
    return tokenizer_for(name) == "amx_bpe"
```

Layer-variant names stay in `train.py` `LAYER_VARIANTS` for this plan. The catalog names them so the guard and the smoke YAML agree with the CLI. A later plan can move `LAYER_VARIANTS` into the catalog. Do not move it in Task 1. Two writers in one task will race.

---

### Task 1: Add the catalog module

**Objective:** Create the single definition file. Do not import it yet.

**Files:**
- Create: `m2r/catalog.py`
- Do not modify any other file.

**Step 1:** Write `m2r/catalog.py` with the contract above. No torch import.

**Step 2:** Compile check.

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
.venv/bin/python -m py_compile m2r/catalog.py
```

Expected: exit 0. If `.venv` is missing, use `python3 -m py_compile m2r/catalog.py`.

**Step 3:** Commit.

```bash
git add m2r/catalog.py
git commit -m "feat: add model catalog as the single name list"
```

---

### Task 2: Lock the tokenizer rule with tests

**Objective:** A test fails if a `v0` / `v0-*` family is not `amx_bpe`, or if any other trainable family is not `unicode`.

**Files:**
- Create: `m2r/tests/test_catalog.py`
- Do not modify `m2r/catalog.py` unless the test shows a typo in Task 1.

**Step 1:** Write the test.

```python
from m2r.catalog import FAMILIES, trainable_names, tokenizer_for, COMPONENTS, AXES


def test_every_v0_name_uses_bpe():
    for family in FAMILIES:
        if family.name == "v0" or family.name.startswith("v0-"):
            assert family.tokenizer == "amx_bpe", family.name


def test_non_v0_trainable_uses_unicode():
    for name in trainable_names():
        if name == "v0" or name.startswith("v0-"):
            continue
        assert tokenizer_for(name) == "unicode"


def test_smoke_names_cover_registry_and_layer_variants():
    names = set(trainable_names())
    required = {
        "v0", "v1", "v2", "hybrid", "v0-coconut", "v0-fprm",
        "v0-looped-sandwich", "v0-rlt", "lotus", "codi",
        "simcot", "composition", "v0-allswa", "v0-d192",
    }
    assert required <= names


def test_axes_keep_old_grid_values():
    assert 256 in AXES["d_model"]
    assert 512 in AXES["d_model"]
    assert 256 in AXES["window"]
    assert 0.0001 in AXES["lr"]
    assert 0.001 in AXES["lr"]
    assert (1, 2) == AXES["encoder_layers"]


def test_component_list_is_unique():
    assert len(COMPONENTS) == len(set(COMPONENTS))
    assert "loop_block" in COMPONENTS
    assert "banded_swa" in COMPONENTS
```

**Step 2:** Run it.

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
.venv/bin/python -m pytest m2r/tests/test_catalog.py -q
```

Expected: 5 passed.

**Step 3:** Commit.

```bash
git add m2r/tests/test_catalog.py
git commit -m "test: lock catalog tokenizer and axis rules"
```

---

### Task 3: Point the train guard at the catalog

**Objective:** `train.py` stops using the 3-name tuple. Every catalog trainable name gets the catalog tokenizer.

**Files:**
- Modify: `m2r/train.py` only. Lines 1290-1310 today.

**Step 1:** Add the import next to the other `m2r` imports (after line 112).

```python
from m2r.catalog import tokenizer_for, trainable_names
```

**Step 2:** Replace the auto-select block and the guard. Keep the surrounding seed lines.

```python
    # Tokenizer comes from the catalog. Do not keep a second name list here.
    if args.model not in trainable_names():
        raise ValueError(
            f"Model {args.model!r} is not in the catalog. "
            "Add it to m2r/catalog.py before training."
        )
    required = tokenizer_for(args.model)
    if args.tokenizer_type is None:
        args.tokenizer_type = required
        print(f"Tokenizer: auto-selected {required!r} for model {args.model!r}")
    elif args.tokenizer_type != required:
        raise ValueError(
            f"Model {args.model!r} requires {required!r} tokenizer, "
            f"got {args.tokenizer_type!r}. See m2r/catalog.py."
        )
```

**Step 3:** The old strings `v0_models = ("v0", "v0-fprm", "v0-rlt")` must be gone.

```bash
grep -n "v0_models" m2r/train.py
```

Expected: no matches.

**Step 4:** Smoke the guard without a training run. Use a 3-line Python check that imports the function only if it does not pull torch for too long. Prefer the existing train import if it is already the project pattern. If import of `train.py` is heavy, run this instead:

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
.venv/bin/python -c "from m2r.catalog import tokenizer_for; assert tokenizer_for('v0-allswa')=='amx_bpe'; assert tokenizer_for('v1')=='unicode'; print('ok')"
```

Expected: `ok`

Then run the catalog tests again.

**Step 5:** Commit.

```bash
git add m2r/train.py
git commit -m "fix: tokenizer guard reads the catalog, including v0 variants"
```

---

### Task 4: CLI choices come from the catalog

**Objective:** `parse_args` no longer has a hand-written model list.

**Files:**
- Modify: `m2r/train.py` line 1983 only, plus the import if Task 3 did not add `trainable_names`.

**Step 1:** Replace the choices list.

```python
        choices=list(trainable_names()),
```

`LAYER_VARIANTS` stays. The catalog already names those variants, so the CLI still accepts them.

**Step 2:** Confirm both lists match.

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
.venv/bin/python -c "
from m2r.catalog import trainable_names
from m2r.train import LAYER_VARIANTS
names = set(trainable_names())
missing = set(LAYER_VARIANTS) - names
print('missing', sorted(missing))
assert not missing
print('ok', len(names))
"
```

Expected: `missing []` and `ok` plus the trainable count.

**Step 3:** Commit.

```bash
git add m2r/train.py
git commit -m "refactor: train CLI model choices come from the catalog"
```

---

### Task 5: Launcher can emit a smoke profile

**Objective:** `launch.py` can build the 1M smoke rows from the catalog. YAML on disk is still accepted.

**Files:**
- Modify: `m2r/bench/runners/launch.py` only.

**Step 1:** Read `main()` at line 277 before editing. Add a function. Do not change `build_train_args`.

```python
def smoke_config() -> dict:
    """One 1M-token row per trainable catalog family."""
    from m2r.catalog import FAMILIES, SMOKE_SEQ_LEN, SMOKE_TOKENS

    experiments = []
    for family in FAMILIES:
        if not family.trainable:
            continue
        experiments.append({
            "name": f"smoke-{family.name}",
            "model": family.name,
            "tokenizer_type": family.tokenizer,
            "total_tokens": SMOKE_TOKENS,
            "seq_len": SMOKE_SEQ_LEN,
        })
    return {"experiments": experiments}
```

**Step 2:** In `main()`, add `--profile` with choices `yaml` (default) and `smoke`. When `smoke`, ignore `--config` and use `smoke_config()`. Dry-run must still work.

**Step 3:** Dry-run.

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
.venv/bin/python -m m2r.bench.runners.launch --profile smoke --dry-run
```

Expected: one block per trainable family. Every `v0` and `v0-*` block contains `--tokenizer-type amx_bpe`. Every other block contains `--tokenizer-type unicode`. Every block contains `--total-tokens 1000000`.

If dry-run exits because `data_source` is missing, pass the same local parquet the current smoke YAML uses, or set that path as the smoke profile default. Do not point smoke at a new dataset.

**Step 4:** Commit.

```bash
git add m2r/bench/runners/launch.py
git commit -m "feat: smoke profile emits one 1M row per catalog family"
```

---

### Task 6: Replace the 3-row smoke YAML

**Objective:** `experiments_smoke.yaml` is generated from the catalog so a hand edit cannot drop a family.

**Files:**
- Modify: `m2r/bench/experiments_smoke.yaml` only.

**Step 1:** Generate it with a short script that calls `smoke_config()` and writes YAML. Keep the existing `data_source`, `data_file`, and `wandb_project: m2r-smoke-test` from the current file.

**Step 2:** Dry-run the file, not only the profile.

```bash
.venv/bin/python -m m2r.bench.runners.launch --config m2r/bench/experiments_smoke.yaml --dry-run
```

Expected: same tokenizer rule as Task 5. Row count equals `len(trainable_names())`.

**Step 3:** Commit.

```bash
git add m2r/bench/experiments_smoke.yaml
git commit -m "test: smoke yaml covers every trainable catalog family at 1M tokens"
```

---

### Task 7: Generate the full grid from catalog axes

**Objective:** `experiments_grid_all.yaml` is generated. It keeps the unique axes from the old files. It does not keep disabled rows.

**Files:**
- Modify: `m2r/bench/experiments_grid_all.yaml` only.
- Add the generator function to `m2r/catalog.py` only if Task 1 did not include it. If both files must change, do catalog first in this task and YAML second as Task 7b. Do not edit both in one subagent dispatch.

Generator rules:

- One baseline row per trainable family at `n_layers=2`, `d_model=128`, `window=64`, `lr=0.0003`, `total_tokens=20000000`, `seq_len=4096`.
- Extra rows only for axes listed in `FAMILY_AXES` for that family.
- Do not cross every axis with every other axis in v1. That product is `5 * 4 * 3 * 2 * 3 = 360` rows for v1 alone. Emit one-axis slices from the baseline, plus the pairs that already exist in `experiments_grid.yaml` for v0, v1, v2, coconut, and sandwich.
- RLT rows must include encoder/decoder pairs `(1,1)`, `(1,2)`, `(2,1)`, `(2,2)` and readout `tied` and `factorized`. That is the `experiments_rlt_grid.yaml` set plus the missing `(2,1)` pair. The missing pair is a real gap, not a new axis value.
- Tokenizer on every row comes from `tokenizer_for(model)`.
- Copy `data_source` and `data_file` from the current `experiments_grid_all.yaml` header.

**Step 1:** Add `iter_grid_rows()` to `m2r/catalog.py` in its own commit if the function is new.

**Step 2:** Write the YAML from that function. Then run:

```bash
.venv/bin/python - << 'PY'
import yaml
from m2r.catalog import tokenizer_for, trainable_names
cfg = yaml.safe_load(open("m2r/bench/experiments_grid_all.yaml"))
rows = cfg["experiments"]
names = {r["model"] for r in rows}
assert set(trainable_names()) <= names
bad = [r["name"] for r in rows if r["tokenizer_type"] != tokenizer_for(r["model"])]
assert not bad, bad[:5]
print("rows", len(rows), "families", len(names))
PY
```

Expected: exit 0. Print the row count. Do not launch training.

**Step 3:** Commit the YAML in its own commit after the generator commit.

---

### Task 8: Archive old YAML

**Objective:** Old grids remain in git history and in an archive folder. They are not the launch default.

**Files:**
- Move only:
  - `m2r/bench/experiments_grid.yaml` → `m2r/bench/archive/experiments_grid.yaml`
  - `m2r/bench/experiments_grid_lr.yaml` → `m2r/bench/archive/experiments_grid_lr.yaml`
  - `m2r/bench/experiments.yaml` → `m2r/bench/archive/experiments.yaml`
  - `m2r/bench/experiments_rlt_grid.yaml` → `m2r/bench/archive/experiments_rlt_grid.yaml`
- Keep `experiments_grid_all.yaml`, `experiments_smoke.yaml`, and `experiments_train_single.yaml`.

**Step 1:** `mkdir -p m2r/bench/archive` and `git mv` the four files.

**Step 2:** Search for imports of the old paths.

```bash
grep -n "experiments_grid.yaml\|experiments_grid_lr.yaml\|experiments_rlt_grid.yaml\|bench/experiments.yaml" -r m2r --include='*.py' --include='*.md' --include='Makefile' --include='*.sh'
```

Update call sites in a follow-up task if any Python file imports those paths. Do not edit them in the move commit.

**Step 3:** Commit.

```bash
git add m2r/bench/archive m2r/bench
git commit -m "chore: archive hand-written grids after catalog generation"
```

---

### Task 9: Component names have one list

**Objective:** A test fails if suite 14 or suite 16 drops a catalog component name, or if the catalog names a component that no suite mentions.

**Files:**
- Modify: `m2r/tests/test_catalog.py` only.

Do not rewrite suite timing code in this task. The suites still have their own loops. The test is the drift gate.

```python
from pathlib import Path
from m2r.catalog import COMPONENTS

def test_component_names_appear_in_a_suite():
    root = Path("m2r/bench/suites")
    text = "\n".join(p.read_text() for p in root.glob("*.py"))
    # Catalog uses snake names. Suites use class names. Map both.
    aliases = {
        "swa_block": "Block",
        "linear_attention_block": "LinearAttentionBlock",
        "rmsnorm": "RMSNorm",
        "scalar_rmsnorm": "ScalarRMSNorm",
        "bottleneck_ffn": "BottleneckFFN",
        "qk_norm": "QKNorm",
        "casted_linear": "CastedLinear",
        "vectorized_linear_attention": "VectorizedLinearAttention",
        "banded_swa": "BandedSlidingWindowAttention",
        "spectral_normed_linear": "spectral_normed_linear",
        "pool_attention": "PoolAttention",
        "mor_router": "MoRRouter",
        "loop_block": "LoopBlock",
        "adaptive_softmax_head": "AdaptiveSoftmaxHead",
    }
    missing = [n for n in COMPONENTS if aliases[n] not in text]
    assert not missing, missing
```

Run `pytest m2r/tests/test_catalog.py -q`. Expected: all passed.

Commit: `test: component catalog names must appear in a bench suite`

---

## Out of scope

- Do not launch the 20M or 100M grid.
- Do not delete a model family from the catalog.
- Do not register `best-block`, `chain-pool`, `spec-router`, or `ultra` in `MODEL_REGISTRY` in this plan.
- Do not move `LAYER_VARIANTS` out of `train.py`.
- Do not add new timing loops for `rope`, `moe`, `depth_sampler`, `sliding_window_cache`, `lin_attn`, or `iterative_supervision`. Record them as a follow-up.
- Do not change model math, loss, or tokenizer byte encoding.
- Do not force-push. Do not rewrite git history.

## Follow-up after this plan

1. Add forward timers for the six unbenched modules. One module per task.
2. Add `trainable=True` factories for composed models only after a Phase 0 read of each `forward` signature.
3. Run the 1M smoke for real, then read logs before any 20M sweep.
4. Point the wiki model list at `m2r/catalog.py`. Do not let the wiki become a second registry.

## Risks

- `train.py` import in tests may load torch and fail in a bare environment. The Task 2 tests import only `m2r.catalog`.
- Smoke dry-run exits if `data_source` is absent. Keep the current parquet path.
- A full cartesian grid is too large for a laptop release run. Task 7 emits one-axis slices plus the pairs that already exist. It does not emit the full product.
- Archiving YAML breaks a script that hardcodes the old path. Task 8 grep is mandatory before the move commit is called done.
