---
title: "Harvest grid metrics + make train-fast"
author: couchetard
created: "2026-10-09"
status: draft
---

# Harvest grid metrics + make train-fast

## Goal

Add metrics harvesting to the existing `make train-all` grid run, then use those metrics to power a new `make train-fast` command that selects the top 10 fastest experiments by throughput (tok/s).

## Current State

- `make train-all` runs 222 experiments sequentially via `launch.py`
- Each experiment logs `tok_per_sec`, `loss`, `l3_mb`, `efficiency_ratio` to W&B
- No structured local output of per-experiment metrics
- No way to select experiments based on performance

## Design

### Phase 0: Source review (done)

Read `launch.py`, `train.py`, and the training loop to identify where metrics are available and where to inject harvesting.

Key files:
- `tinylab/bench/runners/launch.py` — grid runner, orchestrates experiments
- `m2r/train.py` — training loop, computes `tok_per_sec`, `loss`, `l3_mb`, `efficiency_ratio`
- `tinylab/model/factory.py` (or equivalent) — model creation, needed for param count

### Phase 1: Metrics output from train.py

**File:** `m2r/train.py`

When the training loop exits (success or failure), write a JSON summary file:

```json
{
  "run_slug": "v0-d_model128-lr0.001-...",
  "status": "success",
  "throughput_tok_s": 185432.5,
  "loss": 3.214,
  "params": 1234567,
  "l3_mb": 4.8,
  "efficiency_ratio": 57742.3,
  "duration_s": 342.7,
  "tokens_seen": 10000000,
  "timestamp": "2026-10-09T12:00:00Z"
}
```

Implementation:
- At the end of `train.py`'s `main()` function (or in a `finally` block), compute/collect:
  - `throughput_tok_s` — already computed as `tokens_seen / elapsed`
  - `loss` — final loss value from the training loop
  - `params` — from `model.num_parameters()` or `config`
  - `l3_mb` — already computed: `stored * bytes_per_param / 1024^2`
  - `efficiency_ratio` — already computed: `tok_per_sec / loss`
  - `status` — "success" or "failed"
  - `duration_s` — total training time
  - `run_slug` — the W&B run slug used
- Write to `wandb/metrics-{run_slug}.json` (or a configurable output dir)

### Phase 2: Metrics aggregation in launch.py

**File:** `tinylab/bench/runners/launch.py`

After each experiment subprocess completes:
1. Look for the metrics JSON file (same directory as W&B output, or passed as a known path)
2. Read the JSON and append to `bench/output/grid_metrics.jsonl`
3. The JSONL file accumulates results across runs:
   ```jsonl
   {"run_slug": "...", "model": "v0", "d_model": 128, "throughput_tok_s": 185432.5, "loss": 3.214, "params": 1234567, "l3_mb": 4.8, "status": "success", "duration_s": 342.7}
   {"run_slug": "...", "model": "v1", "d_model": 128, "throughput_tok_s": 45123.1, "loss": 5.891, "params": 2345678, "l3_mb": 8.9, "status": "success", "duration_s": 567.2}
   ...
   ```

Implementation:
- After `subprocess.run()` returns, check for the metrics file
- If found, parse JSON and write one line to the JSONL
- If not found (experiment crashed before writing), write a failure entry with `status: "failed"`
- Create `bench/output/` directory if it doesn't exist

### Phase 3: `bench/select_fastest.py`

**File:** `tinylab/bench/select_fastest.py`

New script that reads `bench/output/grid_metrics.jsonl` and selects the top N experiments by throughput.

Usage:
```bash
uv run tinylab/bench/select_fastest.py --top 10 --output bench/output/fastest10.yaml
```

Output is a YAML file with the selected experiments, compatible with the existing `launch.py` grid runner:
```yaml
wandb_project: m2r-gridbench
experiments:
  - model: v0
    d_model: 128
    n_layers: 1
    lr: 0.001
    ...  # all original params
  - model: v0
    d_model: 128
    ...
  # (10 experiments total)
```

Selection criteria:
- Filter out failed experiments
- Sort by `throughput_tok_s` descending
- Pick top N
- Preserve all original experiment parameters (not just metrics)

To get original parameters, `select_fastest.py` needs access to the experiment definitions. Options:
- Read from `experiments_grid_all.yaml` and match on `run_slug`
- Store run_slug in the JSONL alongside the original config params
- Best: `launch.py` writes the full config + metrics to JSONL (no need to cross-reference)

### Phase 4: `make train-fast`

**File:** `Makefile`

New target:
```makefile
train-fast:
	@uv run tinylab/bench/select_fastest.py --top 10 --output bench/output/fastest10.yaml
	@PYTHONPATH=.. uv run tinylab/bench/runners/launch.py bench/output/fastest10.yaml
```

Optional: allow overriding N via environment variable:
```makefile
train-fast:
	@uv run tinylab/bench/select_fastest.py --top ${N:-10} --output bench/output/fastest${N:-10}.yaml
	@PYTHONPATH=.. uv run tinylab/bench/runners/launch.py bench/output/fastest${N:-10}.yaml
```

### Phase 5: Metrics report

Optional enhancement: a summary report after `make train-all` completes:

```bash
uv run tinylab/bench/select_fastest.py --report bench/output/grid_metrics.jsonl
```

Output:
```
Top 10 by throughput (tok/s):
  1. v0-d_model128-lr0.001-n_layers1-window64-reason  291432 tok/s  loss=2.847  params=1.2M  L3=4.8MB
  2. v0-d_model128-lr0.001-n_layers1-window128-reason  278193 tok/s  loss=3.102  params=1.2M  L3=4.8MB
  ...
  10. v0-d_model256-lr0.001-n_layers1-window64-reason  145832 tok/s  loss=3.456  params=4.8M  L3=19.2MB

Total experiments: 222
Successful: 218 (98.2%)
Failed: 4 (1.8%)
Median throughput: 98234 tok/s
```

## Files to modify/create

1. **`m2r/train.py`** — Add metrics JSON output at end of training loop
2. **`tinylab/bench/runners/launch.py`** — Read metrics JSON after each experiment, append to JSONL
3. **`tinylab/bench/select_fastest.py`** — New: read JSONL, select top N, write YAML
4. **`Makefile`** — Add `train-fast` target
5. **`bench/output/`** — New directory for metrics output

## Dependencies

- `train.py` already computes `tok_per_sec`, `loss`, `l3_mb`, `efficiency_ratio` — no new computation needed
- `model.num_parameters()` provides param count
- `yaml` (PyYAML or built-in) for YAML output in `select_fastest.py`
- `json` (built-in) for JSON/JSONL

## Trade-offs

- **Metrics in train.py vs launch.py**: Putting metrics output in `train.py` keeps it self-contained (works even when run standalone). `launch.py` just reads the file. This is cleaner than having `launch.py` try to parse training output.
- **JSONL vs CSV**: JSONL preserves nested structure and is easier to extend. CSV is simpler but loses structure.
- **Run slug matching**: Storing full config + metrics in JSONL avoids the need to cross-reference with YAML files.
- **`make train-fast` vs separate script**: A Makefile target is convenient but limits flexibility. The `select_fastest.py` script can be used standalone for reports too.

## Completed
- Phase 0: Source review done
- Phase 1: Metrics JSON output in `train.py` — writes `wandb/metrics-{run_slug}.json` on exit with throughput, loss, params, L3, efficiency, duration, and full config
- Phase 2: Metrics aggregation in `launch.py` — harvests JSON after each experiment, appends to `bench/output/grid_metrics.jsonl` (deduplication via run_slug)
- Phase 3: `bench/select_fastest.py` — reads JSONL, filters failures, sorts by throughput, picks top N, writes YAML compatible with launch.py
- Phase 4: `make train-fast` — `make train-fast N=10` selects top 10 fastest and re-runs them
- Phase 5: Report mode — `uv run tinylab/bench/select_fastest.py --report` prints human-readable grid summary

## Remaining Items

- Re-run `make train-all` to verify metrics JSONL is populated
- Verify `make train-fast` works with real metrics data
- Verify metrics match W&B data
