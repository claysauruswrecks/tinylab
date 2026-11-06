# Handoff Document — Nemotron Pretraining Pipeline
**Date:** 2026-10-30
**Author:** Previous shift
**Next Shift:** Onboarding engineer / principal engineer
**Status:** IN PROGRESS — Training failed, needs fix

---

## Active Goal

Train our fastest 6-layer model (`composition`) over the NVIDIA Nemotron Pretrain Specialized dataset (4 configs, ~8.4B tokens total) for at least 1 epoch. Then proceed through SFT datasets, inference verification, wiki updates, and OSS cleanup.

---

## Current State Summary

### What's Done
1. **Dataset inspection completed** — All 4 Nemotron pretrain configs inspected and verified (Formal-Logic, Economics, Multiple-Choice, Unconditional-Algorithmic). Each has `text`, `license`, `metadata`, `uuid` columns. Text is plain string.
2. **Staged training plan written** — `plans/nemotron-pretrain-staged-plan.md` details the full pipeline.
3. **Grid metrics analysis done** — Latest grid run (`20261020_233415`) has 222 experiments. Fastest 6-layer model is `composition` at 90,095 train tok/s, 38 infer tok/s.
4. **5-axis score normalization fixed** — Corrected ranges in `loop.py` to match actual grid data.
5. **Metric persistence fixed** — `five_axis_score` and `best_score` now saved to `grid_metrics.jsonl`.
6. **OSS cleanup done** — Wiki index fixed, CONTRIBUTING.md added, tests organized, whitepaper moved, scripts updated with Nemotron examples.
7. **Composition model patched** — Added `enable_compile()` method (was missing, caused failure).
8. **Datasets downloaded** — Pretrain dataset is 65.0 GB in HF cache.

### What's Pending
1. **Fix CompositionModel training** — Model crashes with `AttributeError: 'CompositionModel' object has no attribute 'compiled_loss'`. Need to add this method or fix the training loop.
2. **Run composition training** — Once fixed, run `composition` model over Formal-Logic config (2.1B tokens).
3. **Run remaining 3 pretrain configs** — Economics, Multiple-Choice, Unconditional-Algorithmic.
4. **SFT training** — After pretrain, run SFT datasets (Math, OpenCodeReasoning, etc.).
5. **Inference verification** — Load trained model, query via OpenAI-compatible API, check for mode collapse.
6. **Wiki updates** — Update research log and whitepaper.
7. **Final OSS cleanup** — Polish repo for release.

---

## Key Files

### Configs
- `tinylab/bench/experiments_nemotron_pretrain.yaml` — Main Nemotron pretrain config (4 experiments, 2.1B tokens each)
- `tinylab/bench/experiments_composition_formal_logic.yaml` — Composition model config (for first run)
- `plans/nemotron-pretrain-staged-plan.md` — Full training plan

### Code
- `tinylab/model/composition_model.py` — Composition model (just patched with `enable_compile`)
- `tinylab/train/models.py` — Model registry and factory
- `tinylab/train/main.py` — Training entry point (line 324 calls `compiled_loss` — this is where it fails)
- `tinylab/train/__main__.py` — CLI entry point
- `tinylab/data/nemotron_datasets.py` — Nemotron dataset loading config
- `tinylab/data/tokenized_dataset.py` — Tokenization (MISSING from data dir — check if it's elsewhere)
- `tinylab/bench/runners/launch.py` — Experiment launcher (correct entry point)

### Scripts
- `scripts/train_base.py` — Base training script with `build_cmd_hf()` helper
- `scripts/dl-datasets.sh` — Dataset download script
- `scripts/inspect_nemotron_pretrain.py` — Inspect pretrain records
- `scripts/inspect_nemotron_sft.py` — Inspect SFT records
- `scripts/inspect_nemotron_oc.py` — Inspect OpenCodeReasoning records

### Data
- HF Cache: `~/.cache/huggingface/hub/datasets--nvidia--Nemotron-Pretraining-Specialized-v1.1` (65.0 GB)
- Grid metrics: `tinylab/bench/output/20261020_233415/grid_metrics.jsonl` (222 experiments)

---

## Critical Bugs to Fix

### 1. CompositionModel Missing `compiled_loss` Method

**Error:**
```
AttributeError: 'CompositionModel' object has no attribute 'compiled_loss'
```

**Location:** `tinylab/train/main.py` line 324

**Root cause:** The training loop calls `model.compiled_loss(...)` but `CompositionModel` doesn't have this method. Other models (like `v0`) have it.

**Fix approach:**
- Check how `v0` model implements `compiled_loss` in `tinylab/model/`
- Copy or adapt that implementation to `CompositionModel`
- The method should wrap the forward pass + loss computation with compiled graph

### 2. Missing `tokenized_dataset.py`

The file `tinylab/data/tokenized_dataset.py` is referenced in code but not found in the data directory. Search for it:

```bash
find . -name "tokenized_dataset.py" -type f
```

It may be in a different location or may have been deleted during cleanup.

---

## Training Commands

### To run composition model (after fixing bug):
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -m tinylab.bench.runners.launch \
  --config bench/experiments_composition_formal_logic.yaml \
  --total-tokens 2100000000 \
  --wandb-project m2r-composition-formal-logic \
  --output-dir bench/output
```

### To run all 4 Nemotron pretrain configs:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -m tinylab.bench.runners.launch \
  --config bench/experiments_nemotron_pretrain.yaml \
  --total-tokens 2100000000 \
  --wandb-project m2r-nemotron-pretrain \
  --output-dir bench/output
```

### To check training progress:
```bash
tail -f tinylab/bench/output/grid_run.log
```

---

## Throughput Thresholds

- **Fastest models:** train >= 100k tok/s, infer >= 100 tok/s
- **Early stop threshold:** train < 25k tok/s, infer < 25 tok/s
- **Current fastest 6-layer:** `composition` at 90k train / 38 infer (close to thresholds)

---

## 5-Axis Score Normalization Ranges

From `tinylab/bench/utils/score.py` (derived from 222 experiments):
- `train_tok_s`: 271–186,000
- `infer_tok_s`: 0.3–272
- `inv_val_loss`: 1.17–10,000
- `inv_l3_mb`: 1/140–1/7
- `inv_params`: 1/36.7M–1/2.1M

---

## Dataset Details

### Nemotron Pretrain Specialized v1.1
- **Total:** ~8.4B tokens, ~4.5M rows
- **Config 1 — Formal-Logic:** 490,648 rows, ~0.9B tokens
- **Config 2 — Economics:** 345,455 rows, ~0.9B tokens
- **Config 3 — Multiple-Choice:** 3,529,348 rows, ~5.9B tokens
- **Config 4 — Unconditional-Algorithmic:** 181,236 rows, ~0.7B tokens
- **Columns:** `text`, `license`, `metadata`, `uuid`
- **Format:** Plain text strings

### SFT Datasets (not yet downloaded)
- Nemotron-SFT-Math-v4: `messages` column
- OpenCodeReasoning: `input` + `output` columns

---

## Git Status

### Modified files (unstaged):
- `tinylab/model/composition_model.py` — Added `enable_compile()` method

### Untracked files:
- `tinylab/bench/experiments_composition_formal_logic.yaml` — New config
- `scripts/dl-datasets.sh` — Dataset download script
- `scripts/inspect_nemotron_*.py` — Dataset inspection scripts

### Staged/committed recently:
- `4d91569` plans: add staged nemotron pretrain plan
- `c2f9136` fix: correct 5-axis score normalization ranges
- `96fe64c` train: persist five_axis_score to metrics JSON
- `d4cfdd7` m2r: update nemotron pretrain config for 8.4B tokens

---

## Important Constraints

1. **CPU-only** — Never use GPU unless explicitly directed
2. **One training at a time** — Avoid L3 cache thrashing
3. **NEVER delete datasets** — Without explicit permission
4. **Keep old training scripts working** — Reproducibility for OSS
5. **Don't remove models** — User explicitly forbade this
6. **Use `uv run`** — For all Python execution
7. **Entry point is `tinylab.bench.runners.launch`** — Not `tinylab.train`

---

## Next Steps (Priority Order)

1. **Fix `compiled_loss` bug** in CompositionModel — This is the blocker
2. **Run composition training** on Formal-Logic config
3. **Verify training runs** — Check logs, throughput, loss progression
4. **Run remaining 3 pretrain configs** sequentially
5. **Proceed to SFT training** when pretrain completes
6. **Inference verification** and wiki updates after SFT

---

## Questions for Next Shift

1. Should we proceed with `composition` model even though it doesn't meet the 100k/100 thresholds? (It's the fastest 6-layer model we have.)
2. Do we want to try other 6-layer models if `composition` fails?
3. Should we run all 4 pretrain configs in one grid run or sequentially?
4. Any preference on SFT dataset ordering?

---

## Reference: AMX v0 Baseline

- **Token count:** ~4.91B tokens
- **Nemotron Pretrain:** ~8.4B tokens (over the AMX baseline)
- **Goal:** Run through full Nemotron dataset at least once (1 epoch), maybe 2 epochs later

---

## File: experiments_composition_formal_logic.yaml

```yaml
data_source: huggingface
dataset_name: nvidia/Nemotron-Pretraining-Specialized-v1.1
tokenizer_type: amx_bpe

experiments:
  - name: composition-nemo-formal-logic
    model: composition
    lr: 3e-4
    warmup: 1000
    weight_decay: 0.1
    grad_clip: 1.0
    seq_len: 2048
    total_tokens: 2100000000
    tokens_per_step: 65536
    dtype: bf16
    wandb_offline: true
    compile: true
    dataset_config: Nemotron-Pretraining-Formal-Logic
```

---

## File: plans/nemotron-pretrain-staged-plan.md

Full staged plan is in this file. Key phases:
1. Dataset inspection (DONE)
2. Pretrain composition on Formal-Logic (IN PROGRESS — blocked)
3. Pretrain on remaining 3 configs
4. SFT training
5. Inference verification
6. Wiki/whitepaper updates
7. OSS cleanup

---

**End of handoff doc.**
