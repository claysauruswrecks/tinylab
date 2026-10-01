# Test Plan for M2R Training Pipeline

## Phase 0: Source Review
- Read `m2r/data/dataset.py`, `m2r/data/tokenizer.py`, `m2r/data/special_tokens.py`
- Read `m2r/model/core.py`, `m2r/model/composition_model.py`, `m2r/bench/model_variants.py`
- Read `m2r/train.py` (training loop, `full_io_snapshot`, greedy decode)
- Read `m2r/bench/launch.py` (grid launch, disabled flag, data_source passthrough)
- Read existing tests: `test_byte_tokenizer.py`, `test_unicode_tokenizer.py`, `test_dataset_tokenizer_types.py`

## Phase 1: Dataset Pipeline Tests

### 1.1 LCParquetDataset — basic construction
- **Test**: `LCParquetDataset` loads local parquet file without error.
- **Verify**: `len(dataset) > 0`, `dataset[0]` returns a dict with `input_ids` and `target_ids` keys.
- **Verify**: `input_ids` and `target_ids` are lists of integers (not numpy arrays).

### 1.2 LCParquetDataset — special token presence
- **Test**: Load a sample, decode tokens to text, verify special token markers exist.
- **Verify**: Decoded text contains `<|atom:m2rlab:v0:turn:user|>`, `<|atom:m2rlab:v0:turn:assistant|>`, `<|atom:m2rlab:v0:turn:system|>` markers.
- **Verify**: Special tokens appear at expected positions (start of user/assistant turns).

### 1.3 LCParquetDataset — sequence length distribution
- **Test**: Sample 1000 rows, record `len(input_ids)` for each.
- **Verify**: Max sequence length < `seq_len` (4096). Report min, median, max, 99th percentile.
- **Verify**: 99th percentile < `seq_len` (no truncation expected at 4096).

### 1.4 LCParquetDataset — NFKC sanitization
- **Test**: Construct dataset, verify all text was NFKC-normalized.
- **Verify**: No decomposed characters in source text (re-run NFKC and compare — should be identical).
- **Verify**: No zero-width/special Unicode chars (U+200B, U+FEFF, etc.) in decoded text.

### 1.5 LCParquetDataset — boundary conditions
- **Test**: Empty parquet file (0 rows) — should raise or return empty dataset.
- **Test**: Single-row parquet — should return dataset of length 1.
- **Test**: Very long sample (> 4096 tokens) — verify truncation behavior (no crash, warn).

## Phase 2: Tokenizer Tests

### 2.1 UnicodeTokenizer — encode/decode round-trip
- **Test**: Encode arbitrary text, decode token IDs, verify text matches original.
- **Verify**: `tokenizer.decode(tokenizer.encode(text)) == text` for ASCII, Unicode, emoji, mixed.
- **Verify**: Round-trip holds for text containing PUA characters (U+F0000+).

### 2.2 UnicodeTokenizer — special token encoding
- **Test**: Encode each of the 14 special tokens individually.
- **Verify**: Each encodes to exactly one token ID (not 4 UTF-8 byte tokens).
- **Verify**: Token IDs match `SPECIAL_TOKEN_IDS` in `special_tokens.py` (16369–16383).
- **Verify**: Decode of each ID produces the original PUA character.

### 2.3 UnicodeTokenizer — byte encoding stability
- **Test**: Encode all 256 byte values individually.
- **Verify**: Each byte maps to a unique token ID in range [0, 255].
- **Verify**: IDs 0–255 are stable across tokenizer instances (no drift).

### 2.4 UnicodeTokenizer — vocabulary size
- **Test**: `len(tokenizer.vocab)` should be 16384 (256 bytes + 16128 PUA slots).
- **Verify**: No gaps in vocabulary for byte range [0, 255].
- **Verify**: Special token IDs are within vocabulary.

### 2.5 UnicodeTokenizer — unknown token handling
- **Test**: Encode text with characters outside Unicode (if any).
- **Verify**: Graceful error or fallback (no crash, no silent data loss).

## Phase 3: Model Architecture Tests

### 3.1 Model factory — all variants
- **Test**: Call `get_model_config()` for each variant defined in `model_variants.py`.
- **Verify**: Each variant returns a valid config dict with required keys: `d_model`, `n_layers`, `n_heads`, `max_position_embeddings`, `swa_window` (if applicable).
- **Verify**: All 29 experiment configs in `experiments_grid_all.yaml` map to a valid variant.

### 3.2 Model construction — v0 (base)
- **Test**: Build `Model` with v0 config (`d128-l2-e1-dec1-tied-s512`).
- **Verify**: Model has correct layer count, head count, embedding dimension.
- **Verify**: `model.c.window` is set (SWA window size).
- **Verify**: Forward pass with random input produces valid logits (no NaN, no inf).

### 3.3 Model construction — v1 (composition)
- **Test**: Build `CompositionModel` with v1 config (`rlt-d128-l2-e2-dec2`).
- **Verify**: Model has correct number of sub-models stacked.
- **Verify**: Forward pass produces valid logits.
- **Verify**: `model.generate` attribute does NOT exist (manual decode required).

### 3.4 Model construction — all grid variants
- **Test**: Build every variant in `experiments_grid_all.yaml`.
- **Verify**: No config produces `d_model % n_heads != 0` (head dimension mismatch).
- **Verify**: No config produces negative or zero dimensions.
- **Verify**: Parameter count is consistent with formula: `4 * d_model^2 * n_layers` (approx for transformer).

### 3.5 SWA window alignment
- **Test**: Build models with various SWA window sizes (512, 1024, 2048, 4096).
- **Verify**: Window size divides evenly into `max_position_embeddings` (no chunking remainder).
- **Verify**: Forward pass with sequence length not multiple of window size works (padding handled).
- **Verify**: Attention mask is correctly applied within SWA window.

## Phase 4: Training Loop Tests

### 4.1 Training step — forward/backward
- **Test**: Run one training step with random `input_ids` and `target_ids`.
- **Verify**: Loss is a finite float (not NaN, not inf).
- **Verify**: Loss decreases over 10 consecutive steps (model is learning).
- **Verify**: `grad_norm` is finite (no gradient explosion).

### 4.2 Training step — with real data
- **Test**: Run 10 steps with `LCParquetDataset` data.
- **Verify**: Loss starts high (> 8.0) and decreases.
- **Verify**: No crashes on boundary samples (short text, long text, text with many special tokens).

### 4.3 Training step — gradient clipping
- **Test**: Run training with `max_grad_norm` set to a small value.
- **Verify**: `grad_norm` never exceeds `max_grad_norm`.
- **Verify**: Clipped gradients are applied (loss still decreases).

### 4.4 Full_io_snapshot — special token visibility
- **Test**: Run `full_io_snapshot` on a batch containing special tokens.
- **Verify**: Snapshot output shows `<|atom:m2rlab:v0:...|>` markers (not invisible PUA chars).
- **Verify**: Snapshot shows only the first sample (no concatenated records).
- **Verify**: Generated tokens are clearly separated from input tokens.
- **Verify**: Greedy decode produces valid text (no garbled output).

### 4.5 Full_io_snapshot — SWA padding
- **Test**: Run snapshot on sequences of varying lengths (not multiples of window size).
- **Verify**: No padding errors or shape mismatches.
- **Verify**: Generated tokens respect SWA window constraints.

### 4.6 Training loop — checkpoint save/load
- **Test**: Train for 10 steps, save checkpoint.
- **Verify**: Checkpoint file exists and is non-empty.
- **Test**: Load checkpoint into new model instance.
- **Verify**: Loaded model produces same logits on same input (deterministic).
- **Verify**: Optimizer state is restored (learning rate, momentum buffers).

### 4.7 Training loop — early stopping
- **Test**: Train with `total_tokens` set to a small value (e.g., 1000).
- **Verify**: Training stops after approximately 1000 tokens.
- **Verify**: No extra steps executed after stop.

## Phase 5: Grid Config / Launch Tests

### 5.1 Grid config — validity
- **Test**: Parse `experiments_grid_all.yaml` and `experiments_grid.yaml`.
- **Verify**: All experiment names are unique.
- **Verify**: All experiment configs have required keys: `model_variant`, `total_tokens`, `seq_len`.
- **Verify**: `disabled: true` experiments are correctly identified.

### 5.2 Launch — disabled experiments
- **Test**: Run `launch.py` with grid config containing disabled experiments.
- **Verify**: Disabled experiments are skipped (no training started).
- **Verify**: Non-disabled experiments run normally.
- **Verify**: Log shows which experiments were skipped and why.

### 5.3 Launch — data_source passthrough
- **Test**: Run launch with top-level `data_source: local` and `data_file` in grid.
- **Verify**: All experiments receive `data_source` and `data_file` via config merge.
- **Verify**: Experiment-level overrides (if any) take precedence over top-level defaults.

### 5.4 Launch — sequential execution
- **Test**: Run 3 experiments sequentially via `make train-all`.
- **Verify**: Experiments run one at a time (no parallelism).
- **Verify**: Failure in one experiment does not prevent subsequent experiments from running.
- **Verify**: All experiments complete (or are skipped) — no hung processes.

### 5.5 Launch — log file creation
- **Test**: Run `make train-all`.
- **Verify**: Log file is created in `logs/` directory with timestamp.
- **Verify**: Log file contains experiment names, configs, and output.
- **Verify**: Log file is append-safe (multiple runs don't corrupt previous logs).

## Phase 6: SWA Window Padding Tests

### 6.1 SWA — exact window alignment
- **Test**: Run model with sequence length exactly equal to SWA window size.
- **Verify**: No padding needed, forward pass succeeds.
- **Verify**: Attention mask is all-ones (full attention within window).

### 6.2 SWA — non-aligned sequence length
- **Test**: Run model with sequence length = window_size + 1.
- **Verify**: Padding is applied correctly (no extra tokens added beyond boundary).
- **Verify**: Attention mask correctly masks padded positions.
- **Verify**: Forward pass produces valid logits (no out-of-bounds access).

### 6.3 SWA — very short sequences
- **Test**: Run model with sequence length = 1.
- **Verify**: No crash, valid logits produced.
- **Verify**: Attention mask is correct (single position attends to itself).

### 6.4 SWA — very long sequences
- **Test**: Run model with sequence length = 2 * window_size.
- **Verify**: Two SWA chunks are processed correctly.
- **Verify**: No data leakage between chunks (each chunk only attends within its window).
- **Verify**: Output sequence length matches input sequence length.

## Phase 7: Integration Tests

### 7.1 End-to-end smoke test
- **Test**: Run training for 100 steps with `LCParquetDataset`, `seq_len=4096`, v0 model.
- **Verify**: Training completes without crash.
- **Verify**: Loss decreases over time.
- **Verify**: Checkpoint is saved at end.
- **Verify**: `full_io_snapshot` runs successfully at least once during training.

### 7.2 End-to-end full grid run
- **Test**: Run `make train-all` with all non-disabled experiments.
- **Verify**: All experiments complete (or are correctly skipped).
- **Verify**: No experiment crashes due to config mismatch.
- **Verify**: All checkpoints are saved.
- **Verify**: Log file is complete and readable.

### 7.3 Data integrity — parquet to training
- **Test**: Load parquet, run training, save checkpoint, load checkpoint, run inference.
- **Verify**: Inference output is consistent with training data distribution.
- **Verify**: Special tokens in training data are preserved through the full pipeline.
- **Verify**: No data corruption between parquet → dataset → tokenizer → model → output.

## Execution Priority

| Priority | Phase | Rationale |
|----------|-------|-----------|
| P0 | 1 — Dataset pipeline | Data is the foundation; bugs here corrupt all training |
| P0 | 2 — Tokenizer | Special token encoding was a known failure mode |
| P1 | 3 — Model architecture | Grid has 29 variants; config mismatches cause silent failures |
| P1 | 4 — Training loop | `full_io_snapshot` had multiple crashes; needs verification |
| P2 | 5 — Grid config/launch | Operational correctness; affects reproducibility |
| P2 | 6 — SWA window padding | Known crash source; needs alignment tests |
| P3 | 7 — Integration | End-to-end confidence; runs slow but validates everything |

## Test File Structure

```
m2r/tests/
├── test_dataset_pipeline.py        # Phase 1 (1.1–1.5)
├── test_tokenizer.py               # Phase 2 (2.1–2.5)
├── test_model_variants.py          # Phase 3 (3.1–3.5)
├── test_training_loop.py           # Phase 4 (4.1–4.7)
├── test_grid_launch.py             # Phase 5 (5.1–5.5)
├── test_swa_padding.py             # Phase 6 (6.1–6.4)
└── test_integration.py             # Phase 7 (7.1–7.3)
```

## Dependencies

- `pytest` for test framework
- Local parquet file (`math.parquet`) for dataset tests
- `torch` for model construction and training
- `yaml` for grid config parsing
- No external network required (all tests use local data)

## Notes

- All tests should be runnable with `pytest m2r/tests/` from the project root.
- Tests that require model construction should use small configs (e.g., `d_model=16, n_layers=1`) for speed.
- Tests that require training should use `total_tokens=1000` or fewer for smoke-test speed.
- Integration tests (Phase 7) can be marked with `@pytest.mark.slow` to skip in CI unless explicitly requested.
- Special token tests must use the actual `SPECIAL_TOKENS` and `SPECIAL_TOKEN_IDS` from `special_tokens.py`, not hardcoded values.
