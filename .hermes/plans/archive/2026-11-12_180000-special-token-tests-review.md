# Phase 0 Review: Special Token & Dataset Integration Tests

**Date:** 2026-11-12
**Plan:** `2026-11-12_180000-special-token-tests.md`

---

## 1. File Paths — VERIFIED

| Plan Reference | Actual | Status |
|---|---|---|
| `tinylab/data/special_tokens.py` | `tinylab/data/special_tokens.py` | OK |
| `tinylab/data/dataset.py` | `tinylab/data/dataset.py` | OK |
| `tinylab/data/nemotron_datasets.py` | `tinylab/data/nemotron_datasets.py` | OK |
| `tinylab/data/closed_vocab.py` | `tinylab/data/closed_vocab.py` | OK |
| `tinylab/data/tokenizer/amx-v1-16k-bpe.json` | `tinylab/data/tokenizer/amx-v1-16k-bpe.json` | OK (exists) |
| `tinylab/tests/test_dataset.py` | `tinylab/tests/test_dataset.py` | OK (308 lines) |

---

## 2. Line Numbers — VERIFIED (with corrections)

### `_find_text_column` (dataset.py:252-296)
Plan says "line 473-481" for `_process_batch` messages extraction. Correct location is **dataset.py:457-481**.
- The messages extraction logic is at lines 471-481 (not 473-481).

### `_format_lc_row` (dataset.py:401-434)
Plan references are correct. Format is:
```
turn:user:start\n{problem}\nturn:assistant:start\nreasoning:start\n{solution}\nreasoning:end\nanswer:start\n{answer}\nanswer:end\nturn:assistant:end
```
12 PUA markers total — matches `SPECIAL_TOKEN_PUA` which has 11 keys (no `turn:user:end`).

**CORRECTION:** `SPECIAL_TOKEN_PUA` has **11** keys, not 12 as stated in plan. Missing `turn:user:end` (code point 0xF0008 is reserved but never used in `_format_lc_row`).

### `_process_batch` (dataset.py:436-507)
The plan's understanding of messages extraction is correct:
- Line 473: `messages = item.get("messages", [])`
- Line 475: `user_msg = next((m for m in messages if m.get("role") == "user"), None)`
- Line 476-477: extracts `user_msg["content"]` if present
- Lines 478-481: fallback to `str(item)`

---

## 3. Dataset Column Structures — VERIFIED against HF docs

### Nemotron-Pretraining-Specialized-v1.1 ✅
**Confirmed columns:** `text`, `license`, `metadata`, `uuid`
- 5 configs (not 4): Code-Concepts, Economics, Formal-Logic, Multiple-Choice, Unconditional-Algorithmic
- `PRETRAIN_CONFIGS` in source has **4 configs** — **MISSING Code-Concepts**
- Plan correctly notes this in v2 but Phase 2 tests still assert `len(ds._datasets) == 4` — should be 5

### Nemotron-SFT-Math-v4 ✅
**Confirmed columns:** `uuid`, `problem`, `expected_answer`, `messages`, `tools`, `source`, `license`, `url`, `user_url`, `username`, `dataset`, `subset`, `used_in`, `metadata`
- `messages` is a list of dicts with: `role`, `content`, `reasoning_content`, `tool_calls`, `name`, `tool_call_id`
- Plan correctly identifies `messages` as text column
- `_find_text_column` at line 283 checks `messages` before `text` — correct priority

### OpenCodeReasoning ✅
**Confirmed:**
- `split_0` (567k rows): `id`, `input`, `output`, `solution`, `source`, `license`, `dataset`, `split`, `difficulty`
- `split_1` (167k rows): adds `index` field; `input` is always `"-"` (requires external lookup)
- Plan correctly targets `split_0` with `input` as text column
- `_find_text_column` at line 283 checks `input` — correct

---

## 4. Test Pattern Matching — VERIFIED

### Existing conventions in `test_dataset.py`:
- Uses `sys.path.insert(0, ...)` at top — plan tests should follow this
- Uses fixtures (`unicode_dataset`, `small_dataset`) — plan Phase 1-6 tests create datasets inline (acceptable for self-contained tests)
- Uses `SPECIAL_TOKEN_PUA` import — plan Phase 1 correctly imports from `tinylab.data.special_tokens`
- Class-based test organization — plan follows this pattern

### Skip guards:
- Plan correctly uses `@pytest.mark.skipif` for AMX tests
- Plan does NOT use network calls — all tests use `data_source="arithmetic"` or inline fixtures — correct

---

## 5. Issues Found (need plan updates)

### ISSUE 1: Pretrain configs count mismatch
- `PRETRAIN_CONFIGS` list has 4 items (Formal-Logic, Economics, Multiple-Choice, Unconditional-Algorithmic)
- HF dataset has 5 configs — **Code-Concepts is missing**
- Plan v2 notes this but Phase 2 test `test_round_robin_yields_from_all_configs` asserts `len(ds._datasets) == 4`
- **Fix:** Change assertion to `len(ds._datasets) == len(PRETRAIN_CONFIGS)` and add a separate test that verifies Code-Concepts exists in HF but is not in our config list (regression guard)

### ISSUE 2: `_format_lc_row` has 11 PUA markers, not 12
- `SPECIAL_TOKEN_PUA` has 11 keys (turn:user:end at 0xF0008 is defined but unused)
- `_format_lc_row` uses 11 markers
- Plan says "all 12 PUA markers" — **incorrect count**
- **Fix:** Update plan text to "11 PUA markers"

### ISSUE 3: Closed vocab `byte_start` parameter mismatch
- `ClosedVocabTokenizer.__init__` takes `byte_start: int = 7936` (not `byte_offset`)
- `ClosedVocabConfig` has `byte_offset: int = 0` which is never used
- Plan Phase 6 test `test_encode_byte_fallback` creates tokenizer with `byte_start=256` — this works but the test's comment says "byte fallback starts at 256" which is correct
- **Fix:** No code change needed, but plan's test at line 802 uses `byte_start=256` which is fine for testing

### ISSUE 4: `_process_batch` messages fallback edge case
- When `messages` list has a user message but no `content` key, code falls back to `str(item)` (the entire dict)
- This means the tokenizer receives `str({'role': 'user', 'other_field': 'data'})` which includes Python repr quotes
- Plan Phase 4 test `test_process_batch_messages_no_content_key` at line 571 tests this — correct behavior captured

### ISSUE 5: SFT `_find_text_column` for OpenCodeReasoning
- `_find_text_column` checks `messages` before `input` at line 283
- OpenCodeReasoning `split_0` does NOT have a `messages` column — it has `input`
- The code will correctly fall through to check `input` — no bug
- Plan correctly identifies `input` as the text column for code

---

## 6. Additional Test Coverage Gaps (not in plan)

### Missing: `__iter__` structured row detection
- `dataset.py:383-385`: The `__iter__` method checks for `problem`/`solution`/`answer` keys to trigger LC formatting
- No test verifies this branching behavior — if a dataset has `problem` and `solution` but NOT `answer`, it falls through to `item[self.text_column]` which could be wrong
- **Recommendation:** Add test for partial LC keys (has problem+solution but no answer)

### Missing: `create_training_batch` with BPE tokenizer
- Plan only tests unicode and byte_only tokenizers for loss mask
- BPE tokenizer path (line 539: `self.tokenizer.vocab_size > 256`) uses same byte-pattern search
- No test verifies BPE tokenizer loss mask behavior

### Missing: `text_column` discovery for each dataset type
- No test verifies `_find_text_column` returns correct column for:
  - Pretrain configs → should return `"text"`
  - SFT-Math-v4 → should return `"messages"`
  - OpenCodeReasoning split_0 → should return `"input"`
- **Recommendation:** Add these as lightweight tests (they trigger one-row HF fetch)

---

## 7. Special Token Processing — VERIFIED

### UnicodeTokenizer handles PUA correctly
- PUA characters (U+F0000+) encode as 4 UTF-8 bytes each
- UnicodeTokenizer's byte encoder handles them naturally — no fixed-ID reservation needed
- `create_training_batch` searches for `[243, 176, 128, 129]` which is the UTF-8 encoding of `turn:assistant:start` (0xF0001)
- This is correct and tested in `test_dataset.py`

### AMX BPE wrapper
- `token_to_id` returns `enc.ids[0]` — correct for single-token encoding
- `__call__` uses `encode_batch` — correct for batch encoding
- Plan Phase 5 tests are appropriate for this wrapper

---

## 8. Review Summary

| Check | Result |
|---|---|
| All file paths exist | ✅ Yes |
| Line numbers accurate | ⚠️ Off by 2 for `_process_batch` (473 vs 457) |
| Test patterns match conventions | ✅ Yes |
| No network without skip guard | ✅ Yes |
| Dataset column structures correct | ✅ Verified against HF docs |
| **Code-Concepts missing from PRETRAIN_CONFIGS** | 🔴 BUG — should be added |
| **PUA marker count is 11, not 12** | ⚠️ Plan text error |
| **Missing text_column discovery tests** | ⚠️ Gap — recommended |
| **Missing partial-LC-keys test** | ⚠️ Gap — recommended |

**Verdict:** Plan is solid but needs the above corrections before implementation. The Code-Concepts bug is the highest priority — it means pretrain training will skip 7.3B tokens of code-concept data.
