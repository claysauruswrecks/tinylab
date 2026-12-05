---
---
title: Training Grid Sweep
created: 2026-09-29
updated: 2026-09-30
type: concept
tags: [bench, training, grid]
sources: [raw/articles/grid.py]
state: draft
---

# Training Grid Sweep

## Summary

Suite 18 runs a 20m-token training sweep across 6 model×size configurations. Each config trains for exactly 20 million tokens, then reports final loss, params, and L3 MB.

## Configurations

| Config | Model | d_model | n_layers | seq_len | batch_size |
|--------|-------|---------|----------|---------|------------|
| v1-small | v1 | 32 | 2 | 128 | 32 |
| v1-medium | v1 | 64 | 4 | 128 | 16 |
| ultra-small | ultra | 32 | 2 | 128 | 32 |
| best_block-small | best_block | 32 | 2 | 128 | 32 |
| v0-small | v0 | 32 | 2 | 128 | 32 |
| composition-small | composition | 32 | 2 | 128 | 32 |

## How It Works

Each config trains for `total_tokens` tokens using the model's `full_loss()` method. After training, the final loss is recorded. The sweep identifies which model family (v1, ultra, best_block, v0, composition) converges best at each size tier.

## Dry Run

Use `--dry-run` to reduce `total_tokens` to 1024 per config. This verifies the sweep completes in seconds instead of hours.

```bash
cd tinylab && TORCH_COMPILE_DISABLE=1 python3 -m tinylab.bench.grid --dry-run
```

## Output

The CSV output adds a `train_loss` column per config. Compare final losses across model families to select the best candidate for full-size training.

## See Also

- [[grid-bench-overview]] — full suite list
- [[four-axis-benchmarking]] — how to interpret the results
- [[model-composition-hierarchy]] — which models are tested
