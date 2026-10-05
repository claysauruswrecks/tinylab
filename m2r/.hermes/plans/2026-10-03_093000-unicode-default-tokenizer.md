# Unicode Default Tokenizer Refactor

> **For Hermes:** Use serial-subagent-workflow skill to implement this plan task-by-task.

**Goal:** Make Unicode tokenizer the default for all models except V0 (which keeps AMX BPE). Remove dead code, fix defaults, and ensure the training pipeline is unambiguous.

**Architecture:** Minimal changes — fix the default in `TokenizedDataset.__init__`, remove duplicate branches, add a safety guard in `train.py` that enforces the BPE-only-for-v0 invariant. No model or training logic changes.

**Tech Stack:** Python 3.14, PyTorch, m2r project.

---

## Background

The rule is: **V0 is the only user of BPE. Everything else uses Unicode byte encoding (UBE).**

Current state:
- `train.py` auto-selection (line 1291-1298) is correct: v0/v0-fprm → amx_bpe, everything else → unicode.
- `TokenizedDataset.__init__` default is `tokenizer_type="amx_bpe"` — **wrong**. Should be `"unicode"`.
- `dataset.py` has duplicate `elif` branches for `byte_only` and `closed_vocab` (lines 182-192) — dead code.
- `create_training_batch` PUA detection checks `vocab_size <= 256` — fragile but works for unicode. For BPE (vocab=16384), it skips PUA masking, which is correct since BPE doesn't use PUA markers.

## Tasks

### Task 1: Fix TokenizedDataset default tokenizer_type

**Objective:** Change the default from `"amx_bpe"` to `"unicode"` so that any code path that doesn't explicitly specify a tokenizer gets Unicode.

**Files:**
- Modify: `m2r/data/dataset.py:127`

**Step 1: Change the default**

```python
# Before:
tokenizer_type: str = "amx_bpe",

# After:
tokenizer_type: str = "unicode",
```

**Step 2: Update the docstring example**

```python
# Before (line 115):
ds = TokenizedDataset()                      # BPE (default)

# After:
ds = TokenizedDataset()                      # Unicode (default)
ds = TokenizedDataset(tokenizer_type="amx_bpe")  # V0 baseline only
```

**Step 3: Commit**

```bash
git add m2r/data/dataset.py
git commit -m "fix: default tokenizer to unicode, reserve amx_bpe for v0 only"
```

---

### Task 2: Remove duplicate elif branches

**Objective:** Remove the dead duplicate branches for `byte_only` and `closed_vocab` (lines 182-192).

**Files:**
- Modify: `m2r/data/dataset.py:182-192`

**Step 1: Delete the duplicate block**

Remove lines 182-192 (the second `byte_only` and `closed_vocab` branches). Keep only the first occurrence (lines 169-181).

**Step 2: Verify no other code references the dead branches**

```bash
grep -n "byte_only\|closed_vocab" m2r/data/dataset.py
```

Expected: only the first occurrence (lines 169-181) should remain.

**Step 3: Commit**

```bash
git add m2r/data/dataset.py
git commit -m "cleanup: remove duplicate byte_only/closed_vocab branches in dataset.py"
```

---

### Task 3: Add tokenizer model invariant guard

**Objective:** Add a runtime assertion in `train.py` that enforces: if model is v0, tokenizer must be amx_bpe; if model is not v0, tokenizer must be unicode. This prevents misconfiguration.

**Files:**
- Modify: `m2r/train.py` (after line 1298)

**Step 1: Add the guard after auto-selection**

```python
# After line 1298 (after auto-selection block), add:

    # Enforce the BPE-only-for-v0 invariant
    if args.model in ("v0", "v0-fprm") and args.tokenizer_type != "amx_bpe":
        raise ValueError(
            f"Model {args.model!r} requires amx_bpe tokenizer, got {args.tokenizer_type!r}. "
            "V0 is the only model that uses BPE."
        )
    if args.model not in ("v0", "v0-fprm") and args.tokenizer_type == "amx_bpe":
        raise ValueError(
            f"Model {args.model!r} must use unicode tokenizer, got {args.tokenizer_type!r}. "
            "Only v0/v0-fprm may use amx_bpe."
        )
    if args.model not in ("v0", "v0-fprm") and args.tokenizer_type != "unicode":
        raise ValueError(
            f"Model {args.model!r} requires unicode tokenizer, got {args.tokenizer_type!r}."
        )
```

**Step 2: Commit**

```bash
git add m2r/train.py
git commit -m "safety: enforce tokenizer-model invariant (v0=bpe, all others=unicode)"
```

---

### Task 4: Update train.py comment on line 200

**Objective:** Clean up the stale comment that references vocab_size=131072 for BPE AMX. The auto-selection handles this now.

**Files:**
- Modify: `m2r/train.py:200`

**Step 1: Update or remove the stale comment**

```python
# Before (line ~200):
# If vocab_size is 131072 (BPE AMX), V1 shouldn't use it — fall back

# After:
# V1 uses unicode tokenizer (vocab_size=16384), not BPE.
# Auto-selection in train.py enforces this.
```

**Step 2: Commit**

```bash
git add m2r/train.py
git commit -m "docs: update stale BPE vocab_size comment in train.py"
```

---

### Task 5: Update train_v1_comparison.sh

**Objective:** The script trains V1 with both BPE and Unicode for comparison. Since V1 should only use Unicode, remove the BPE branch and update the script.

**Files:**
- Modify: `m2r/scripts/train_v1_comparison.sh`

**Step 1: Remove BPE comparison block**

The script currently runs V1 with BPE (SEQ_LEN_BPE=1024) and Unicode. Remove the BPE section entirely since V1 should only use Unicode.

**Step 2: Verify the script still runs**

```bash
bash -n m2r/scripts/train_v1_comparison.sh  # syntax check
```

**Step 3: Commit**

```bash
git add m2r/scripts/train_v1_comparison.sh
git commit -m "fix: remove BPE comparison from v1 training script (v1 uses unicode only)"
```

---

## Verification

After all tasks are complete:

1. **Smoke test — V0 with BPE:**
   ```bash
   python -m m2r.train --model v0 --tokenizer-type amx_bpe --total-tokens 1000 --data-source arithmetic --log-every 10
   ```
   Expected: runs without errors, loss decreases.

2. **Smoke test — V1 with Unicode:**
   ```bash
   python -m m2r.train --model v1 --tokenizer-type unicode --total-tokens 1000 --data-source arithmetic --log-every 10
   ```
   Expected: runs without errors, loss decreases.

3. **Negative test — V1 with BPE should fail:**
   ```bash
   python -m m2r.train --model v1 --tokenizer-type amx_bpe --total-tokens 1000 --data-source arithmetic
   ```
   Expected: `ValueError` with clear message about tokenizer-model invariant.

4. **Negative test — V0 with Unicode should fail:**
   ```bash
   python -m m2r.train --model v0 --tokenizer-type unicode --total-tokens 1000 --data-source arithmetic
   ```
   Expected: `ValueError` with clear message.

5. **Default behavior test:**
   ```bash
   python -m m2r.train --model v1 --total-tokens 1000 --data-source arithmetic --log-every 10
   ```
   Expected: auto-selects unicode, runs successfully.

---

## Risks & Trade-offs

- **Risk:** If any external scripts or tests hardcode `tokenizer_type="amx_bpe"` for non-v0 models, they will now fail. The invariant guard will catch these.
- **Trade-off:** Removing the BPE comparison from `train_v1_comparison.sh` loses a historical comparison point, but the comparison was exploratory, not a production requirement.
- **Low risk:** The changes are localized to dataset loading and config validation. No model architecture or training logic changes.

## Open Questions

- None. The rule is clear: V0 = BPE, everything else = Unicode.
