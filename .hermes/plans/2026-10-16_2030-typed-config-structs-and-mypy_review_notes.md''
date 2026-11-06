# Plan Review: Typed Config Structs and Mypy

**Date:** 2026-10-16
**Plan:** `2026-10-16_2030-typed-config-structs-and-mypy.md`
**Verdict:** **REVISE PLAN** — critical issues in Task 2.4, several accuracy problems

---

## 1. File Paths — ✅ All exist

| File | Status |
|------|--------|
| `m2r/pyproject.toml` | EXISTS (54 lines) |
| `m2r/config.py` | EXISTS (487 lines) |
| `tinylab/train/models.py` | EXISTS (250 lines) |
| `tinylab/train/loop.py` | EXISTS (795 lines) |
| `tinylab/train/main.py` | EXISTS (319 lines) |
| `tinylab/train/metrics.py` | EXISTS (29 lines) |

New files to be created do not yet exist:
- `m2r/mypy.ini` — does not exist
- `tinylab/train/model_kwargs.py` — does not exist
- `tinylab/train/session.py` — does not exist
- `tinylab/train/metrics_struct.py` — does not exist

---

## 2. Line Numbers — ⚠️ Several inaccuracies

| Plan claim | Actual |
|------------|--------|
| models.py line 10: `from typing import Any` | ✅ Correct (line 10) |
| models.py line 234: `def build_model()` | ✅ Correct (line 234) |
| config.py: dataclass definitions | ✅ Correct (ModelConfig:24, DataConfig:393, OptimConfig:405, TrainConfig:418, Config:436) |
| config.py: `model_post_init` to be added to Config | ⚠️ Config has **no** `__post_init__` or `model_post_init` — plan is correct that none exists yet |
| config.py: `ModelConfig.__post_init__` | ✅ Correct (line 94) — ModelConfig already has `__post_init__` |
| loop.py: `training_loop()` signature | ✅ Correct (lines 25–50) |
| loop.py: "near end" metrics dict | ✅ Correct (lines 274–316) |

---

## 3. File Conflict Analysis — ⚠️ Three conflicts

| File | Conflicting Tasks | Severity |
|------|-------------------|----------|
| `pyproject.toml` | Task 1.1 (add dev deps) + Task 3.1 (add `[tool.mypy]` section) | **Medium** — needs merge instructions |
| `main.py` | Task 2.3 (wraps training_loop call in TrainingSession) + Task 2.4 (add metrics conversion) | **High** — both modify the same call site |
| `loop.py` | Task 2.3 (wrap training_loop signature) + Task 2.4 (change return type and metrics dict) | **High** — both modify the same function |

**Recommendation:** Add explicit merge-order instructions. Tasks 2.3 and 2.4 must be combined or ordered with clear diff hunks for the shared files.

---

## 4. Pydantic in Dependency Tree — ✅ Confirmed

`uv.lock` contains `pydantic` 2.13.5 and `pydantic-core` 2.46.5. Pydantic is already a transitive dependency (via wandb/transformers).

---

## 5. Code Snippet Validity — ❌ Task 2.4 is fundamentally broken

### CRITICAL: Task 2.4 Metrics Mismatch

The plan's `TrainingMetrics` dataclass has these fields:
```
step, loss, ppl, lr, grad_norm, step_time, tokens_per_sec,
val_loss, val_ppl, reasoning_loss, reasoning_count, tokenizer_loss,
snapshot_loss, custom
```

The **actual** metrics dict in `loop.py` (lines 274–316) has 42 keys:
```
run_slug, status, throughput_tok_s, loss, params, trainable_params,
l3_mb, efficiency_ratio, duration_s, tokens_seen, steps, best_val_loss,
timestamp, run_name, ckpt_slug, model, tokenizer_type, d_model, n_layers,
layer_types, window, d_ff, d_state, act, lr, warmup, weight_decay, grad_clip,
seq_len, tokens_per_step, total_tokens, dtype, use_checkpointing, compile,
data_source, data_file, dataset_name, dataset_config, inference_latency_s,
inference_tok_s, inference_actual_gen_count
```

**These are entirely different structures.** The plan's `TrainingMetrics` does not match the actual metrics dict at all. Only `loss`, `lr`, and `step` (→ `steps`) overlap.

### CRITICAL: `training_loop` Returns `None`, Not a Dict

The actual `training_loop()` signature (line 50) declares `-> None`. It does **not** return the metrics dict. Instead, it:
1. Builds the metrics dict locally (lines 274–316)
2. Calls `_write_metrics(metrics, metrics_dir)` directly (line 319)
3. Returns nothing

The plan's Task 2.4 assumes `training_loop` returns the metrics dict and that `main.py` captures it. **Neither is true.** The metrics dict is entirely internal to `loop.py`.

### CRITICAL: `main.py` Does Not Call `_write_metrics`

The `_write_metrics` import in `main.py` (line 30) is **unused** — it's a stale import. All `_write_metrics` calls happen inside `loop.py` (line 319).

### CRITICAL: `_write_metrics` Expects `metrics['run_slug']`

`_write_metrics()` (metrics.py line 26) accesses `metrics['run_slug']`. The plan's `TrainingMetrics` has no `run_slug` field. The plan's `to_dict()` would produce keys like `step`, `loss`, `ppl` — none of which would satisfy `_write_metrics`.

---

## 6. Other Issues

### 6.1 `config.py` Missing `Optional` Import

`config.py` line 19: `from typing import Any` — but `Optional` is used on lines 49, 86–88. This is a pre-existing bug (not caused by the plan), but the plan's Task 1.2 adding pydantic imports doesn't address it. The plan should note this.

### 6.2 `@dataclass(frozen=True)` Already on Some Classes?

**No.** None of the dataclasses in `config.py` use `frozen=True`. All use plain `@dataclass`. ModelConfig has a custom `__setattr__` (line 152) that allows mutation — this will conflict with Pydantic's `frozen=True` if added naively.

### 6.3 `ModelConfig.__setattr__` vs Pydantic `frozen=True`

ModelConfig has a custom `__setattr__` (lines 152–167) that regenerates `layer_types` when `n_layers` changes. With Pydantic `frozen=True`, `__setattr__` calls will raise `FrozenInstanceError`. The plan needs to address this conflict.

### 6.4 `mypy` Not Installed

`uv run mypy --version` fails with "No such file or directory" — mypy is not installed. This is expected since it's not in the dependency tree yet. The plan's verification commands would work after Task 1.1.

### 6.5 `kwargs_to_dict` Function in Plan

The plan's `model_kwargs.py` includes a `kwargs_to_dict()` function that filters out default values. This would break model builders that rely on defaults (e.g., `sliding_window=32` is a default that gets filtered out). The model builders in `models.py` use `kwargs.get("sliding_window", 32)` — if `kwargs_to_dict` strips the default, it won't matter. But the function is unnecessary complexity.

### 6.6 `pyproject.toml` Conflict (Tasks 1.1 + 3.1)

Task 1.1 replaces the entire `dev = [...]` block. Task 3.1 adds `[tool.mypy]` section. These can be merged into a single pyproject.toml edit, but the plan presents them as separate tasks with separate diffs.

### 6.7 `_write_metrics` Docstring Is Stale

The plan references `_write_metrics()` expecting certain keys, but `_write_metrics` itself has a docstring listing keys: "run_slug, total_tokens, total_steps, elapsed_seconds, throughput_tok_per_sec, avg_loss, params, l3_bytes, l3_mib, efficiency" — **none of which match** the actual dict keys in loop.py. This is a pre-existing documentation bug.

### 6.8 `amp_dtype: torch.dtype` vs `torch.dtype | None`

The plan's `TrainingSession` declares `amp_dtype: torch.dtype | None` (line 414), but the actual `loop.py` signature has `amp_dtype: torch.dtype` (line 43, no `| None`). The plan adds `| None` which is more accurate since `amp_dtype` is only set when `use_amp` is True.

---

## 7. Summary of Required Revisions

1. **Task 2.4 must be completely rewritten.** The metrics struct should match the actual 42-key dict in `loop.py`, not the 14-field struct in the plan. The struct should be for internal use within `loop.py` (where `_write_metrics` is called), not passed through `main.py`.

2. **Add merge instructions** for `pyproject.toml`, `main.py`, and `loop.py` since multiple tasks modify them.

3. **Address `ModelConfig.__setattr__` conflict** with Pydantic `frozen=True`. Either remove `__setattr__` before adding Pydantic, or use `model_post_init` instead.

4. **Fix `config.py` Optional import** — add `Optional` to the typing import (pre-existing bug).

5. **Remove stale `_write_metrics` import from `main.py`** — it's unused.

6. **Remove unnecessary `kwargs_to_dict()`** from `model_kwargs.py` — it adds complexity without clear value and risks stripping intentional defaults.

7. **Update `TrainingMetrics` field names** to match actual dict keys (e.g., `step` → `steps`, `loss` → `loss`, add `run_slug`, `status`, etc.).

---

## 8. What's Good

- Phase 1 (mypy + pydantic dev deps) is straightforward and correct.
- Task 2.1 (Pydantic on Config classes) is a solid idea if the `frozen=True` / `__setattr__` conflict is resolved.
- Task 2.2 (TypedModelKwargs) is a good safety net for model builder kwargs.
- Task 2.3 (TrainingSession) is a good idea for the 23-arg `training_loop()` signature.
- The performance guarantees section is reasonable.
- The bug-catching value section is well-reasoned.

---

## 9. Final Verdict: REVISE PLAN

The plan has a sound overall architecture but contains a critical error in Task 2.4 that would cause a complete mismatch between the TrainingMetrics struct and the actual metrics dict written to JSON. Tasks 2.3 and 2.4 need merge instructions for shared files. Several pre-existing bugs in the source code need to be addressed alongside the plan's changes.
