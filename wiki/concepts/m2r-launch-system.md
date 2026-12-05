---
---
title: M2R Launch System
created: 2026-09-30
updated: 2026-10-20
type: concept
tags: [launch, grid, slug-builder, experiment-config, wandb, makefile]
sources: [tinylab/bench/launch.py, tinylab/train.py, tinylab/bench/experiments_grid_all.yaml, tinylab/bench/experiments_rlt_grid.yaml, Makefile]
confidence: high
state: current
---

# M2R Launch System

## Overview

M2R uses a grid-based experiment launcher (`tinylab/bench/launch.py`) with YAML experiment configs and Makefile targets for reproducible training runs.

## Components

### launch.py
- **Purpose**: Serial experiment launcher — runs experiments one at a time from YAML config
- **Key functions**:
  - `load_config(path)`: Load YAML experiment config
  - `build_train_args(exp)`: Build CLI arguments for train.py
  - `build_run_slug(exp)`: Generate unique run name for W&B
  - `launch_experiment(exp, config)`: Run single experiment via subprocess

### Slug Builder
- **Purpose**: Generate unique run names for W&B and checkpoint files
- **Inputs**: `model_type`, `d_model`, `encoder_layers`, `decoder_layers`, `n_layers`, `sliding_window`, `readout`, `seq_len`
- **Output format**: `v0-rlt-d128-l2-e1-dec1-tied-s512`
- **Key fields**:
  - `model_type` prefix (v0, v1, v2, hybrid, rlt, etc.)
  - `d{d_model}` — model dimension
  - `l{n_layers}` or `e{encoder_layers}/dec{decoder_layers}` — layer count
  - `w{sliding_window}` — SWA window size
  - `{readout}` — tied or factorized
  - `s{seq_len}` — sequence length

### Makefile Targets

**Training:**
- **`make help`**: Print all available targets, grouped by category (training, benchmarking, RLT grid, utility, pipeline). Shows variable overrides.
- **`make train-all`**: Run ~222 experiments at 500k tokens (configurable via `TOTAL_TOKENS`). W&B project: `m2r-train-all`. Harvests metrics to `bench/output/grid_metrics.jsonl`.
- **`make train-fast`**: Run `select_fastest.py --top 10` on grid_metrics.jsonl, write `fastest10.yaml`, re-run top-10 at 1B tokens. W&B project: `m2r-train-fast`. Selects by composite score (geometric mean of training × inference throughput).
- **`make train-top`**: Read `fastest10.yaml`, pick #1 model, generate `train_top.yaml` with `total_tokens: 1629040640` (5 epochs), run it. W&B project: `m2r-train-top`.
- **`make train-pipeline`**: Chain `train-all → train-fast → train-top` sequentially.
- **`make train`**: Alias for `train-all`.
- **`make train-full`**: Train v0-rlt-d128-l2-e1-dec1-tied-s512 on 3 datasets (500M tokens per dataset).
- **`make train-all-smoke`**: 1M-token smoke test (all model types).
- **`make train-all-parallel`**: Parallel grid runner (requires `WORKERS=N`).

**Benchmarking:**
- **`make bench` / `make bench-quick`**: Run `bench-speed`, `bench-layers`, `bench-v1`.
- **`make bench-smoke`**: Same as bench-quick, notes that BBH/MuSR/ARC-Challenge require lm-eval-harness.
- **`make bench-smoke-all`**: Unified smoke test for all 16 model families, 1 seq len, 1 layer, 3 steps.
- **`make bench-all`**: Unified benchmark for all 16 families, configurable seq lengths via `SEQ_LENS`.
- **`make bench-speed`**: v0 vs v1 forward/backward speed comparison.
- **`make bench-layers`**: Component-level latency benchmarks (v0).
- **`make bench-v1`**: v1 component benchmarks + equivalence tests.

**RLT Grid:**
- **`make rlt-grid-smoke`**: 1M token smoke test (4 exp).
- **`make rlt-grid-1m`**: 1M token RLT grid (6 exp).
- **`make rlt-grid`**: `$(TOTAL_TOKENS)` token RLT grid (6 exp).
- **`make rlt-grid-smoke-all`**: Full grid + all models, 1M tokens.

**Utility:**
- **`make dry-run`**: Print training commands without executing.
- **`make clean`**: Remove `wandb-data/metrics-*.json` and `bench/output/` (safe, preserves checkpoints and logs).
- **`make clean-all`**: Remove all generated artifacts including `wandb-data/`, `bench/output/`, `checkpoints/`, and all log files.

**Variables:**
- `TOTAL_TOKENS=N`: Override token count (default: 500000).
- `N=N`: Override top-N for train-fast (default: 10).
- `WORKERS=N`: Number of parallel workers for train-all-parallel (default: 4).
- `SEQ_LENS=4096`: Comma-separated seq lengths for bench-all.

### Experiment Configs
- **`experiments_grid_all.yaml`**: 31 experiments covering all model families
- **`experiments_rlt_grid.yaml`**: 6 RLT-specific experiments (tied/factorized × layer configs)

## Known Issues Fixed (2026-09-30)

### Identical W&B Run Names
- **Problem**: All RLT experiments had identical slug `v0-rlt-d128-l2-s512`
- **Root cause**: Slug builder did not include `encoder_layers`, `decoder_layers`, or `readout`
- **Fix**: Updated `build_run_slug()` to include these fields; changed `d{decoder_layers}` prefix to `dec{decoder_layers}` to avoid collision with `d_model`
- **Also**: Added `--encoder-layers`, `--decoder-layers`, `--readout` CLI args to `train.py`

### CLI Argument Support
- **Problem**: `train.py` lacked argparse definitions for `encoder_layers`, `decoder_layers`, `readout`
- **Fix**: Added `--encoder-layers`, `--decoder-layers`, `--readout` arguments; added override logic to apply to `config.model`; added to `model_kwargs` for W&B logging

## W&B Integration
- Run names are derived from slug builder output
- Config is logged via `wandb.init(config=model_kwargs)`
- Project naming: `m2r-gridbench-{tokens}m-{timestamp}`

## See Also

- [[m2r-250m-grid-results|M2R 250M Grid Results]] — grid output
- [[m2r-training-empirics|M2R Training Empirics]] — analysis of grid results
