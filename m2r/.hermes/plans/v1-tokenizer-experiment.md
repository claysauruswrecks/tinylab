# Plan: v1 Dual-Tokenizer Experiment (BPE vs Unicode)

## Goal
Implement Unicode (character-level) tokenizer support alongside existing BPE tokenizer in the M2R data pipeline. Train v1 with both tokenizers on LittleCurriculum (10M tokens each) and compare convergence.

## Current State
- `m2r/data/dataset.py`: `TokenizedDataset` class using BPE tokenizer (NVIDIA-Nemotron-Nano-9B-v2, 131k vocab clipped to 16k)
- `m2r/train.py`: Training loop, `--seq-len` CLI arg, model building (v0/v1), W&B logging
- `m2r/data/__init__.py`: Exports `TokenizedDataset`, `create_dataset`, etc.
- Model embed table size = `vocab_size` (config default 16384)
- Protocol tokens (atomic special tokens) are already defined in wiki: `<|scx:v1:...|>` namespace

## Chunk 1: Unicode Tokenizer Implementation

**File:** `m2r/data/tokenizer.py` (new file)
**What it does:** A `UnicodeTokenizer` class that implements the same interface as the BPE tokenizer's `tokenizer()` call used in `TokenizedDataset._process_batch()`.

```python
# Key API contract (what TokenizedDataset._process_batch() calls):
#   encoded = tokenizer(texts, truncation=False, padding=False, return_tensors=None)
#   for ids in encoded["input_ids"]:
#       buffer.extend(ids)
#
# So UnicodeTokenizer must have a __call__ method returning
#   {"input_ids": list[list[int]]}
# where each inner list has integer token IDs.
```

**Implementation:**
- Build a vocabulary from the first N characters seen in a corpus sample (or use a fixed charset: printable ASCII + common Unicode)
- Each unique character maps to a token ID (0-255 for ASCII, extended for UTF-8)
- Support `vocab_size` parameter: default 512 (covers ASCII + common extended chars)
- Provide `encode(text) -> list[int]` method
- Handle unknown characters gracefully (fallback to `<unk>` token ID)

**Key properties:**
- `vocab_size` property returns the vocabulary size
- No subword merging — each token is a character
- Deterministic: same character always maps to same ID
- No download needed — fully local

**Done:**
- [ ] `UnicodeTokenizer` class with `vocab_size`, `encode()`, `__call__()`
- [ ] Vocabulary is fixed-size (512 entries by default)
- [ ] Handles UTF-8 encoding properly (takes bytes, not str)
- [ ] Returns `{"input_ids": [[int, ...]]}` from `__call__()`

## Chunk 2: Update TokenizedDataset to Support Both Tokenizers

**File:** `m2r/data/dataset.py` (modify)
**What it does:** Add `tokenizer_type` parameter to `TokenizedDataset.__init__()`.

**Changes:**
- Add `tokenizer_type: str = "bpe"` parameter to `__init__`
- When `tokenizer_type == "bpe"`: use existing `ensure_tokenizer()` path
- When `tokenizer_type == "unicode"`: instantiate `UnicodeTokenizer` from Chunk 1
- Pass `vocab_size` from config to the Unicode tokenizer (for embedding table size)
- Update docstring to document both modes

**Boundary:** DO NOT change the `__iter__()` output — it still yields `torch.Tensor` of shape `[seq_length]`. Only the tokenization step changes.

**Done:**
- [ ] `TokenizedDataset(tokenizer_type="bpe")` works as before (no regression)
- [ ] `TokenizedDataset(tokenizer_type="unicode")` uses UnicodeTokenizer
- [ ] `vocab_size` parameter correctly sizes the embed table in both modes
- [ ] `create_dataset()` forwards tokenizer_type kwarg

## Chunk 3: Update train.py to Support Tokenizer Type CLI

**File:** `m2r/train.py` (modify)
**File:** `m2r/data/__init__.py` (modify to export `UnicodeTokenizer`)

**Changes:**
- Add `--tokenizer-type` CLI argument to `train.py` (default: "bpe")
- Forward `tokenizer_type` to `TokenizedDataset()` constructor
- Log tokenizer type in W&B config
- Export `UnicodeTokenizer` from `m2r/data/__init__.py`

**Done:**
- [ ] `python -m m2r.train --tokenizer-type bpe` works (no regression)
- [ ] `python -m m2r.train --tokenizer-type unicode` instantiates Unicode tokenizer
- [ ] W&B run config includes `tokenizer_type` field

## Chunk 4: Integration Test

**File:** `m2r/tests/test_unicode_tokenizer.py` (new file)
**File:** `m2r/tests/test_dataset_tokenizer_types.py` (new file)

**Tests:**
- Unicode tokenizer encodes known text deterministically
- Vocab size is respected (no IDs >= vocab_size)
- TokenizedDataset works with both tokenizer types (1 batch of real data)
- No regression in BPE path

**Done:**
- [ ] All new tests pass
- [ ] Existing tests still pass

## Chunk 5: Training Scripts for v1 BPE + Unicode Comparison

**File:** `m2r/scripts/train_v1_comparison.sh` (new file)
**File:** `m2r/bench/bench_v1_tokenizers.py` (new file)

**What it does:** Script and bench runner to train both variants and compare.

**Done:**
- [ ] Bash script launches both v1-BPE and v1-Unicode training runs
- [ ] Bench script compares final loss, val_loss, throughput
