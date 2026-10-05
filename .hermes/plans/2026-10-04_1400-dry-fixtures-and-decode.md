# DRY Test Fixtures and Decode Functions

> **For Hermes:** Use serial-subagent-workflow skill to implement this plan task-by-task.

**Goal:** Eliminate duplicated code across test fixtures, decode helpers, and model classes by extracting shared patterns into conftest.py, module-level functions, and a mixin.

**Architecture:** Move identical pytest fixtures to conftest.py, extract `_make_config` to module level, update test_pua_decoding.py to import from train.py, extract `emb`/`flat_bias`/`tied_logits` into a TiedReadoutMixin, and remove all duplicates.

**Tech Stack:** Python, pytest, torch, m2r

**Status:** PENDING

**Plan slug:** `2026-10-04_1400-dry-fixtures-and-decode`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Move config/mask/x fixtures to conftest.py | pending | |
| 1.2 Consolidate _make_config in test_model_components.py | pending | |
| 1.3 Update test_pua_decoding.py to import from train.py | pending | |
| 1.4 Extract TiedReadoutMixin for emb/flat_bias/tied_logits | pending | |
| Refactor review | pending | |
| Handoff | pending | |

---

## Phase 0: Plan Review

Dispatch a review subagent to:
1. Read the actual source at every file path listed below
2. Verify line numbers and content
3. Confirm constraints are feasible
4. Write `.hermes/plans/2026-10-04_1400-dry-fixtures-and-decode_review_notes.md`

Review criteria:
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Test Fixture Consolidation

### Task 1.1: Move config/mask/x fixtures to conftest.py

**Objective:** Extract the identical `config`, `mask`, and `x` pytest fixtures from 3 test files into `conftest.py` so they are shared automatically.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/tests/conftest.py` (modify)
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/tests/test_depth_sampler.py` (lines 31-53)
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/tests/test_loop_block.py` (lines 25-47)
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/tests/test_sandwich_model.py` (lines 26-48)

**Step 1: Add shared fixtures to conftest.py**

Read the current `conftest.py` first. Then add these fixtures at the module level (before any test classes):

```python
"""Shared pytest fixtures for m2r tests."""
from __future__ import annotations

import torch

import pytest

from m2r.config import ModelConfig
from m2r.model.swa import swa_mask


@pytest.fixture
def config():
    """Default ModelConfig for tests."""
    return ModelConfig(
        d_model=256,
        n_layers=6,
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=256,
        d_state=32,
        d_ff=640,
        vocab_size=16384,
    )


@pytest.fixture
def mask(config):
    """Sliding window attention mask for config."""
    return swa_mask(config)


@pytest.fixture
def x():
    """Random tensor [2, 64, 256] for testing forward passes."""
    return torch.randn(2, 64, 256)
```

**Step 2: Remove fixtures from test_depth_sampler.py**

Delete lines 31-53 (the `config`, `mask`, `x` fixture definitions). Keep all other fixtures (`sampler`, `sampler_uniform`, `sampler_pure_lognorm`).

**Step 3: Remove fixtures from test_loop_block.py**

Delete lines 25-47 (the `config`, `mask`, `x` fixture definitions). Keep the `loop_block` fixture.

**Step 4: Remove fixtures from test_sandwich_model.py**

Delete lines 26-48 (the `config`, `mask`, `x` fixture definitions). Keep the `sandwich_model` fixture.

**Step 5: Verify tests still pass**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
/Users/couchetard/openagent-workspace/private/littlemachines/m2r/.venv/bin/python -m pytest m2r/tests/test_depth_sampler.py m2r/tests/test_loop_block.py m2r/tests/test_sandwich_model.py -v --tb=short
```
Expected: All tests pass (no failures).

**Step 6: Commit**

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
git add m2r/tests/conftest.py m2r/tests/test_depth_sampler.py m2r/tests/test_loop_block.py m2r/tests/test_sandwich_model.py
git commit -m "refactor: move shared config/mask/x fixtures to conftest.py"
```

---

### Task 1.2: Consolidate _make_config in test_model_components.py

**Objective:** Extract the 4 identical `_make_config` methods from test_model_components.py into a single module-level function.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/tests/test_model_components.py`

**Step 1: Read the file to find all 4 _make_config locations**

The 4 copies are at approximately lines 33, 132, 365, and 440. Each is inside a different test class.

**Step 2: Extract to module level**

Find the first `_make_config` definition (around line 33, inside a class). Replace the entire method body with a module-level function placed just before the first test class. The function should look like:

```python
def _make_config(**overrides):
    """Helper: build a small ModelConfig with overrides."""
    defaults = dict(
        d_model=32,
        n_layers=2,
        vocab_size=100,
        q_heads=2,
        d_head=16,
        kv_heads=1,
        window=32,
        d_state=16,
        d_ff=64,
        rms_eps=1e-6,
        rope_base=10000.0,
        layer_types=("swa", "lin"),
    )
    defaults.update(overrides)
    return ModelConfig(**defaults)
```

Then delete all 4 class-level `_make_config` methods. Update each test class to call `_make_config()` (module-level) instead of `self._make_config()` (instance method). Note: the current code uses `self._make_config()` — change all calls to `_make_config()` (no self).

**Step 3: Verify tests still pass**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
/Users/couchetard/openagent-workspace/private/littlemachines/m2r/.venv/bin/python -m pytest m2r/tests/test_model_components.py -v --tb=short
```
Expected: All tests pass.

**Step 4: Commit**

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
git add m2r/tests/test_model_components.py
git commit -m "refactor: consolidate _make_config to module level in test_model_components.py"
```

---

## Phase 2: Decode Function Deduplication

### Task 1.3: Update test_pua_decoding.py to import from train.py

**Objective:** Replace the duplicated `_ids_to_text_unicode` and `_truncate_to_first_sample` functions in test_pua_decoding.py with imports from train.py.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/tests/test_pua_decoding.py`

**Step 1: Read test_pua_decoding.py**

The file has:
- `_ids_to_text_unicode()` at line 17 — a *simpler subset* of train.py's `ids_to_text_unicode` (no multi-byte UTF-8 `byte_run` handling)
- `_truncate_to_first_sample()` at line 64 — needs to be extracted to train.py as well

**Step 2: Extract truncate_to_first_sample to train.py**

`truncate_to_first_sample` does NOT exist in train.py. Extract it from test_pua_decoding.py to train.py as a module-level function (before `top_k_samples`).

Read the function from test_pua_decoding.py line 64:
```python
def truncate_to_first_sample(text):
    """Truncate to content between first two turn:user markers."""
    if "<|atom:m2rlab:v0:turn:user|>" not in text:
        return text[:500]
    first_pos = text.index("<|atom:m2rlab:v0:turn:user|>")
    after_first = text[first_pos + len("<|atom:m2rlab:v0:turn:user|>"):]
    second_pos = after_first.find("<|atom:m2rlab:v0:turn:user|>")
    if second_pos >= 0:
        truncated = after_first[:second_pos]
    else:
        truncated = after_first
    return truncated
```

**Step 3: Replace test_pua_decoding.py imports**

Replace the local `_ids_to_text_unicode` function with:
```python
from m2r.train import ids_to_text_unicode as _ids_to_text_unicode
```

Replace the local `_truncate_to_first_sample` function with:
```python
from m2r.train import truncate_to_first_sample as _truncate_to_first_sample
```

**Important:** The test file's `_ids_to_text_unicode` is a *simpler subset* — it handles PUA markers and ASCII but NOT multi-byte UTF-8 reconstruction. The real `ids_to_text_unicode` in train.py handles both. The tests only test PUA markers and ASCII content, so the real function is a strict superset and will pass all the same tests.

**Step 4: Verify tests still pass**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
/Users/couchetard/openagent-workspace/private/littlemachines/m2r/.venv/bin/python -m pytest m2r/tests/test_pua_decoding.py -v --tb=short
```
Expected: All tests pass (231 lines reduced to ~170 lines).

**Step 5: Commit**

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
git add m2r/tests/test_pua_decoding.py m2r/train.py
git commit -m "refactor: import decode functions from train.py in test_pua_decoding.py"
```

---

## Phase 3: Model Class Mixin

### Task 1.4: Extract TiedReadoutMixin for emb/flat_bias/tied_logits

**Objective:** Extract the 3 identical methods (`emb`, `flat_bias`, `tied_logits`) from 4 model classes into a shared mixin.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/mixin.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/coconut_model.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/codi_model.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/lotus_model.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/simcot_model.py`

**Step 1: Create mixin.py**

```python
"""Shared mixin for models with tied embedding readout."""
from __future__ import annotations

from typing import Optional

import torch


class TiedReadoutMixin:
    """Provides emb, flat_bias, and tied_logits for tied-embedding models.

    Models that use a shared embedding matrix for both input encoding
    and output readout inherit this mixin.
    """

    @property
    def emb(self) -> torch.nn.Embedding:
        """Shared embedding for encoding input and tied readout."""
        return self._emb

    def flat_bias(self) -> Optional[torch.Tensor]:
        """Logit bias buffer or None."""
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        """[N, d] -> [N, vocab] via tied embedding matrix."""
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out
```

**Step 2: Update coconut_model.py**

Add `TiedReadoutMixin` to the class bases. Find the class definition (around line 50), change:
```python
class CoconutModel(nn.Module):
```
to:
```python
class CoconutModel(TiedReadoutMixin, nn.Module):
```

Then delete the `emb`, `flat_bias`, and `tied_logits` methods (lines 71-90).

**Step 3: Update codi_model.py**

Same pattern — add `TiedReadoutMixin` to bases, delete the 3 methods (lines 80-98).

**Step 4: Update lotus_model.py**

Same pattern — add `TiedReadoutMixin` to bases, delete the 3 methods (lines 129-147).

**Step 5: Update simcot_model.py**

Same pattern — add `TiedReadoutMixin` to bases, delete the 3 methods (lines 91-110).

**Step 6: Verify imports work**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
/Users/couchetard/openagent-workspace/private/littlemachines/m2r/.venv/bin/python -c "from m2r.model.coconut_model import CoconutModel; from m2r.model.codi_model import CodiModel; from m2r.model.lotus_model import LotusModel; from m2r.model.simcot_model import SimcotModel; print('All imports OK')"
```
Expected: "All imports OK"

**Step 7: Verify tests still pass**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
/Users/couchetard/openagent-workspace/private/littlemachines/m2r/.venv/bin/python -m pytest m2r/tests/test_coconut.py m2r/tests/test_model_components.py -v --tb=short -q
```
Expected: All tests pass.

**Step 8: Commit**

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
git add m2r/model/mixin.py m2r/model/coconut_model.py m2r/model/codi_model.py m2r/model/lotus_model.py m2r/model/simcot_model.py
git commit -m "refactor: extract TiedReadoutMixin for emb/flat_bias/tied_logits"
```

---

## Phase N: Refactor Review

Dispatch a refactor review subagent to:
1. Read every modified file
2. Verify no test was broken
3. Check that all imports resolve
4. Write `.hermes/plans/2026-10-04_1400-dry-fixtures-and-decode_refactor_plan.md`
5. Write `_refactor_handoff.md`

---

## Phase N+1: Refactor Implementation

Apply any residual nits found during review. Re-verify all affected tests. Write `_refactor_handoff.md`.

---

## Risks and Tradeoffs

1. **TiedReadoutMixin base class ordering:** Python MRO requires mixin before `nn.Module`. All 4 models already follow this pattern — just add the mixin name.
2. **test_pua_decoding.py subset mismatch:** The test's `_ids_to_text_unicode` is simpler than train.py's (no `byte_run` handling). The real function is a strict superset — all existing tests should pass because they only test PUA markers and ASCII content.
3. **_make_config method-to-function change:** Tests call `self._make_config()` — must change to `_make_config()` (module-level). This is a simple find-replace.
4. **conftest.py fixture collision:** If any test file defines a fixture with the same name but different parameters, pytest will raise a collision error. All 3 files use identical signatures, so no collision.
