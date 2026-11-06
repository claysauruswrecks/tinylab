# Task 1.4: Multi-Epoch Pretrain Training Config — Handoff

**Status:** Completed
**Date:** 2026-10-31

## What Was Done

### 1. Added `num_epochs` field to `DataConfig` (`m2r/config.py`)
- **File:** `m2r/config.py`, line 438
- **Change:** Added `num_epochs: int = 1` field to `DataConfig` dataclass
- **Purpose:** Provides a config-level default for multi-epoch training (default: 1 = single pass)

### 2. Added `--num-epochs` CLI override in `apply_cli_overrides()` (`tinylab/train/config.py`)
- **File:** `tinylab/train/config.py`, lines 54-55
- **Change:** Added override handler that maps `args.num_epochs` → `config.data.num_epochs`
- **Note:** The `--num-epochs` CLI flag already existed in `parse_args()` (`tinylab/train/cli.py`, line 28-33) but was not wired to the config. This change connects them.

### 3. Updated `main.py` to respect config-level `num_epochs` (`tinylab/train/main.py`)
- **File:** `tinylab/train/main.py`, lines 112-117
- **Change:** Added fallback logic: `num_epochs = config.data.num_epochs` when `args.num_epochs` is None
- **Priority chain:** CLI `--num-epochs` > config `data.num_epochs` > default (1)
- **Effect:** When `num_epochs > 1`, total_tokens is computed as `num_epochs × (num_samples × seq_length)`, and the training loop runs that many full passes through the dataset.

### 4. Streaming datasets already support multi-epoch iteration
- **Files:** `tinylab/data/dataset.py` (TokenizedDataset), `tinylab/data/nemotron_datasets.py` (NemotronPretrainDataset, NemotronSFTDataset)
- **Finding:** No changes needed. All dataset `__iter__()` methods use `while True:` infinite loops, which naturally support multi-epoch training. The training loop controls termination via `total_tokens`/step count, not dataset exhaustion.

## Verification Results

| Check | Result |
|-------|--------|
| `m2r/config.py` syntax (ast.parse) | ✅ OK |
| `tinylab/train/config.py` syntax (ast.parse) | ✅ OK |
| `tinylab/train/main.py` syntax (ast.parse) | ✅ OK |
| `--num-epochs` flag in CLI source | ✅ Present (cli.py line 28-33) |
| CLI → config override wired | ✅ Present (train/config.py line 54-55) |
| Config default `num_epochs=1` | ✅ Present (config.py line 438) |
| main.py respects config default | ✅ Present (main.py line 116-117) |

## Files Modified

1. `/Users/couchetard/openagent-workspace/private/tinylab/m2r/config.py` — Added `num_epochs: int = 1` to DataConfig
2. `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/config.py` — Added CLI override for `num_epochs`
3. `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/main.py` — Added config fallback for `num_epochs`

## Files Not Modified (Already Compatible)

- `tinylab/train/cli.py` — `--num-epochs` flag already existed in `parse_args()`
- `tinylab/data/dataset.py` — `TokenizedDataset.__iter__()` already loops infinitely
- `tinylab/data/nemotron_datasets.py` — Both wrapper datasets already loop infinitely

## Usage

```bash
# Single epoch (default)
python -m m2r.train.main --model v1 --lr 3e-3 --data-source huggingface

# 3 epochs through dataset
python -m m2r.train.main --model v1 --lr 3e-3 --num-epochs 3

# Set in config file (m2r/config.yaml or similar)
# data:
#   num_epochs: 5
```

## Notes

- The existing `TrainConfig.num_epochs` field (line 469 of config.py) is **not** used by the training loop — it was a vestigial field. The active field is now `DataConfig.num_epochs`.
- Tokenizer remains unchanged: unicode byte-level (v1 default) or AMX BPE (v0 default), as defined in `catalog.py`.
- The `--num-epochs` flag description in CLI says "Overrides --total-tokens when set" — this is correct behavior.
