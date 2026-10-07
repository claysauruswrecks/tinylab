# Fix Loss Mask and PUA Detection Bugs

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Fix two bugs in `sample_datasets.py` and `dataset.py` that prevent loss masking from working on the unicode tokenizer — inverted vocab_size check and wrong PUA last-byte constant.

**Architecture:** Two small patches in two files. The loss mask check (`vocab_size <= 256`) is inverted — the unicode tokenizer has `vocab_size=16384`, so the mask is always all-1s. The PUA detection checks for last byte `1` (0x01) but U+F0001 encodes to `[243, 176, 128, 129]` — the last byte is `129` (0x81). Fix both checks and add a regression test.

**Tech Stack:** Python, pytest, torch (optional for test)

**Status:** PENDING

**Plan slug:** `2026-10-06_1000-fix-loss-mask-bugs`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

**Parent plan:** None (standalone bug fix)

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Fix vocab_size check in sample_datasets.py | pending | |
| 1.2 Fix PUA last byte in sample_datasets.py | pending | |
| 1.3 Fix vocab_size check in dataset.py | pending | |
| 1.4 Fix PUA last byte in dataset.py | pending | |
| 1.5 Add regression test | pending | |
| 1.6 Run tests and verify | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/2026-10-06_1000-fix-loss-mask-bugs_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Fix Bugs

### Task 1.1: Fix vocab_size check in sample_datasets.py

**Objective:** Change the inverted `vocab_size <= 256` check to `vocab_size > 256` so the unicode tokenizer (16384) triggers loss masking.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/scripts/sample_datasets.py:178`

**Step 1: Patch the check**

```python
# OLD (line 178):
    if vocab_size <= 256:

# NEW:
    if vocab_size > 256:
```

**Step 2: Update the docstring and comment (line 159)**

```python
# OLD (line 159):
    For unicode tokenizer (byte-level, vocab <= 256), mask out everything

# NEW:
    For unicode tokenizer (byte-level, vocab > 256), mask out everything
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && source .venv/bin/activate && python -c "
from scripts.sample_datasets import build_loss_mask
ids = list(range(100))
mask = build_loss_mask(ids, vocab_size=16384)
print('All ones (bug):', all(m == 1 for m in mask))
"
```
Expected: should print `False` if the fix works (mask now has 0s before PUA, or all 1s if no PUA found — the key is the code path is taken).

**Constraints:** Do not commit. One file only.

---

### Task 1.2: Fix PUA last byte in sample_datasets.py

**Objective:** Change the wrong last byte `1` to `129` in `find_turn_assistant_pos()` so the PUA U+F0001 is correctly detected.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/scripts/sample_datasets.py:144,151,142`

**Step 1: Patch the comment (line 144-145)**

```python
# OLD:
    The turn:assistant PUA is encoded as 4 bytes: [243, 176, 128, 1]
    (0xF3, 0xB0, 0x80, 0x01).

# NEW:
    The turn:assistant PUA is encoded as 4 bytes: [243, 176, 128, 129]
    (0xF3, 0xB0, 0x80, 0x81).
```

**Step 2: Patch the check (line 151)**

```python
# OLD:
            ids[i+2] == 128 and ids[i+3] == 1):

# NEW:
            ids[i+2] == 128 and ids[i+3] == 129):
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && source .venv/bin/activate && python -c "
from scripts.sample_datasets import find_turn_assistant_pos
# U+F0001 encodes to [243, 176, 128, 129]
ids = [0, 1, 243, 176, 128, 129, 5, 6]
pos = find_turn_assistant_pos(ids)
print('Found at:', pos)
assert pos == 6, f'Expected 6, got {pos}'
print('PASS')
"
```
Expected: `Found at: 6` then `PASS`

**Constraints:** Do not commit. One file only.

---

### Task 1.3: Fix vocab_size check in dataset.py

**Objective:** Change the inverted `vocab_size <= 256` check in `create_training_batch()` to `vocab_size > 256`.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/dataset.py:513`

**Step 1: Patch the check**

```python
# OLD (line 513):
        if hasattr(self.tokenizer, "vocab_size") and self.tokenizer.vocab_size <= 256:

# NEW:
        if hasattr(self.tokenizer, "vocab_size") and self.tokenizer.vocab_size > 256:
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && source .venv/bin/activate && python -c "
from m2r.data.dataset import TokenizedDataset
ds = TokenizedDataset(tokenizer_type='unicode', vocab_size=16384, seq_length=10, data_source='arithmetic', seed=42, num_samples=1, window=20)
seq = next(iter(ds))
batch = ds.create_training_batch(seq)
print('Mask all ones:', (batch['loss_mask'] == 1).all().item())
print('Mask shape:', batch['loss_mask'].shape)
"
```
Expected: `False` for "Mask all ones" (the code path is now taken, but no PUA in arithmetic data so mask will still be all 1s — key is the branch executes).

**Constraints:** Do not commit. One file only.

---

### Task 1.4: Fix PUA last byte in dataset.py

**Objective:** Change the wrong last byte `1` to `129` in `create_training_batch()` PUA detection.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/dataset.py:512,517-518`

**Step 1: Patch the comment (line 512)**

```python
# OLD (line 512):
        # turn:assistant PUA sequence (bytes F3 B0 80 01 = 243 176 128 1).

# NEW:
        # turn:assistant PUA sequence (bytes F3 B0 80 81 = 243 176 128 129).
```

**Step 2: Patch the check (line 518)**

```python
# OLD (line 517-518):
                if (ids[i] == 243 and ids[i+1] == 176 and
                        ids[i+2] == 128 and ids[i+3] == 1):

# NEW:
                if (ids[i] == 243 and ids[i+1] == 176 and
                        ids[i+2] == 128 and ids[i+3] == 129):
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && source .venv/bin/activate && python -c "
import torch
from m2r.data.dataset import TokenizedDataset
ds = TokenizedDataset(tokenizer_type='unicode', vocab_size=16384, seq_length=10, data_source='arithmetic', seed=42, num_samples=1, window=20)
# Inject PUA bytes into sequence: [0,1,243,176,128,129,5,6,7,8]
seq = torch.tensor([0, 1, 243, 176, 128, 129, 5, 6, 7, 8], dtype=torch.long)
batch = ds.create_training_batch(seq)
mask = batch['loss_mask'][0].tolist()
print('Mask:', mask)
assert mask[:6] == [0, 0, 0, 0, 0, 0], f'Expected first 6 masked, got {mask[:6]}'
assert mask[6:] == [1, 1, 1, 1], f'Expected positions 6-9 graded, got {mask[6:]}'
print('PASS')
"
```
Expected: `Mask: [0, 0, 0, 0, 0, 0, 1, 1, 1, 1]` then `PASS`

**Constraints:** Do not commit. One file only.

---

### Task 1.5: Add regression test

**Objective:** Add a pytest test that verifies both the vocab_size check direction and the PUA byte constant are correct.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/tests/test_loss_mask_regression.py`

**Step 1: Write the test file**

```python
"""Regression test for loss mask bugs.

Verifies:
1. vocab_size > 256 triggers the PUA-based masking path (not <= 256).
2. The PUA last byte is 129 (0x81), not 1 (0x01).
"""

import torch
import pytest

from m2r.data.dataset import TokenizedDataset
from m2r.data.special_tokens import SPECIAL_TOKEN_PUA, name_to_str


def test_pua_last_byte_is_129():
    """U+F0001 (turn:assistant) encodes to UTF-8 bytes ending in 129, not 1."""
    pua = SPECIAL_TOKEN_PUA["turn:assistant"]
    assert pua == 0xF0001, f"Expected U+F0001, got U+{pua:05X}"
    utf8_bytes = chr(pua).encode("utf-8")
    assert list(utf8_bytes) == [243, 176, 128, 129], (
        f"Expected [243, 176, 128, 129], got {list(utf8_bytes)}"
    )


def test_loss_mask_unicode_tokenizer_masks_before_assistant():
    """Unicode tokenizer (vocab_size=16384) should mask tokens before turn:assistant PUA."""
    ds = TokenizedDataset(
        tokenizer_type="unicode",
        vocab_size=16384,
        seq_length=10,
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=20,
    )
    # Inject PUA bytes directly: [0, 1, 243, 176, 128, 129, 5, 6, 7, 8]
    seq = torch.tensor([0, 1, 243, 176, 128, 129, 5, 6, 7, 8], dtype=torch.long)
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0].tolist()

    # Positions 0-5 (PUA marker bytes) should be masked
    assert mask[:6] == [0, 0, 0, 0, 0, 0], (
        f"Expected first 6 tokens masked, got {mask[:6]}"
    )
    # Positions 6-9 (after PUA) should be graded
    assert mask[6:] == [1, 1, 1, 1], (
        f"Expected positions 6-9 graded, got {mask[6:]}"
    )


def test_loss_mask_byte_tokenizer_stays_all_ones():
    """Byte-only tokenizer (vocab_size=256) should NOT apply PUA masking."""
    from m2r.data import ByteTokenizer

    ds = TokenizedDataset(
        tokenizer_type="byte_only",
        vocab_size=256,
        seq_length=10,
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=20,
    )
    seq = torch.tensor([0, 1, 2, 3, 4, 5, 6, 7, 8, 9], dtype=torch.long)
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0].tolist()
    # Byte tokenizer should NOT enter the PUA masking branch
    assert mask == [1, 1, 1, 1, 1, 1, 1, 1, 1, 1], (
        f"Expected all-ones mask for byte tokenizer, got {mask}"
    )
```

**Step 2: Run the test**

```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && source .venv/bin/activate && python -m pytest tests/test_loss_mask_regression.py -v
```
Expected: 3 tests PASS

**Constraints:** Do not commit. One file only.

---

### Task 1.6: Run full test suite and verify

**Objective:** Run the full test suite to confirm no regressions.

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && source .venv/bin/activate && python -m pytest tests/ -v
```
Expected: All existing tests PASS + 3 new tests PASS.

**Constraints:** No code changes. Verify only.

---

## Phase 2: Refactor Review

Dispatch a refactor review subagent. Read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Phase 3: Refactor Implementation

REQUIRED always. Do not skip when CLEAN. Re-read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
