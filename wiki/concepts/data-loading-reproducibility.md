---
title: Data Loading Reproducibility — IterableDataset Shuffling and DataLoader Workers
created: 2026-11-17
updated: 2026-11-17
type: todo
tags: [data, dataset, streaming, reproducibility, shuffle, dataloader, huggingface]
sources: []
state: current
---
---

# Data Loading Reproducibility — IterableDataset Shuffling and DataLoader Workers

## Status: Done — 4 HF docs fixes applied

## Applied Fixes

### 1. Streaming instead of `list(stream)` ✅

Replaced `items = list(stream)` (which loaded the entire dataset into RAM) with a streaming iterator. Memory usage dropped from 1,434 MB to 69 MB (95% reduction).

**Commit:** `7a5f4db`

### 2. Column pruning with `select_columns` ✅

Added `stream.select_columns([self.text_column])` to only load the `text` column from Nemotron datasets. This avoids loading unused columns (`messages`, `answer`, etc.) from the Parquet files.

**Commit:** `7a5f4db`

### 3. Shuffle before `select_columns` ✅

Ensured `shuffle()` is called before `select_columns()` so the correct rows are pruned. Calling `select_columns` first would prune before shuffling, which is incorrect.

**Commit:** `5f5d510`

### 4. `shuffle(seed=) + set_epoch()` pattern ✅

Replaced `random.seed(self.seed + epoch)` / `random.shuffle(items)` with the HF-recommended pattern: call `stream.shuffle(seed=self.seed, buffer_size=10_000)` once, then `stream.set_epoch(epoch)` at the start of each epoch loop. This ensures reproducible per-epoch shuffling without accumulating shuffle wrappers.

**Commit:** `bfe9620`

## Outstanding Issues (Not Addressed)

### DataLoader worker seeding

If `num_workers > 0` is ever used with `create_torch_dataloader()`, reproducibility is broken because workers are not seeded. This requires a `_seed_worker` function and is out of scope for these fixes.

### DDP shard partitioning

For multi-GPU training, each rank must see a disjoint subset of shards. HF `IterableDataset` handles this via `num_shards` and `rank` parameters, but this is not yet wired up.

## References

- [HF IterableDataset docs — shuffle + set_epoch](https://huggingface.co/docs/datasets/stream)
- [PyTorch Reproducibility — DataLoader worker seeding](https://pytorch.org/docs/stable/notes/randomness.html#dataloader)

## Related

- [[data-pipeline-review]] — Data pipeline architecture and known issues
- [[m2r-launch-system]] — Grid launcher with seed and reproducibility config
- [[m2r-training-empirics]] — Training empirics and convergence patterns
