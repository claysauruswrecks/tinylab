# Train-All Fixes Plan

## Goal
Fix three issues in the `make train-all` pipeline:
1. `total_tokens` not honored — experiments run past the specified token budget.
2. Throughput-based early stopping not working — slow experiments keep training to completion.
3. Inconsistent naming slug algorithms across experiment definitions — hard to read wandb dashboards.

After fixing, raise the default `total_tokens` back to 50M.

## Background
The `make train-all` command runs many experiments via `scripts/train_all.py`, which loads experiment YAML files and launches training via `train/main.py`. Three bugs prevent proper experiment control:

- **Bug 1**: `tokens_seen` increments by `config.train.tokens_per_step` (fixed at 16384) but actual tokens per batch = `batch_size × seq_len`. When these differ, `tokens_seen` drifts from real tokens processed, causing experiments to run longer or shorter than intended.
- **Bug 2**: The training loop has NO throughput-based early stopping. The `early_exit` flag only applies to LoopBlock's internal hidden-state convergence. The whitepaper references "early stopping triggered by throughput check" but the code does not exist.
- **Bug 3**: Three different slug formats coexist:
  - `train/main.py`: `"train__{model}__d{d}__{n}l__lr{lr}__{tok}__{seq}__{ts}"` (double-underscore, timestamp-suffixed)
  - `bench/runners/launch.py`'s `build_run_slug`: `"{model}-d_model{v}-n_layers{v}-..."` (dash-separated, verbose)
  - `scripts/train_all.py`: `"{model}__d{d}l{n}__s{seq}__{tokens}M"` (double-underscore, compact, no timestamp)
  Wandb dashboards show all three formats mixed together.

## Phase 0: Source Review (before any code)
Read and confirm the root causes identified above:
1. `train/main.py` line 125: `total_steps = config.train.total_tokens // config.train.tokens_per_step` — uses fixed `tokens_per_step` (16384) to compute steps, not `batch_size × seq_len`.
2. `train/loop.py` line 330: `tokens_seen += config.train.tokens_per_step` — increments by 16384 per step regardless of actual batch size.
3. `train/loop.py` line 332: `if tokens_seen >= config.train.total_tokens: break` — compares drifted counter against target.
4. `train/loop.py` has no throughput check in the training loop.
5. `scripts/train_all.py` builds slugs inline, `train/main.py` builds slugs inline, `launch.py` has `build_run_slug()` — all three different.

## Phase 1: Fix total_tokens counting

### 1.1 Compute actual tokens_per_step from batch_size × seq_len
**File**: `train/main.py`

After the dataloader is created (after line 130, before line 138), compute the actual tokens per step:

```python
actual_tokens_per_step = config.train.batch_size * config.train.seq_len
```

If the experiment definition provides `tokens_per_step` explicitly, use it. Otherwise, compute it from `batch_size × seq_len`.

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
tokens_seen += actual_tokens_per_step
```

Pass `actual_tokens_per_step` from `train/main.py` into the training loop via the config or a parameter.

### 1.4 Verify token accounting
After the fix, verify:
- If `total_tokens=100M` and `batch_size=8, seq_len=2048`, then `tokens_per_step=16384`, `total_steps=6103`, and `tokens_seen` should reach exactly ~100M.
- If `total_tokens=50M` and `batch_size=4, seq_len=2048`, then `tokens_per_step=8192`, `total_steps=6103`, and `tokens_seen` should reach exactly ~50M.

## Phase 2: Implement throughput-based early stopping

### 2.1 Add throughput check to training loop
**File**: `train/loop.py`

In the training loop (around line 330, after each forward+backward pass), add a throughput check:

```python
# Throughput-based early stopping
elapsed = time.time() - loop_start_time
current_tok_s = step * actual_tokens_per_step / elapsed if elapsed > 0 else 0.0
if current_tok_s < config.train.min_tok_s:
    print(f"Early stop: throughput {current_tok_s:.1f} tok/s < min {config.train.min_tok_s:.1f} tok/s")
    break
```

### 2.2 Add min_tok_s config option
**File**: `train/config.py`

Add a new field to the training config:
```python
min_tok_s: float = 1000.0  # default: stop if below 1k tok/s
```

This allows experiments to override per-model. Reasonable defaults:
- SWA models: 5000 tok/s (they should be fast)
- Linear attention: 2000 tok/s (inherently slower)
- MoE models: 1000 tok/s (expert routing overhead)

### 2.3 Add early stopping to train_top and train_all
**File**: `scripts/train_all.py`

Pass `min_tok_s` from experiment definitions to the training config. Allow experiments to set it:
```yaml
model: codi
d_model: 512
n_layers: 6
total_tokens: 50000000
min_tok_s: 5000
```

### 2.4 Verify early stopping works
Test with a known-slow model (e.g., v2 with 12 layers). It should stop early when throughput drops below the threshold.

## Phase 3: Unify naming slug algorithm

### 3.1 Create slug builder module
**File**: `m2r/bench/runners/slug_builder.py` (new)

Create a single slug builder used by all launch paths:

```python
def build_run_slug(model, d_model, n_layers, lr, total_tokens, seq_len,
                   window=None, exp_idx=None, model_type=None) -> str:
    """Build a consistent wandb run slug.
    
    Format: {model}__d{d}l{n}__s{seq}__w{window}__{tok}M__lr{lr}
    Example: codi__d512l6__s2048__w64__50M__lr3e-4
    """
    parts = [
        f"{model}__d{d_model}l{n_layers}",
        f"s{seq_len}",
    ]
    if window:
        parts.append(f"w{window}")
    parts.append(f"{total_tokens // 1_000_000}M")
    parts.append(f"lr{lr:.0e}".replace("e+", "e").replace("e-", "em"))
    slug = "__".join(parts)
    if exp_idx is not None:
        slug += f"-{exp_idx:04d}"
    return slug
```

### 3.2 Update train/main.py
**File**: `train/main.py`

Replace the inline slug building (lines 187-195) with a call to `build_run_slug`.

### 3.3 Update scripts/train_all.py
**File**: `scripts/train_all.py`

Replace the inline slug building with a call to `build_run_slug`.

### 3.4 Update bench/runners/launch.py
**File**: `bench/runners/launch.py`

Replace `build_run_slug()` with the unified version from `slug_builder.py`.

### 3.5 Slug format specification
All slugs follow this consistent format:
```
{model}__d{d_model}l{n_layers}__s{seq_len}__w{window}__{total_tokens}M__lr{lr}
```

Examples:
- `v0__d256l4__s1024__w64__50M__lr3e-4`
- `codi__d512l6__s2048__w128__20M__lr1e-3`
- `v2__d512l12__s512__w-__50M__lr3e-4` (no window for linear attention)

## Phase 4: Raise default total_tokens to 50M

### 4.1 Update config defaults
**File**: `train/config.py`

After Phase 1 and Phase 2 fixes are verified, update the default `total_tokens`:
```python
total_tokens: int = 50_000_000  # was 5_000_000 or lower
```

### 4.2 Update train_all.py defaults
**File**: `scripts/train_all.py`

Update any hardcoded token budgets in experiment definitions.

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
