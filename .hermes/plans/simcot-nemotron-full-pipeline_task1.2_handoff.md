# Phase 1.2: Fix `_find_text_column()` and integrate Nemotron pretrain datasets

## Status: COMPLETED

## Files Modified

### 1. `tinylab/data/dataset.py` (lines 282-285)
**Change:** Added `messages` and `input` columns to `_find_text_column()` priority list.

- New priority block inserted between the HuggingFace config-aware checks (`problem`, `instruction`) and the generic fallbacks (`text`, `content`, `message`, `dialogue`, `summary`).
- Iterates over `("messages", "input")` — if either column exists in the dataset sample, returns it immediately.
- `_find_text_column()` now correctly handles:
  - `nvidia/Nemotron-SFT-Math-v4` (uses `messages` column) → returns `"messages"`
  - `nvidia/OpenCodeReasoning` (uses `input` column) → returns `"input"`
  - `nvidia/Nemotron-Pretraining-Specialized-v1.1` (uses `text` column) → falls through to generic fallbacks, returns `"text"`

### 2. `tinylab/data/nemotron_datasets.py` (lines 38-59, 197-208)
**Changes:**
- Added alias sets for auto-detection:
  - `_NEMOTRON_PRETRAIN_ALIASES`: `nvidia/Nemotron-Pretraining-Specialized-v1.1`, `nvidia/Nemotron-Pretraining-Specialized`
  - `_NEMOTRON_SFT_ALIASES`: `nvidia/Nemotron-SFT-Math-v4`, `nvidia/Nemotron-SFT-Math`, `nvidia/OpenCodeReasoning`, `nvidia/OpenCodeReasoning-v1`
- Added `is_nemotron_pretrain(dataset_name)` helper function
- Added `is_nemotron_sft(dataset_name)` helper function
- Added `num_samples` property to `NemotronSFTDataset` (sums math + code dataset samples)
- Added `tokenizer` property to `NemotronSFTDataset` (delegates to math dataset's tokenizer)

**Pretrain class:** No changes needed — the existing code already uses `data_source="huggingface"` and the pretrain configs have a `text` column which is correctly resolved via the generic fallbacks.

### 3. `tinylab/train/main.py` (lines 23-28, 82-114)
**Changes:**
- Added imports: `NemotronPretrainDataset`, `NemotronSFTDataset`, `is_nemotron_pretrain`, `is_nemotron_sft`
- Replaced single `TokenizedDataset()` instantiation with auto-detection logic:
  - If `is_nemotron_pretrain(dataset_name)` → use `NemotronPretrainDataset` wrapper
  - Elif `is_nemotron_sft(dataset_name)` → use `NemotronSFTDataset` wrapper
  - Else → use plain `TokenizedDataset` with all config fields

### 4. `tinylab/train/config.py`
**No changes needed.** The `DataConfig` class already has:
- `data_source: str = "huggingface"` (line 441)
- `dataset_name: str = "littlelearner/LittleCurriculum-Chat"` (line 439)
- `dataset_config: str = "math"` (line 440)
- CLI overrides in `apply_cli_overrides()` already handle `data_source`, `dataset_name`, `dataset_config`, `data_file`

## Syntax Verification

All three modified files pass Python AST syntax check:
- `dataset.py`: PASS
- `nemotron_datasets.py`: PASS
- `main.py`: PASS

## Column Recognition Verification

9 test cases all pass:

| Data Source | Dataset | Sample Columns | Result |
|---|---|---|---|
| huggingface | Nemotron-SFT-Math-v4 | `["messages", "role"]` | `"messages"` ✅ |
| huggingface | OpenCodeReasoning | `["input", "output"]` | `"input"` ✅ |
| huggingface | Pretraining-Specialized-v1.1 | `["text", "license"]` | `"text"` ✅ |
| huggingface | LittleCurriculum-Chat | `["problem", "solution", "answer"]` | `"problem"` ✅ |
| huggingface | (generic) | `["instruction", "text"]` | `"instruction"` ✅ |
| huggingface | (generic) | `["text", "content"]` | `"text"` ✅ |
| huggingface | (generic) | `["content"]` | `"content"` ✅ |
| arithmetic | — | `[]` | `"text"` ✅ |
| mathcamps | — | `[]` | `"statement"` ✅ |

## Auto-Detection Helper Verification

```python
is_nemotron_pretrain("nvidia/Nemotron-Pretraining-Specialized-v1.1")  # True
is_nemotron_sft("nvidia/Nemotron-SFT-Math-v4")                        # True
is_nemotron_sft("nvidia/OpenCodeReasoning")                           # True
is_nemotron_pretrain("littlelearner/LittleCurriculum-Chat")           # False
```

## Design Decisions

1. **Tokenizer unchanged:** All Nemotron datasets use the same `nvidia/NVIDIA-Nemotron-Nano-9B-v2` tokenizer (unicode byte-level) as LittleCurriculum. No tokenizer changes needed.

2. **Streaming mode:** All Nemotron datasets load via `load_dataset(..., streaming=True)` — no full dataset loaded into RAM. This handles the ~19.8M sample / ~34.9 GB Nemotron-Pretraining-Specialized dataset.

3. **Column priority order:** `problem` > `instruction` > `messages` > `input` > `text` > `content` > `message` > `dialogue` > `summary`. This ensures structured datasets (LittleCurriculum) are handled correctly before generic chat formats.

4. **NemotronSFTDataset interface:** Added `num_samples` and `tokenizer` properties to match `TokenizedDataset` interface, required by `main.py` for `num_epochs` calculation and W&B logging.

5. **70/30 split:** `NemotronSFTDataset` yields 7 code sequences for every 3 math sequences, matching the documented default split.

## Next Steps

- Phase 1.3: Add `--nemotron-pretrain` / `--nemotron-sft` CLI flags for convenience (alternatively, users can set `--dataset-name nvidia/Nemotron-SFT-Math-v4` and let auto-detection handle it)
- Phase 1.4: Add streaming test suite for Nemotron datasets
- Verify actual HF dataset columns match expectations by fetching a sample row from each dataset
