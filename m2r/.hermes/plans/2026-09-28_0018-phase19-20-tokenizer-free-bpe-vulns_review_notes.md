# Phase 19/20 Plan Review Notes

> **Reviewer:** Subagent — verified every claim against actual source code.
> **Date:** 2026-09-28
> **Base commit:** 17cead7 (Phase 18)
> **Status:** ✅ MOSTLY READY — 3 bugs found that must be fixed before implementation

---

## 1. File Existence

| File | Exists? | Lines |
|------|---------|-------|
| `m2r/data/__init__.py` | ✅ Yes | 24 |
| `m2r/data/closed_vocab.py` | ✅ Yes | 438 |
| `m2r/data/tokenizer.py` | ✅ Yes | 90 |
| `m2r/data/dataset.py` | ✅ Yes | 531 |
| `m2r/train.py` | ✅ Yes | 1890 |
| `m2r/data/special_tokens.py` | ✅ Yes | 67 |
| `m2r/bench/` | ✅ Yes (exists, has __init__.py) | 16 files |

**New files to create:** All listed in the plan (byte_tokenizer.py, bpe_vulnerability.py, certification_bench.py, 5 test files) — none exist yet.

---

## 2. Line Number Verification

### `m2r/data/__init__.py` — Plan says "line 1-24"
✅ **Correct.** File is exactly 24 lines. Current __all__ (lines 13-24) does NOT include ClosedVocabTokenizer, ClosedVocabBuilder, build_closed_vocab, or ByteTokenizer.

### `m2r/data/closed_vocab.py` — Plan says "line 1-438"
✅ **Correct.** File is exactly 438 lines. Contains `ClosedVocabConfig` (dataclass), `ClosedVocabBuilder`, `ClosedVocabTokenizer`, and `build_closed_vocab()`.

### `m2r/data/tokenizer.py` — Plan says "line 1-90"
✅ **Correct.** File is exactly 90 lines. Contains `UnicodeTokenizer` class with `__init__`, `__call__`, `encode`, `decode` methods.

### `m2r/data/dataset.py` — Plan says "grep tokenizer_type"
✅ **Correct.** Tokenizer dispatch at lines 159-177:
- Line 159: `if tokenizer_type == "amx_bpe"`
- Line 161: `elif tokenizer_type == "bpe"`
- Line 165: `elif tokenizer_type == "unicode"`
- Line 173-177: `else: raise ValueError(...)`

### `m2r/train.py` — Plan says "lines 403-434" and "lines 458-465"
⚠️ **Partially correct — see Bugs section below.**

---

## 3. Export Verification: ClosedVocabTokenizer NOT exported

✅ **Confirmed.** The `__init__.py` imports and exports:
- `TokenizedDataset`, `create_dataset`, `create_dataloader`, `create_torch_dataloader`, `ensure_tokenizer` (from dataset)
- `SPECIAL_TOKENS`, `TOKEN_IDS`, `TOKEN_ID_MAP`, `register_special_tokens` (from special_tokens)
- `UnicodeTokenizer` (from tokenizer)

**None** of these are `ClosedVocabTokenizer`, `ClosedVocabBuilder`, `build_closed_vocab`, or `ByteTokenizer`. The plan's claim is **accurate**.

---

## 4. TokenizedDataset `tokenizer_type='unicode'` Branch

✅ **Confirmed at line 165.** The branch loads `UnicodeTokenizer` with `SPECIAL_TOKENS`:
```python
elif tokenizer_type == "unicode":
    from .special_tokens import SPECIAL_TOKENS
    from .tokenizer import UnicodeTokenizer
    self.tokenizer = UnicodeTokenizer(
        vocab_size=vocab_size,
        special_tokens=SPECIAL_TOKENS,
    )
```

The special_tokens list has 15 entries (SPECIAL_TOKENS + Quiet-STaR-Lite tokens), so `reserved_offset = 15`, not 11.

---

## 5. train.py Tokenizer-Type Handling — PLAN BUGS FOUND

### 🔴 BUG 1: Decode section uses `tok.reserved_offset` but no `tok` variable exists

**Plan proposes (around lines 465-477):**
```python
        elif tokenizer_type == "unicode":
            byte_val = tok_id - tok.reserved_offset
            tok_str = chr(byte_val) if 0 <= byte_val < 128 else f"[byte:{byte_val}]"
```

**Actual code (line 465-477):**
```python
            else:
                # Unicode: byte-level decoding
                if tok_id == 0:
                    tok_str = "NUL"
                elif tok_id >= 11:
                    byte_val = tok_id - 11  # HARDCODED 11
                    ...
                else:
                    tok_str = f"[SPECIAL:{tok_id}]"
```

**Problem:** The `top_k_samples` function has no `tok` variable. The existing code hardcodes `11` (the length of the original SPECIAL_TOKENS list before Quiet-STaR-Lite tokens were added). The current SPECIAL_TOKENS list has 15 entries, so the hardcoded value should be `15`, not `11`. The plan's `tok.reserved_offset` reference is **invalid** — no such variable exists in this function scope.

**Fix required:** Either pass the tokenizer as a parameter to `top_k_samples` and access `tokenizer.reserved_offset`, or use the correct hardcoded value. The plan's decode section must be rewritten.

### 🔴 BUG 2: `reserved_offset` mismatch in special_tokens handling

**Plan proposes (around line 403):**
```python
    if tokenizer_type == "unicode" and special_tokens:
        reserved_offset = 0  # computed per-tokenizer below
```

**Actual code (line 403-407):**
```python
    if tokenizer_type == "unicode" and special_tokens:
        # For Unicode tokenizer: byte IDs start at reserved_offset
        reserved_offset = 0  # computed per-tokenizer below
        for st in special_tokens:
            special_id_candidates[st] = set()
```

**Problem:** The existing code has `reserved_offset = 0` as a comment saying "computed per-tokenizer below" — but it is **never computed**. The value `reserved_offset` is set to 0 and then **never used** in the function. The actual special token ID range is determined by the hardcoded `11` in the decode section. If the plan adds `reserved_offset = 0` to the unicode branch, it doesn't change behavior since the value is never read.

**Note:** The decode section at line 470 uses `tok_id - 11` (hardcoded) but the unicode special_tokens list now has 15 entries. This means IDs 0-14 are special tokens, but the decode code only recognizes 0-10. IDs 11-14 would decode as bytes instead of special tokens. **This is a pre-existing bug** (not caused by the plan), but the plan's new branches should be aware of it.

### 🔴 BUG 3: `elif` vs `if` structure in train.py tokenizer setup

**Plan proposes (around line 409):**
```python
    elif tokenizer_type == "byte_only":
        ...
    elif tokenizer_type == "closed_vocab":
        ...
```
**before** `if tokenizer_type == "amx_bpe":`

**Actual code (lines 409-424):**
```python
    if tokenizer_type == "amx_bpe":
        ...
    elif tokenizer_type == "bpe":
        ...
```

**Problem:** Line 409 is `if`, not `elif`. The plan's use of `elif` assumes this line is already part of an if/elif chain. The fix requires changing `if tokenizer_type == "amx_bpe"` to `elif tokenizer_type == "amx_bpe"` and adding the new branches. This works but is a structural change that the plan should explicitly note.

### ⚠️ MINOR: The `special_tokens = []` patch for byte_only/closed_vocab

**Plan proposes (around line 403):**
```python
    if tokenizer_type in ("byte_only", "closed_vocab"):
        special_tokens = []
```

This is a simple, safe patch. No conflict with existing code. ✅

---

## 6. Dataset.py Patch — PLAN BUG

### 🔴 BUG 4: `build_closed_vocab([], vocab_size=vocab_size, min_freq=1)` produces empty tokenizer

**Plan proposes (for TokenizedDataset `__init__`):**
```python
        elif tokenizer_type == "closed_vocab":
            from m2r.data.closed_vocab import build_closed_vocab
            self.tokenizer = build_closed_vocab([], vocab_size=vocab_size, min_freq=1)
```

**Actual `build_closed_vocab()` behavior (closed_vocab.py line 410-438):**
```python
def build_closed_vocab(texts, vocab_size=8192, special_tokens=None, min_freq=2):
    config = ClosedVocabConfig(vocab_size=vocab_size, special_tokens=special_tokens or [], min_freq=min_freq)
    builder = ClosedVocabBuilder(config)
    builder.fit(texts)  # fits on empty list → no freq data
    tokenizer = builder.build()  # builds empty vocab
    return tokenizer
```

**Problem:** `builder.fit([])` counts zero frequencies. `_build_vocab()` then reserves special tokens and tries to add characters with `freq >= min_freq`, but with no texts, no characters have any frequency. The resulting tokenizer has **only** special tokens (empty list = 0 special tokens) and **only** byte fallback tokens (256 entries at byte_start). The vocab will be minimal/empty except for the 256-byte range.

**This is intentional for the plan** — the comment says "actual training data is applied later via _process_batch". But `_process_batch` uses `self.tokenizer()` for tokenization, and the tokenizer is already built at init time. There's no mechanism to rebuild the tokenizer with actual data.

**This will produce a tokenizer that can encode/decode (byte fallback works), but the vocab will be minimal.** For the closed-vocab training path, the plan should note this limitation or add a `rebuild(texts)` method.

---

## 7. Certification Bench — PLAN BUG

### 🔴 BUG 5: `tok_ds._tokenize_texts(texts)` doesn't exist

**Plan proposes (certification_bench.py):**
```python
        texts = corpus[:20]
        tokenized = tok_ds._tokenize_texts(texts)
```

**Actual `TokenizedDataset` class:**
- ✅ Has `__call__(texts)` — calls `self.tokenizer(texts)` → returns `{"input_ids": [[...]]}`
- ❌ **Does NOT have** `_tokenize_texts` method

**Fix:** Replace `tok_ds._tokenize_texts(texts)` with `tok_ds(texts)`. This is a simple 1-line fix.

---

## 8. ByteTokenizer Design — SOUND

The plan proposes `ByteTokenizer(UnicodeTokenizer)` inheriting `__call__` with `reserved_offset=0`. Verified:

- `UnicodeTokenizer.__init__(vocab_size=256, special_tokens=[])` → `reserved_offset = len([]) = 0` ✅
- `UnicodeTokenizer.__call__` encodes each char's UTF-8 bytes starting at ID 0, clamped to `vocab_size - 1` ✅
- `ByteTokenizer.__repr__` returns `"ByteTokenizer()"` ✅
- No conflicts with existing code ✅

---

## 9. BPE Vulnerability Analyzer — SOUND (with caveat)

The plan uses `UnicodeTokenizer` as the tokenizer for analysis. This works because:
- `token_inflation_ratio` compares BPE token count to byte count
- `token_boundary_vulnerability` uses encode/decode from the tokenizer
- `vocabulary_collision_rate` uses encode to get token IDs

The `UnicodeTokenizer` provides valid `encode()` (via `__call__` → input_ids) and `decode()` methods. ✅

**Caveat:** The analyzer class is named `BpeVulnerabilityAnalyzer` but works with any tokenizer. The tests use `UnicodeTokenizer`, not a BPE tokenizer. This is fine for a structural harness — the real BPE analysis will use `amx_bpe` or `bpe` tokenizers when available.

---

## 10. Summary of Issues

| # | Severity | Location | Issue |
|---|----------|----------|-------|
| 1 | 🔴 Critical | train.py decode section | `tok.reserved_offset` references non-existent variable; hardcoded `11` used instead |
| 2 | 🔴 Critical | train.py unicode branch | `reserved_offset = 0` is set but never used; hardcoded `11` mismatch with actual 15 special tokens |
| 3 | 🔴 Critical | train.py amx_bpe setup | Plan uses `elif` but actual code has `if`; requires structural change to convert to if/elif chain |
| 4 | ⚠️ Major | dataset.py closed_vocab branch | `build_closed_vocab([])` produces minimal/empty tokenizer; no mechanism to build from actual data |
| 5 | 🔴 Critical | certification_bench.py | `tok_ds._tokenize_texts(texts)` doesn't exist; should use `tok_ds(texts)` |

---

## 11. Plan Readiness Assessment

**The plan is 80% ready for implementation but has 3 critical bugs that will cause runtime failures:**

1. **Decode section must be rewritten** — replace `tok.reserved_offset` with either a passed tokenizer parameter or a hardcoded value. The current hardcoded `11` is itself wrong (should be `15` given current SPECIAL_TOKENS), but that's a pre-existing bug.

2. **Train.py tokenizer setup structure must change** — convert `if tokenizer_type == "amx_bpe"` to `elif` and add new branches as `elif`.

3. **Certification bench `_tokenize_texts` must be changed to `__call__`** (or `tok_ds(texts)`).

**Items to improve:**
- The `closed_vocab` dataset branch should either accept a `texts` parameter to build from actual data, or the plan should explicitly document that it uses a minimal byte-fallback-only tokenizer.
- The `reserved_offset` discrepancy (hardcoded 11 vs actual 15 special tokens) should be addressed as a separate fix, before Phase 19.

**Recommendation:** Fix the 3 critical bugs, address the closed_vocab data-loading concern, then proceed with implementation. The rest of the plan (ByteTokenizer design, BPE vulnerability analyzer, test coverage) is sound.
