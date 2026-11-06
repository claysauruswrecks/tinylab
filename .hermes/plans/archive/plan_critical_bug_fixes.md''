---
name: "Plan: Critical bug fixes for OSS release"
created: "2026-10-19T00:00:00Z"
---

# Critical bug fixes for OSS release

## Phase 1: Fix silent failure in loop.py lines 339-340

**Bug**: `loss.item()` wrapped in bare `except Exception: pass` — if loss is detached or invalid, the final metrics silently use `loss_val = 0.0` instead of the actual value.

**Fix**: Replace the silent except with a warning and fallback to `best_val_loss` if available.

**File**: `tinylab/train/loop.py`
**Lines**: 337-341

**Patch**:
```python
# Current code (lines 337-341):
    try:
        _loss_val = loss.item()
    except Exception:
        pass
    final_loss = _loss_val

# Fixed code:
    try:
        _loss_val = loss.item()
    except Exception as e:
        warnings.warn(f"Could not read loss value at step {step}: {e}. Using best_val_loss as fallback.")
        _loss_val = best_val_loss if best_val_loss < float("inf") else 1.0
    final_loss = _loss_val
```

## Phase 2: Fix silent failure in loop.py lines 432-433

**Bug**: Empty `try/except Exception: pass` block does nothing — the `pass` statement is dead code. This is a leftover from incomplete refactoring.

**Fix**: Remove the dead code entirely. The `try/except` block serves no purpose.

**File**: `tinylab/train/loop.py`
**Lines**: 429-433

**Patch**:
```python
# Current code (lines 429-433):
    try:
        if hasattr(args, "dataset_name"):
            pass  # We don't have direct access here, use fallback
    except Exception:
        pass

# Fixed code: Remove entirely (lines 429-433)
```

## Phase 3: Fix dataset.py bare excepts

**Bug**: Two `except Exception:` blocks in dataset.py swallow errors silently.

**Fix**: Replace with specific exception handling and warnings.

**File**: `tinylab/data/dataset.py`
**Lines**: 224, 549

**Patch for line 224**:
```python
# Current:
            def token_to_id(self, token: str) -> Optional[int]:
                try:
                    enc = _tok.encode(token)
                    return enc.ids[0] if enc.ids else None
                except Exception:
                    return None

# Fixed:
            def token_to_id(self, token: str) -> Optional[int]:
                try:
                    enc = _tok.encode(token)
                    return enc.ids[0] if enc.ids else None
                except Exception as e:
                    warnings.warn(f"AMX token_to_id failed for token {token!r}: {e}")
                    return None
```

**Patch for line 549**:
```python
# Current:
            if getattr(self, "_tokenizer_type", None) == "amx_bpe":
                try:
                    from tokenizers import Tokenizer
                    # ...
                except Exception as e:
                    warnings.warn(f"AMX tokenizer unavailable for loss mask: {e}")
            else:
                # unicode: byte-pattern search
                # ...
            if not found:
                loss_mask = torch.ones_like(batch, dtype=batch.dtype)

# The line 549 one is already using warnings.warn, but it should also handle the case
# where no turn:assistant marker is found for amx_bpe — currently it falls through
# to the same "not found" branch which is correct, but the warning should be more specific.
```

## Phase 4: Remove print() statements from core training loop

**Bug**: 20+ `print()` calls in `loop.py` should use `warnings.warn()` for consistency with OSS hygiene standards.

**Fix**: Replace critical print statements with `warnings.warn()`. Console prints are acceptable for training progress, but they should be flushed and consistent.

**File**: `tinylab/train/loop.py`

**Changes**:
- Line 80: `print("Starting training loop...")` → `warnings.warn("Starting training loop...")`
- Line 277: `print(f"Reached target tokens...")` → keep as print (training progress)
- Line 281: `print(f"Interrupted at step...")` → keep as print (user-facing message)
- Lines 393-400: Final metrics prints → keep as print (user-facing output)
- Lines 853-864: Snapshot prints → keep as print (training progress)
- Lines 917, 923, 990-993, 1011, 1028: Validation prints → keep as print (training progress)

**Note**: The print statements for training progress are acceptable for OSS — they provide real-time feedback to users. The key is to ensure they're flushed and formatted consistently.

## Phase 5: Fix models.py print statements

**Bug**: `models.py` has 14 `print()` calls in model factory functions. These should use `warnings.warn()` for consistency.

**File**: `tinylab/train/models.py`

**Changes**: Replace all print statements in model factory functions with `warnings.warn()`.

## Phase 6: Verify no hardcoded fallbacks

**Bug**: Several files have hardcoded fallback values (e.g., `think_token_id = 11` in loop.py line 455).

**Fix**: These are intentional fallbacks for when reasoning tokens aren't found. They should be documented as such with a warning.

**File**: `tinylab/train/loop.py`
**Lines**: 455-458

**Patch**:
```python
# Current (lines 455-458):
        think_token_id = 11
        think_end_token_id = 12
        answer_token_id = 13
        answer_end_token_id = 14

# Fixed:
        warnings.warn("Reasoning tokens not found in tokenizer. Using fallback IDs (11-14). "
                     "This may cause incorrect behavior.")
        think_token_id = 11
        think_end_token_id = 12
        answer_token_id = 13
        answer_end_token_id = 14
```

## Phase 7: Verify dataset.py _process_batch IndexError guard

**Bug**: Already fixed in previous round (line 438-439: `if not batch_texts: return`).

**Status**: ✅ VERIFIED

## Phase 8: Final verification

1. Run `pytest tests/` — expect 61/61 passing
2. Verify imports work: `from tinylab.train.loop import training_loop`
3. Verify dataset imports: `from tinylab.data.dataset import create_dataset, create_dataloader`
4. Verify model imports: `from tinylab.train.models import build_model, count_params`
5. Check for any remaining bare excepts or print statements in core files

## Execution Order

Execute phases 1-8 sequentially. Each phase must pass tests before proceeding.
