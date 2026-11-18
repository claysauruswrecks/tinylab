# Snapshot Throughput Accounting Plan

## Current State

**3 throughput metrics tracked:**

1. **`throughput_tok_s`** — training throughput (tok/s for forward+backward). Computed in `_log_step()` and final metrics. Deducts snapshot time via `snapshot_elapsed_total`.
2. **`inference_tok_s`** (`snap_tok_s`) — autoregressive generation speed from snapshot.
3. **`inference_latency_s`** (`snap_latency`) — wall time of autoregressive generation.

**Snapshot call chain in `_log_step()` (line 1002):**
```
full_io_snapshot()
  → next_token_snapshot()    # forward pass + loss + top-k predictions  (~fast)
  → autoregressive_snapshot()  # generation loop                         (~slower)
```

**Return from `full_io_snapshot()` when `max_new_tokens` is set:**
- `(text, gen_elapsed, gen_tok_s, gen_count)` — only autoregressive timing

## Problems

1. **`snap_latency` only covers autoregressive generation.** The `next_token_snapshot` forward pass time is NOT deducted from training throughput.
2. **`snap_tok_s = gen_count / gen_elapsed`** — this is generation-only tok/s, not comparable to training tok/s.
3. **During validation**, `_run_validation()` reuses snap_latency from `_log_step` (no duplicate snapshot) — this is correct.
4. **`snapshot_elapsed_total`** is only updated from `_log_step`'s return value (line 301), so it only deducts autoregressive time.

## Fix

### 1. Update `full_io_snapshot` to return forward pass timing

Change return from `full_io_snapshot()` to include forward pass time:

```python
# Old: (text, gen_elapsed, gen_tok_s, gen_count)
# New: (text, fwd_elapsed, gen_elapsed, gen_tok_s, gen_count)
```

In `next_token_snapshot()`, wrap the forward pass in timing:
```python
fwd_start = time.time()
# ... forward pass, loss, logits ...
fwd_elapsed = time.time() - fwd_start
```

In `full_io_snapshot()`, when `max_new_tokens` is set:
```python
fwd_elapsed = ...  # measure in next_token_snapshot
gen_elapsed, gen_tok_s, gen_count = ...  # from autoregressive_snapshot
return result, fwd_elapsed, gen_elapsed, gen_tok_s, gen_count
```

### 2. Update `_log_step()` to return and propagate forward time

Change return from 7-tuple to 8-tuple:
```python
return (tok_per_sec, l3_mb, efficiency_ratio, alpha, 
        snap_fwd_latency, snap_latency, snap_tok_s, snap_actual_gen)
```

### 3. Update loop to deduct BOTH forward and generation times

In the loop (line 301):
```python
# Old: snapshot_elapsed_total += _snap_lat
# New: snapshot_elapsed_total += _snap_fwd_lat + _snap_lat
```

### 4. W&B logging — keep existing keys, add forward latency

Add `inference_forward_latency_s` to W&B and metrics. Keep existing `inference_latency_s` as generation-only.

### 5. Update `_run_validation()` to handle 8-tuple return

Pass through the new fields.

## Trade-offs

- **Simpler alternative:** Just measure total `full_io_snapshot()` wall time and deduct it all. But this loses the granularity of forward vs generation time.
- **Chosen approach:** Return both timings separately. Gives full visibility into where snapshot time is spent.

## Files to change

1. `tinylab/train/snapshot.py` — add timing to `next_token_snapshot`, update `full_io_snapshot` return
2. `tinylab/train/loop.py` — update `_log_step` return, propagate timing, deduct both
3. `tinylab/tests/` — update tests expecting 7-tuple return
