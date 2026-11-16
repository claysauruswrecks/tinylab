# Fix Dataset Loading and Presenting Issues

## Phase 0: Source Review (Current)

### Problem Summary

The `NemotronPretrainDataset` class has two bugs that prevent stage-specific data isolation:

1. **Bug 1 — `__init__` loads ALL 4 pretrain configs regardless of stage.**
   - Location: `tinylab/data/nemotron_datasets.py:118-136`
   - Root cause: `NemotronPretrainDataset.__init__` hardcodes a loop over `PRETRAIN_CONFIGS` (line 118). It does not accept a `dataset_config` parameter. All 4 configs (Formal-Logic, Economics, Multiple-Choice, Algorithmic) are loaded into `self._datasets`.
   - Impact: Every stage sees all 4 datasets instead of just its intended one.

2. **Bug 2 — `__iter__` yields ALL sequences from one dataset before moving to the next.**
   - Location: `tinylab/data/nemotron_datasets.py:151-161`
   - Root cause: The iterator loops through each dataset in `self._datasets` and yields every sequence from that dataset (via `__iter__` on each `TokenizedDataset`) before moving to the next. This causes long stretches of homogeneous data (e.g., ~500k steps of only Formal-Logic).
   - Impact: Data variety is delayed by hundreds of thousands of steps. The training loop sees one dataset type for a very long time.

3. **Bug 3 — `_train_stage` in `main.py` does not pass `dataset_config` to `NemotronPretrainDataset`.**
   - Location: `tinylab/train/main.py:725-732`
   - Root cause: When creating `NemotronPretrainDataset`, the code passes `tokenizer_type`, `seq_length`, `cache_dir`, `seed`, and `vocab_size`. It does NOT pass `dataset_config` even though `config.data.dataset_config` is set correctly by the pipeline runner (line 631).
   - Impact: Even if `NemotronPretrainDataset` accepted a `dataset_config` parameter, it would never receive it.

### How the Pipeline Runner Sets Config

The pipeline runner in `_train_pipeline()` (main.py:591-666) correctly maps each pipeline stage to its dataset:

- Stage 1: `nemotron-pretrain-formal-logic` → `dataset_config = "Nemotron-Pretraining-Formal-Logic"`
- Stage 2: `nemotron-pretrain-economics` → `dataset_config = "Nemotron-Pretraining-Economics"`
- Stage 3: `nemotron-pretrain-multiple-choice` → `dataset_config = "Nemotron-Pretraining-Multiple-Choice"`
- Stage 4: `nemotron-pretrain-unconditional-algorithmic` → `dataset_config = "Nemotron-Pretraining-Unconditional-Algorithmic"`

The config is stored in `config.data.dataset_config` (line 631), but never passed to the dataset constructor.

### Files to Modify

| File | Change |
|------|--------|
| `tinylab/data/nemotron_datasets.py` | Add `dataset_config` parameter to `NemotronPretrainDataset.__init__`. Filter `PRETRAIN_CONFIGS` by the config name. Fix `__iter__` to yield round-robin across loaded datasets. |
| `tinylab/train/main.py` | Pass `dataset_config=config.data.dataset_config` when constructing `NemotronPretrainDataset` in both `_train_stage()` (line 726) and `train()` (line 252). |

### Decision Trade-offs

**Option A: Filter by config name (preferred)**
- `NemotronPretrainDataset` accepts `dataset_config` parameter
- In `__init__`, only load the dataset whose config name matches `dataset_config`
- This gives clean stage isolation: Stage 2 sees only Economics data
- Simple, minimal change, no data mixing between stages

**Option B: Index-based selection**
- Accept a `dataset_index` parameter (0-3)
- Load only `PRETRAIN_CONFIGS[dataset_index]`
- More brittle: depends on config ordering, harder to debug

**Decision: Option A** — cleaner API, self-documenting, matches how `TokenizedDataset` already uses `dataset_config`.

### Iteration Strategy

**Current behavior (broken):**
```
__iter__ yields: [all D0 seqs] → [all D1 seqs] → [all D2 seqs] → [all D3 seqs]
```

**Fixed behavior (Option A):**
- With `dataset_config="Nemotron-Pretraining-Economics"`, only 1 dataset loads
- `__iter__` yields from that single dataset (current behavior is fine for single dataset)
- No round-robin needed for single-dataset mode

**If multi-dataset mode is desired later:**
- Add `shuffle=True` to `__iter__` to mix datasets
- Or use `random.Random(seed).choice()` per batch

### Verification Plan

1. Add a print statement to `NemotronPretrainDataset.__init__` showing which configs were loaded
2. Verify Stage 2 logs show "Nemotron-Pretraining-Economics" in dataset creation
3. Verify training data in Stage 2 shows economics-style content (not logic puzzles)
4. Run a quick smoke test (100 steps) on Stage 2 config to confirm economics data

### Estimated Effort

- `nemotron_datasets.py`: ~15 lines changed (add parameter, filter loop)
- `main.py`: ~2 lines changed (add `dataset_config=` to 2 constructor calls)
- Total: ~17 lines of code change across 2 files
