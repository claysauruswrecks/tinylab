# Data Pipeline Review — Training, Snapshot Logging, and Record Separation

## Goal

Review, test, and ensure correctness of the data process during training. The pipeline should:
1. Take the math split from the dataset
2. Apply train/val split
3. Process data with special tokens (PUA markers)
4. Split user/assistant turns
5. Present 1 record at a time to the model during training

Models are chat bot LLMs — they should train and run inference like regular LLMs but as fast as possible on CPUs.

## Data Flow: Raw Dataset → Model → Snapshot

### Step 1: Dataset Loading (`m2r/data/dataset.py`)

**Source:** `littlelearner/LittleCurriculum-Chat` config `math` (HuggingFace streaming)

```
Row format: {"problem": str, "solution": str, "answer": str, ...}
Columns discovered: "problem" (priority over "text", "instruction")
```

**Text column discovery** (`_find_text_column`, line 245):
- HuggingFace source with "problem" + "solution" + "answer" columns → returns `"problem"`
- The full dict (with all 3 fields) is passed through the iterator (line 371-373)

### Step 2: Streaming & Formatting (`TokenizedDataset.__iter__` + `_process_batch`)

**Iterator** (line 353):
- Yields from dataset["train"] in batches of 8
- If row has `problem` + `solution` + `answer` → passes the full dict to `_process_batch`
- Otherwise extracts `item[text_column]` or `item["messages"]`

**Formatting** (`_process_batch`, line 424):
- For LC-style rows: calls `_format_lc_row(problem, answer, solution)` (line 448-454)
- `_format_lc_row` (line 389): produces:
  ```
  <|atom:m2rlab:v0:turn:user|>
  {problem text}
  <|atom:m2rlab:v0:turn:assistant|>
  <|atom:m2rlab:v0:reasoning:start|>
  {solution text}
  <|atom:m2rlab:v0:reasoning:end|>
  <|atom:m2rlab:v0:final:start|>
  {answer text}
  <|atom:m2rlab:v0:final:end|>
  <|atom:m2rlab:v0:eot|>
  ```
- Tokenizes the formatted text with `self.tokenizer()` (line 471)
- Appends token IDs to `self._buffer` (line 479)
- Yields fixed-length `[seq_length]` tensors by slicing the buffer (line 481-484)

**Key insight:** The buffer accumulates tokens across multiple records. Each yielded tensor may span **multiple LC records**. The sequence is a continuous stream.

### Step 3: Training Batch Creation (`create_training_batch`)

**Loss mask logic** (line 492-534):
- `labels` = `input_ids` (standard next-token prediction)
- For unicode tokenizer (vocab_size > 256): searches for `turn:assistant` PUA marker (bytes `F3 B0 80 81`)
- Masks positions `0..i+3` (through the 4th byte of the PUA marker)
- Everything after the PUA marker is graded (loss_mask=1)
- If no PUA marker found → full sequence graded

**Critical:** The loss mask uses the **first** `turn:assistant` in the sequence. Since the sequence may span multiple records, this finds the first assistant turn — which could be in the middle of a record if the previous record's EOT was not included.

### Step 4: Training Loop (`m2r/train/loop.py`)

**Batch extraction** (line 84-86):
```python
input_ids = batch["input_ids"].to(device)
labels = batch["labels"].to(device)
loss_mask = batch.get("loss_mask", None)
```

**Padded to fit model window** (line 98-130):
- `_pad_to_fit()` pads sequences to be divisible by `min(64, max(1, T // 2))`
- Also ensures divisibility by SWA window if present

**Snapshot call** (line 827):
```python
full_io_snapshot(
    model, input_ids, labels, tokenizer,
    device=device, max_new_tokens=_snap_tokens,
    tokenizer_type=args.tokenizer_type,
    tokenizer_cache=tk_cache,
    reasoning_mode=reasoning_mode,
    return_latency=True,
)
```

### Step 5: Snapshot Logging (`m2r/train/snapshot.py`)

**`full_io_snapshot` function** (line 276):

1. Finds `assistant_pos` by searching for `turn:assistant` PUA bytes (line 333-348)
2. For generation: uses `input_ids[:, :assistant_pos]` as the prompt (line 396-399)
3. Generates tokens greedily (or with reasoning mode sampling)
4. Computes loss via `align_next_token()`

**The display logic** (line 670-739):

**`truncate_to_single_record()`** (line 621):
- Searches for EOT marker (bytes `F3 B0 80 8A`)
- Slices to the position of EOT
- Falls back to `raw_ids[:2000]` if no EOT found
- Decodes the sliced tokens via `ids_to_text_unicode()`

**`split_target_from_input()`** (line 679):
- Finds `turn:assistant` marker in the decoded text
- Returns everything after it as the "target"

**The display** (line 774-787):
```
[INPUT]
  snapshot_input  (from truncate_to_single_record)

[TARGET]
  snapshot_target (from split_target_from_input)

[PREDICTION]
  snapshot_gen    (from model generation)

[loss=X.XXXX]
```

## Bugs Identified

### Bug 1: Input/Target Records Smashed Together

**Root cause:** `truncate_to_single_record()` searches for EOT marker, but the input sequence may not contain an EOT (it's a continuous stream from multiple records). When no EOT is found, it falls back to `raw_ids[:2000]` which may contain:
- Partial content from the middle of one record
- Complete content of the next record
- The EOT from the previous record (if it happened to be in the first 2000 tokens)

**Result:** The [INPUT] section shows "smashed" content — parts of multiple records concatenated.

### Bug 2: Target Extraction Mismatch

**Root cause:** `split_target_from_input()` searches for `turn:assistant` in the **decoded text**, not in the token IDs. If the input contains multiple `turn:assistant` markers (from multiple records in the stream), the **last** one is used (via `rfind()` in `split_prompt_and_response` but the input text is already truncated by `truncate_to_single_record`).

**Result:** The [TARGET] may show content from a different record than the [INPUT].

### Bug 3: Snapshot Generates from Assistant Position, But Displays Full Input

**Root cause:** The snapshot generates tokens from `assistant_pos` (correct), but the [INPUT] display shows the full truncated input (which may include content before the first assistant turn from a previous record).

**Result:** The [INPUT] and [PREDICTION] may not correspond to the same logical record.

### Bug 4: Missing `sample_datasets.py` Script

The script `m2r/scripts/sample_datasets.py` was deleted in commit `59d09fd`. Only a broken symlink `sample_dataset.py` → `sample_datasets.py` remains. This script was the **only end-to-end verification tool** for the data pipeline.

## The Sample Script (Restored from git)

The recovered `sample_datasets.py` (from commit `474c87d`, 339 lines) provides:
1. Dataset sampling with raw text display
2. Tokenization verification
3. `build_loss_mask()` — mirrors `create_training_batch` mask logic
4. `find_turn_assistant_pos()` — mirrors PUA detection
5. `show_training_batch()` — full pipeline visualization
6. Full pipeline test using `TokenizedDataset`

The script's `build_loss_mask()` matches `dataset.py.create_training_batch()` exactly:
- Both mask positions 0..i+3 where i+3 is the 4th byte of `turn:assistant`
- Both only apply masking for unicode tokenizer (vocab_size > 256)

## Fix Strategy

### Fix 1: Align Snapshot Display with Training Data

The snapshot should use the **same** `turn:assistant` position detection as `create_training_batch`:
- Instead of `truncate_to_single_record()` (EOT-based), use `turn:assistant` position to define record boundaries
- The [INPUT] should show content from `turn:user` to `turn:assistant`
- The [TARGET] should show content from `turn:assistant` to the next `turn:user` or EOT
- The [PREDICTION] should show what the model generated after `turn:assistant`

### Fix 2: Restore `sample_datasets.py`

Restore the script from git commit `474c87d` and fix the symlink. This is essential for ongoing pipeline verification.

### Fix 3: Add Snapshot Verification Test

Add a test that validates:
1. Snapshot input starts with `turn:user` marker
2. Snapshot target starts with `turn:assistant` marker  
3. Snapshot prediction starts after `turn:assistant`
4. No smashed records (single logical record per snapshot)

## Files to Modify

1. `m2r/train/snapshot.py` — Fix `truncate_to_single_record` to use `turn:assistant` position instead of EOT
2. `m2r/scripts/sample_datasets.py` — Restore from git
3. `m2r/scripts/sample_dataset.py` — Fix symlink
4. `m2r/tests/test_snapshot_logging.py` — Add snapshot verification tests

## Test Plan

1. Run existing `test_sample_script_loss_mask.py` — verify mask consistency
2. Run restored `sample_datasets.py` — verify full pipeline output
3. Run new snapshot verification tests — verify display correctness
4. Manual inspection: run training with snapshot logging, verify output is readable
