# Train-All Fixes Plan

## Goal
Fix three issues in the `make train-all` pipeline:
1. `total_tokens` not honored — experiments run past the specified token budget.
2. Throughput-based early stopping not working — slow experiments keep training to completion.
3. Inconsistent naming slug algorithms across experiment definitions — hard to read wandb dashboards.

After fixing, raise the default `total_tokens` back to 50M.

## Background
The `make train-all` command runs many experiments via `scripts/train_all.py`, which loads experiment YAML files and launches training via `train/main.py`. Three bugs prevent proper experiment control:

- **Bug 1**: `tokens_seen` increments by `config.train.tokens_per_step` (fixed at 16384) but actual tokens per batch = `1 × config.data.sequence_length` (batch_size is always 1 — see `m2r/data/dataset.py` line 614: "Because the dataset is infinite-streaming, batch_size is always 1"). When `seq_len` is changed (e.g., `--seq-len 4096`), `tokens_seen` still increments by 16384, causing a 4× drift.
- **Bug 2**: The training loop has NO throughput-based early stopping. The `early_exit` flag only applies to LoopBlock's internal hidden-state convergence (`m2r/model/loop_block.py` line 70). The whitepaper references "early stopping triggered by throughput check" but the code does not exist.
- **Bug 3**: Three different slug formats coexist:
  - `train/main.py` line 187: `"train__{model}__d{d}__{n}l__lr{lr}__{tok_tag}__{seq}__{utc_ts}"` (double-underscore, timestamp-suffixed)
  - `bench/runners/launch.py` line 59: `build_run_slug()` — dash-separated, includes ALL sweep parameters
  - `scripts/train_all.py` line 266: `"{model}__d{d_model}l{n_layers}__s{seq_len}__{tokens}M"` (double-underscore, compact, no timestamp)
  Wandb dashboards show all three formats mixed together.

## Phase 0: Source Review (before any code)
Read and confirm the root causes identified above:
1. `train/main.py` line 125: `total_steps = config.train.total_tokens // config.train.tokens_per_step` — uses fixed `tokens_per_step` (16384) to compute steps.
2. `train/loop.py` line 330: `tokens_seen += config.train.tokens_per_step` — increments by 16384 per step regardless of actual sequence length.
3. `train/loop.py` line 332: `if tokens_seen >= config.train.total_tokens: break` — compares drifted counter against target.
4. `train/loop.py` has no throughput check in the training loop.
5. `scripts/train_all.py` builds slugs inline, `train/main.py` builds slugs inline, `launch.py` has `build_run_slug()` — all three different.
6. `m2r/config.py` line 462: `TrainConfig` Pydantic model with `tokens_per_step: int = 16384` and `total_tokens: int = 1_400_000_000` (NOT 5M).
7. `scripts/train_all.py` line 357: default `total_tokens = 100_000_000` (NOT 50M).
8. `num_epochs` override (train/main.py lines 112-124) is BY DESIGN for train-top — not a bug.

## Phase 1: Fix total_tokens counting

### 1.1 Compute actual tokens per step
**File**: `train/main.py`

After the dataloader is created (after line 130, before line 138), compute the actual tokens per step:

```python
actual_tokens_per_step = config.data.sequence_length  # batch_size is always 1
```

### 1.2 Update total_steps calculation
**File**: `train/main.py`

Line 125: Replace:
```python
total_steps = config.train.total_tokens // config.train.tokens_per_step
```
With:
```python
total_steps = config.train.total_tokens // actual_tokens_per_step
```

### 1.3 Fix tokens_seen increment in training loop
**File**: `train/loop.py`

Line 330: Replace:
```python
tokens_seen += config.train.tokens_per_step
```
With:
```python
tokens_seen += config.data.sequence_length
```

### 1.4 Verify token accounting
After the fix, verify:
- If `total_tokens=100M` and `seq_len=2048`, then `actual_tokens_per_step=2048`, `total_steps=48828`, and `tokens_seen` should reach exactly ~100M.
- If `total_tokens=50M` and `seq_len=4096`, then `actual_tokens_per_step=4096`, `total_steps=12207`, and `tokens_seen` should reach exactly ~50M.

## Phase 2: Implement throughput-based early stopping

### 2.1 Add min_tok_s to TrainConfig
**File**: `m2r/config.py`

Add a new field to `TrainConfig` (around line 480):
```python
min_tok_s: float = 100.0  # stop if throughput drops below this (conservative for CPU training)
```

### 2.2 Add CLI override
**File**: `train/config.py`

Add to `apply_cli_overrides()` (around line 41):
```python
if args.min_tok_s is not None:
    object.__setattr__(config.train, "min_tok_s", args.min_tok_s)
```

Also add `--min-tok-s` to the argparse definition in `train/main.py`.

### 2.3 Add throughput check to training loop
**File**: `train/loop.py`

After line 329 (`step += 1`), before line 330 (`tokens_seen += ...`), add:
```python
# Throughput-based early stopping
elapsed = time.time() - train_start
if elapsed > 0:
    current_tok_s = tokens_seen / elapsed
    if current_tok_s < config.train.min_tok_s:
        print(f"Early stop: throughput {current_tok_s:.1f} tok/s < min {config.train.min_tok_s:.1f} tok/s")
        break
```

Note: The variable is `train_start` (set at line 328 of `train/main.py` and passed via `TrainingSession`), NOT `loop_start_time`.

### 2.4 Pass min_tok_s from train_all experiments
**File**: `scripts/train_all.py`

Allow experiments to set `min_tok_s`:
```yaml
model: codi
d_model: 512
n_layers: 6
total_tokens: 50000000
min_tok_s: 5000
```

### 2.5 Verify early stopping works
Test with a known-slow model (e.g., v2 with 12 layers). It should stop early when throughput drops below the threshold.

## Phase 3: Unify naming slug algorithm

### 3.1 Keep launch.py's build_run_slug() as the canonical function
**File**: `bench/runners/launch.py`

Do NOT create a new `slug_builder.py`. The existing `build_run_slug()` at line 59 is comprehensive — it includes ALL sweep parameters (d_model, n_layers, window, lr, seq_len, latent_tokens, fp_thresh, max_iter, prelude_layers, core_blocks, loop_r, coda_layers, moe_routes, d_state, act, layer_types, training_mode, stepsize, stepsize_decay, decay_patience, init_std, warmup, dtype, seq_len_cap, tokens_per_step). Changing its format would break the metrics file lookup at line 411 (`metrics-{run_slug}.json`).

### 3.2 Update train/main.py to use launch.py's slug
**File**: `train/main.py`

Replace the inline slug building (lines 187-195) with a call to `launch.py`'s `build_run_slug()`:

```python
from ..bench.runners.launch import build_run_slug

# Build a dict from args for slug generation
slug_dict = {
    "model": args.model,
    "d_model": config.model.d_model,
    "n_layers": config.model.n_layers,
    "seq_len": config.data.sequence_length,
    "lr": args.lr,
    "total_tokens": config.train.total_tokens,
    "window": config.model.window if hasattr(config.model, "window") else None,
}
# Include optional fields that affect model behavior
if hasattr(config.model, "latent_tokens") and config.model.latent_tokens:
    slug_dict["latent_tokens"] = config.model.latent_tokens
if args.fprm:
    slug_dict["fprm"] = True
    if hasattr(args, "fp_thresh") and args.fp_thresh is not None:
        slug_dict["fp_thresh"] = args.fp_thresh
    if hasattr(args, "max_iter") and args.max_iter is not None:
        slug_dict["max_iter"] = args.max_iter
if hasattr(config.model, "layer_types") and config.model.layer_types:
    slug_dict["layer_types"] = list(config.model.layer_types)
if hasattr(config.model, "act") and config.model.act:
    slug_dict["act"] = config.model.act

slug = build_run_slug(slug_dict) + f"_{utc_ts}"  # preserve timestamp suffix
```

### 3.3 Update scripts/train_all.py
**File**: `scripts/train_all.py`

Replace the inline slug building (around line 266) with a call to `launch.py`'s `build_run_slug()`:

```python
from m2r.bench.runners.launch import build_run_slug

slug_dict = {
    "model": model,
    "d_model": d_model,
    "n_layers": n_layers,
    "seq_len": seq_len,
    "lr": lr,
    "total_tokens": total_tokens,
}
# Include other fields as needed
run_slug = build_run_slug(slug_dict)
```

### 3.4 Slug format specification
The canonical format comes from `launch.py`'s `build_run_slug()`:
```
{model}-{d_model}{val}-{n_layers}{val}-{seq_len}{val}-{lr}{val}-{total_tokens}M-...
```
Where each field is appended as `{key}{value}` joined by dashes. The timestamp suffix (`_{utc_ts}`) is added by callers that need uniqueness.

## Phase 4: Raise default total_tokens

### 4.1 Verify current defaults
**File**: `m2r/config.py` — `TrainConfig.total_tokens: int = 1_400_000_000` (1.4B)
**File**: `scripts/train_all.py` — `default=100_000_000` (100M)
**File**: `bench/runners/launch.py` — uses `GRID_TOKENS` from `catalog.py` (verify value)

### 4.2 Update defaults after Phase 1 and Phase 2 fixes are verified
Update `TrainConfig.total_tokens` to `50_000_000` and `scripts/train_all.py` default to `50_000_000`.

## Output
After all fixes:
- `make train-all` runs experiments for exactly `total_tokens` (±1 batch)
- Slow experiments stop early when throughput drops below `min_tok_s`
- All wandb runs have consistent, human-readable slugs
- Default `total_tokens` = 50M

## Timeline
- Phase 0: 1 hour (source review, confirm root causes)
- Phase 1: 2 hours (fix total_tokens counting)
- Phase 2: 3 hours (implement throughput early stopping)
- Phase 3: 2 hours (unify naming slug algorithm)
- Phase 4: 1 hour (raise default tokens, verify)
Total: ~9 hours of work

## Success Criteria
1. Experiments run for exactly `total_tokens` (±1 batch) — no drift.
2. Throughput-based early stopping triggers when `tok/s < min_tok_s`.
3. All wandb run slugs follow the unified format.
4. Default `total_tokens` = 50M works correctly with early stopping.
5. No regression in existing experiments — existing YAML configs still work.
