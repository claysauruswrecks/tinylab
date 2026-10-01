---
title: M2R Launch System
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [launch, grid, slug-builder, experiment-config, wandb, makefile]
sources: [m2r/bench/launch.py, m2r/train.py, m2r/bench/experiments_grid_all.yaml, m2r/bench/experiments_rlt_grid.yaml, Makefile]
confidence: high
state: current
---

# M2R Launch System

## Overview

M2R uses a grid-based experiment launcher (`m2r/bench/launch.py`) with YAML experiment configs and Makefile targets for reproducible training runs.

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
- **`make train-all`**: Run all experiments from `experiments_grid_all.yaml`
- **`make rlt-grid`**: Run RLT experiments from `experiments_rlt_grid.yaml`
- **`make train-all TOTAL_TOKENS=N`**: Override token count
- **`make rlt-grid-smoke`**: 1M token smoke test for RLT grid
- **`make rlt-grid-1m`**: 1M token RLT grid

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
