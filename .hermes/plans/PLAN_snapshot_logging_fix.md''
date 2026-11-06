# Plan: Fix Snapshot Logging Bugs

## Phase 0: Source Review

### Root Cause Analysis

The snapshot log at step 200 shows 8 distinct issues. Here is the trace through the code:

**Issue 1: Input starts mid-record, contains reasoning:start**
- **Source:** `train.py:922` calls `split_prompt_and_response(input_text, tokenizer_type)` which splits at the **LAST** `turn:assistant` marker.
- **Problem:** The input sequence contains multiple records concatenated (the dataset streams tokens across record boundaries). The `split_prompt_and_response` function splits at the last `turn:assistant`, but the INPUT section shows everything from that point forward — which includes the assistant response AND the NEXT record's user prompt up to the end. The input should show ONLY the prompt portion (up to `turn:assistant`), not the response that follows.
- **Fix:** The INPUT section should show the decoded input up to the last `turn:assistant` marker only. Currently `input_prompt` is set to `text[:idx]` which is correct, BUT the `ids_to_text_unicode` function is decoding the full `input_ids` tensor which contains multiple concatenated records. The split works correctly on decoded text, but the real problem is that the dataset's `_buffer` sliding window cuts across record boundaries.

**Issue 2: Math symbols misplaced after "Answer: 6"**
- **Source:** `train.py:954` prints `f"  {snapshot_target}"` — the × symbols appear AFTER "Answer: 6" and BEFORE `reasoning:end` in the log.
- **Problem:** The raw dataset has clean text: "So, we multiply the number of choices for each spot: 3 × 2 × 1 = 6.\nAnswer: 6". The × symbols are in the MIDDLE of the arithmetic, BEFORE "Answer: 6". But the snapshot log shows:
  ```
  So, we multiply the number of choices for each spot: 3  2  1 = 6.
  Answer: 6
  ××<|atom:m2rlab:v0:reasoning:end|>
  ```
  The × symbols are MISSING from the arithmetic line and appear AFTER "Answer: 6". This is because the buffer contains multiple records. The × from the current record's arithmetic is correctly decoded, but the × from an ADJACENT record's solution bleeds into the TARGET section because the buffer window cuts across record boundaries. The `split_prompt_and_response` splits at the LAST `turn:assistant`, and the target response includes text that extends beyond the current record.
- **Verdict:** This is a BUG caused by the same root cause as Issues 1, 3, 4, 5, 6: the 4096-token buffer contains multiple records. Fix: truncate to single record (Tasks 1, 3).

**Issue 3: Second record appears after eot token**
- **Source:** `dataset.py:480-483` — the `_process_batch` method yields fixed-length sequences from a sliding buffer.
- **Problem:** The dataset buffer (`self._buffer`) is a continuous token stream. When `seq_length=4096` (as shown in the log: `input_tokens=4096`), each sequence is 4096 tokens long. Since records are much shorter than 4096 tokens, each batch window contains ~8 full records concatenated. The snapshot shows the last record's assistant response plus the beginning of the next record.
- **Fix:** We need to truncate the snapshot to show only ONE record. The `split_prompt_and_response` function splits at the LAST `turn:assistant`, but this still captures the response which includes the NEXT record's content up to the end of the 4096-token window.

**Issue 4: 8 dataset records shown instead of 1**
- **Source:** Same as Issue 3 — the 4096-token sequence contains ~8 records.
- **Fix:** Truncate to a single record by splitting at `turn:user` markers and showing only the relevant record.

**Issue 5: INPUT/TARGET mismatch**
- **Source:** `train.py:945-947` — `snapshot_input` = prompt from input_ids, `snapshot_target` = response from target (labels).
- **Problem:** The INPUT shows text starting mid-record ("3, a 5, and an 8.") because the buffer window cuts across records. The TARGET shows `reasoning:start` followed by text from a DIFFERENT record (the Rahyu percentage question). This happens because `input_ids` and `labels` are the SAME tensor (both are `seq` from the dataset), so they contain the same 4096 tokens. The `split_prompt_and_response` function splits BOTH at the last `turn:assistant`, but the INPUT gets the prompt part while TARGET gets the response part. Since the buffer contains multiple records, the split point depends on where the last `turn:assistant` falls in the 4096-token window.
- **Fix:** Truncate both input and target to a single record before splitting.

**Issue 6: TARGET ends with eot → turn:user → "Wha"**
- **Source:** `train.py:946` — `snapshot_target = target_response` which is everything after the last `turn:assistant`.
- **Problem:** The target response includes the full assistant response for the last record, PLUS the next record's user prompt ("Wha" is the start of "What number does the model show?"). Since the buffer is 4096 tokens and records are short, the "response" portion extends into the next record.
- **Fix:** Truncate the response at the next `turn:user` or `eot` marker.

**Issue 7: PREDICTION shows repeating [9116]**
- **Source:** `train.py:864` — greedy decode uses `argmax(dim=-1)`.
- **Problem:** Token ID 9116 is being repeatedly generated. This is likely a **model artifact** — the model is stuck in a loop generating the same token. With an untrained or early-training model, argmax can converge to a single high-probability token (often a pad-like or common token). Token 9116 in the unicode tokenizer maps to byte value 9116 - 11 = 9105, which is outside ASCII range. The `[9116]` notation is correct (it's a high token ID shown as `[N]`).
- **Root cause:** The model is early in training (step 200) and the argmax is picking a single token repeatedly. This is expected behavior for an untrained model, but the snapshot should still show the actual generated tokens with their special token markers visible.
- **Fix:** This is a model behavior issue, not a snapshot code bug. The snapshot correctly shows what the model generated. However, we should cap the generation to a reasonable length and show the tokens properly decoded.

**Issue 8: gen_tokens=1089 but fewer tokens shown**
- **Source:** `train.py:961` — `gen_tokens={len(generated[0]) if generated is not None else 0}`.
- **Problem:** `generated` starts as `prompt_ids.clone()` (the prompt tokens) and appends each generated token. So `len(generated[0])` = prompt length + generated tokens. The prompt is ~4096 tokens (the full input) minus the assistant position, plus the generated tokens. But wait — the `assistant_pos` search at line 772 looks for the PUA byte sequence `F3 B0 80 01` (turn:assistant). If this is not found, `assistant_pos = None` and `prompt_ids = input_ids` (the full 4096 tokens). Then 16 tokens are appended (max_new_tokens=16 default), so `gen_tokens = 4096 + 16 = 4112`. But the log shows 1089, which means `assistant_pos` WAS found and the prompt was ~1073 tokens, plus 16 generated = 1089.
- **Problem:** The prompt length is ~1073 tokens because the buffer cut the sequence so the last `turn:assistant` is at position ~1073. The generation loop runs `min(max_new_tokens, 128)` = 16 iterations, but the model generates EOS tokens (ID 0) quickly and the loop breaks at line 866. Actually, looking more carefully, the model generates 9116 repeatedly, not EOS. So 16 tokens are appended to ~1073 = 1089.
- **Why fewer tokens shown:** The `gen_text` is decoded via `ids_to_text_unicode`, which skips pad tokens (ID 0) and only shows printable characters. Token 9116 is shown as `[9116]` (visible marker for high IDs). So the displayed prediction shows `[9116]` 16 times, but the `gen_tokens` count includes ALL tokens in the generated tensor (prompt + generated).
- **Fix:** The `gen_tokens` count should show only the newly generated tokens, not the prompt length. Change to `len(generated[0]) - len(prompt_ids[0])` or track generation count separately.

### Summary of Fixes Needed

| # | Issue | Root Cause | Fix |
|---|-------|-----------|-----|
| 1 | Input starts mid-record | Buffer cuts across records | Truncate to single record before display |
| 2 | Math symbols (×, ÷) after reasoning:end | The × from "3 × 2 × 1 = 6" appears AFTER "Answer: 6" in the log, not within the arithmetic. Root cause: the × bytes (0xC3, 0x97) are displaced because the buffer contains multiple records and the × from an adjacent record bleeds into the TARGET section. Fix: truncate to single record (Tasks 1, 3). |
| 3 | Next record after eot | Buffer contains 8+ records | Truncate to single record |
| 4 | 8 records shown | Same as #3 | Truncate to single record |
| 5 | INPUT/TARGET mismatch | Both decode same buffer, split at different points | Truncate to single record first |
| 6 | TARGET leaks into next record | Response extends to end of 4096-token window | Truncate response at next record boundary |
| 7 | Repeating [9116] | Model stuck in token loop (early training) | NOT A BUG — correct behavior |
| 8 | gen_tokens=1089 vs displayed | Count includes prompt tokens | Show only generated token count |

## Phase 1: Implementation

### Task 1: Truncate snapshot to single record

**File:** `train.py`, function `full_io_snapshot()`

**Change:** After decoding `input_text` and `target_text` (lines 889-891), add a helper to truncate to the most recent complete record:

```python
def truncate_to_single_record(text, tokenizer_type):
    """Truncate decoded text to the most recent complete record.
    
    A complete record spans from turn:user to eot (inclusive).
    For multi-record sequences, find the last eot and return only
    content up to that point.
    """
    if tokenizer_type == "amx_bpe":
        return text[:2000]  # BPE has no markers, show first portion
    
    eot_marker = "<|atom:m2rlab:v0:eot|>"
    last_eot = text.rfind(eot_marker)
    if last_eot >= 0:
        # Return up to and including the last eot
        return text[:last_eot + len(eot_marker)]
    # No eot found — return first 2000 chars
    return text[:2000]
```

Apply this to `input_text` and `target_text` BEFORE the `split_prompt_and_response` calls (line 922).

### Task 2: Fix gen_tokens count

**File:** `train.py`, line 961

**Change:** Track the prompt length separately and compute generated count as:

```python
prompt_len = len(prompt_ids[0]) if prompt_ids is not None else len(input_ids[0])
gen_count = len(generated[0]) - prompt_len if generated is not None else 0
```

Update the footer line to use `gen_count`.

### Task 3: Truncate target response at record boundary

**File:** `train.py`, after `split_prompt_and_response`

**Change:** After extracting `target_response`, truncate it at the next `eot` or `turn:user` marker to prevent leaking into the next record:

```python
# Truncate target response at next record boundary
if tokenizer_type != "amx_bpe":
    next_record_markers = ["<|atom:m2rlab:v0:eot|>", "<|atom:m2rlab:v0:turn:user|>"]
    for marker in next_record_markers:
        idx = target_response.find(marker)
        if idx >= 0:
            target_response = target_response[:idx]
            break
```

### Task 4: Add display cap for prediction

**File:** `train.py`, after generation

**Change:** Cap the displayed prediction to a reasonable length (e.g., 500 chars or 64 tokens) so the snapshot is readable:

```python
# Cap prediction display to last 500 chars for readability
if len(snapshot_gen) > 500:
    snapshot_gen = "... " + snapshot_gen[-500:]
```

## Phase 2: Tests

### Task 5: Update existing tests

**File:** `test_snapshot_decoding.py` and `test_snapshot_rendering.py`

**Changes:**
1. Update `test_snapshot_target_is_not_empty` — the target should now contain only ONE record's response, not the full buffer.
2. Add new test: `test_snapshot_single_record` — verify that the snapshot contains only one complete record (from `turn:user` to `eot`).
3. Add new test: `test_gen_tokens_count` — verify that `gen_tokens` shows only the number of newly generated tokens, not the prompt length.
4. Add new test: `test_no_record_leakage` — verify that the TARGET section does not contain content from the next record (no `turn:user` or `eot` markers within the response).

## Trade-offs

- **Truncating to single record:** Loses visibility into multi-record context that the model actually sees. Mitigation: the loss and token counts still reflect the full sequence. The snapshot is a debugging tool, not a complete diagnostic.
- **Capping prediction display:** May truncate long model outputs. Mitigation: use "..." prefix to indicate truncation.
- **gen_tokens count change:** Changes the reported number, but makes it more accurate for debugging purposes.
