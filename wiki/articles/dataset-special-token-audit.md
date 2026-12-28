---
title: Dataset Loading & Special Token Audit (Part 3)
created: 2026-12-04
type: concept
tags: []
state: current
sources: []
updated: 2026-12-04
---

# Dataset Loading & Special Token Audit (Part 3)

## 7. RECOMMENDATIONS

### Priority 1: ✅ Fix SFT-Math column discovery

COMMIT `ee02dc1` — Replaced dynamic `_find_text_column()` with explicit `_TEXT_COLUMN_MAP`. SFT-Math now uses `messages` column.

### Priority 2: ✅ Add `turn:user:end` to LC format

COMMIT `ee02dc1` — `_format_lc_row` now includes `turn:user:end` between problem and `turn:assistant:start`.

### Priority 3: ✅ Fix LC-format detection

COMMIT `ee02dc1` — Changed `answer` requirement to optional. `problem` + `solution` triggers LC format.

### Priority 4: ✅ Apply PUA ban during training

COMMIT `ee02dc1` — `create_training_batch` now masks positions where the target token value is a non-PUA-safe byte. Matches inference ban.

### Priority 5: Remove dead PUA markers (deferred)

Deferred until tool-use training. Markers kept in `special_tokens.py` as reserved for future use.

### Priority 6: ✅ Multi-turn conversation support

COMMIT `3ed6a50` — Added `_format_messages()` method. Extracts `reasoning_content` into reasoning:start/end block. Falls back to assistant content if no reasoning_content. Handles multi-turn conversations. Strips metadata fields (name, tool_call_id).

### Priority 7: Cache AMX tokenizer (deferred)

Deferred — AMX BPE not currently used in training.

## 8. SUMMARY

| Issue | Severity | Fix |
|-------|----------|-----|
| SFT-Math loses reasoning context | HIGH | ✅ Fixed — Explicit mapping in `ee02dc1` |
| Missing turn:user:end marker | MEDIUM | ✅ Fixed — Added to LC format in `ee02dc1` |
| LC-format detection too narrow | MEDIUM | ✅ Fixed — Answer is optional in `ee02dc1` |
| Multi-turn truncation | HIGH | ✅ Fixed — _format_messages in `3ed6a50` |
| AMX tokenizer reloaded every batch | MEDIUM | Deferred — Not used in training |
| Training-inference ban mismatch | MEDIUM | ✅ Fixed — PUA ban in `create_training_batch` |
| Dead PUA markers in registry | LOW | Deferred — Reserved for tool-use training |
| Round-robin config weighting | LOW | Deferred — Low priority |

## 9. COMMIT HISTORY

- `ee02dc1` — Fix data pipeline: explicit column mapping, LC format, PUA ban. Replaced dynamic column detection with explicit mapping. Added `turn:user:end` marker. Made `answer` optional in LC format. Applied PUA-safe ban during training.
- `3ed6a50` — Add multi-turn conversation support. Added `_format_messages()` method. Extracts `reasoning_content` into reasoning:start/end block. Handles multi-turn conversations. Strips metadata fields.

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
