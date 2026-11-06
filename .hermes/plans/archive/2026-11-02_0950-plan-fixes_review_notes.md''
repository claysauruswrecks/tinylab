# Plan Review: 2026-11-02_0950-plan-fixes

**Reviewed:** 2026-11-02
**Verdict: REVISE PLAN** — multiple import-path and API errors will cause runtime failures

---

## Task 1.1: Restore total_tokens to 100M

**File:** `m2r/config.py` line 467
**Status: ✅ CORRECT**

- Line 467 does contain `total_tokens: int = 50_000_000`
- This is inside `class TrainConfig(BaseModel)`
- The patch to change `50_000_000` → `100_000_000` is straightforward
- No other task modifies this file — no merge conflict risk
- `min_tok_s` at line 468 is untouched as required

**Verification command:** `grep 'total_tokens' m2r/config.py` → will show `100_000_000`

---

## Task 1.2: Create bench_compile.py

**File:** `tinylab/bench/suites/bench_compile.py` (new)
**Status: ❌ REVISE REQUIRED** — 5 issues

### Issue 1: `from ...model import build_model` — WRONG IMPORT

`tinylab/model/__init__.py` only exports `Model`, `swa_mask`, `ModelConfig`. The `build_model` function lives in `tinylab/train/models.py`, NOT in `m2r.model`.

**Fix:** Change to `from tinylab.train.models import build_model` (absolute import, since these scripts will be run as `python -m m2r.bench.suites.bench_compile` or directly).

### Issue 2: `from ...model.swa_block import SWABlock` — FILE DOES NOT EXIST

There is no `tinylab/model/swa_block.py`. The SWA block class is `SlidingWindowAttention` in `tinylab/model/swa.py`.

**Fix:** Change to `from ...model.swa import SlidingWindowAttention` and update the class reference.

### Issue 3: `from ...model.ffn import BottleneckFFN` / `CastedLinear` — FILE DOES NOT EXIST

There is no `tinylab/model/ffn.py`. `BottleneckFFN` and `CastedLinear` are in `tinylab/model/v1/bottleneck_ffn.py`.

**Fix:** Change to `from ...model.v1.bottleneck_ffn import BottleneckFFN, CastedLinear`.

### Issue 4: `from ...model.norm import RMSNorm` — FILE DOES NOT EXIST

There is no `tinylab/model/norm.py`. `RMSNorm` is in `tinylab/model/mlp.py`.

**Fix:** Change to `from ...model.mlp import RMSNorm`.

### Issue 5: `model_copy(update={"model": model_name})` — NO `model` FIELD

`ModelConfig` has no `model` field. The `model_copy` method would accept `model` as a keyword but there's no such field on the dataclass — Pydantic would reject it (unknown field). The plan's intent seems to be selecting different model families, but `ModelConfig` doesn't work that way. Model families are selected via `build_model(config, "v0")` in `m2r.train.models`.

**Fix:** Use `build_model(Config(), model_name)` from `m2r.train.models` instead of `build_model(mcfg)` with a fake `model` field. This requires importing `Config` from `m2r.config` and `build_model` from `m2r.train.models`.

---

## Task 1.3: Create bench_seq_scaling.py

**File:** `tinylab/bench/suites/bench_seq_scaling.py` (new)
**Status: ❌ REVISE REQUIRED** — same import/API issues as 1.2

### Issue 1: `from ...catalog import SUITE_SPECS` — NOT USED

`SUITE_SPECS` is imported but never referenced in the script. This is a dead import.

### Issue 2: `from ...model import build_model` — WRONG IMPORT (same as 1.2)

### Issue 3: `ModelConfig(model=model_name, ...)` — NO `model` FIELD

Same issue as 1.2 — `ModelConfig` has no `model` field. `ModelConfig` uses `layer_types` and other structural fields to determine architecture, not a `model` name string.

**Fix:** Use `Config()` + `build_model(cfg, model_name)` from `m2r.train`.

---

## Task 1.4: Create bench_window_sweep.py

**File:** `tinylab/bench/suites/bench_window_sweep.py` (new)
**Status: ❌ REVISE REQUIRED** — same import/API issues as 1.2

### Issue 1: `from ...catalog import SUITE_SPECS` — NOT USED

Dead import.

### Issue 2: `from ...model import build_model` — WRONG IMPORT (same as 1.2)

### Issue 3: `ModelConfig(...)` usage is actually OK for this task

Unlike 1.2 and 1.3, this script creates `ModelConfig` with `model="v0"` and varying `window`/`n_layers` values. Since the `model` field doesn't exist, this will fail. However, the approach here is more reasonable — you just need to vary `window` and `n_layers` on a base `ModelConfig`.

**Fix:** Remove `model="v0"` from the `ModelConfig` constructor. Use `ModelConfig(window=window, n_layers=depth, ...)` directly.

---

## Summary of Required Fixes

| Task | Issue | Severity | Fix |
|------|-------|----------|-----|
| 1.1 | None | None | Proceed as-is |
| 1.2 | `from ...model import build_model` | CRITICAL | `from tinylab.train.models import build_model` |
| 1.2 | `from ...model.swa_block import SWABlock` | CRITICAL | `from ...model.swa import SlidingWindowAttention` |
| 1.2 | `from ...model.ffn import ...` | CRITICAL | `from ...model.v1.bottleneck_ffn import ...` |
| 1.2 | `from ...model.norm import RMSNorm` | CRITICAL | `from ...model.mlp import RMSNorm` |
| 1.2 | `mcfg.model_copy(update={"model": ...})` | CRITICAL | Use `Config()` + `build_model(cfg, name)` from `m2r.train` |
| 1.3 | `from ...model import build_model` | CRITICAL | `from tinylab.train.models import build_model` |
| 1.3 | `ModelConfig(model=model_name, ...)` | CRITICAL | Use `Config()` + `build_model(cfg, name)` from `m2r.train` |
| 1.4 | `from ...model import build_model` | CRITICAL | `from tinylab.train.models import build_model` |
| 1.4 | `ModelConfig(model="v0", ...)` | CRITICAL | Remove `model` kwarg, use `ModelConfig(window=..., n_layers=...)` |
| 1.2–1.4 | `from ...catalog import SUITE_SPECS` | MINOR | Remove dead import (1.3, 1.4) |

---

## Additional Notes

### Package structure mismatch
The plan assumes a package structure where `build_model` lives under `m2r.model`. In reality:
- `tinylab/model/__init__.py` exports: `Model`, `swa_mask`, `ModelConfig`
- `tinylab/train/models.py` exports: `build_model`, `count_params`
- Component classes are scattered: `SlidingWindowAttention` in `swa.py`, `LinearAttention` in `lin_attn.py`, `BottleneckFFN`/`CastedLinear` in `v1/bottleneck_ffn.py`, `RMSNorm` in `mlp.py`

### ModelConfig has no `model` field
`ModelConfig` is a pure-struct dataclass with fields like `d_model`, `n_layers`, `layer_types`, `window`, etc. It does NOT have a `model` name field. Model families are selected via the `build_model(config, "v0")` factory in `m2r.train.models`.

### Existing script patterns
Existing scripts in `tinylab/bench/suites/` use relative imports like `from ...config import ModelConfig` and `from ...model.core import Model`. The three new scripts should follow this same pattern.

### `act` field
The plan uses `act="gelu"` in `ModelConfig` construction. The actual codebase uses `act="relu2"` as default and only validates `relu2`/`silu` for MoE paths. `gelu` is not tested but may work if the activation code supports it. Consider using `act="relu2"` to be safe.

---

## Verdict

**REVISE PLAN** — Tasks 1.2, 1.3, and 1.4 contain fundamental import-path errors and API misuse that will cause immediate `ImportError` and `TypeError` at runtime. Task 1.1 is clean and can proceed. The plan's code snippets need to be rewritten with correct import paths and the proper use of `m2r.train.models.build_model()`.
