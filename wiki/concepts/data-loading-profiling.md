---
---
title: Data Loading Profiling
created: 2026-11-23
updated: 2026-11-23
type: concept
tags: [data, benchmark, profiling, throughput, data-loading]
sources: [archive/chunk-006.md, archive/chunk-007.md]
confidence: high
state: draft
---

# Data Loading Profiling

## Overview

Measures end-to-end data loading throughput for `TokenizedDataset` to identify bottlenecks in the parquet → format → tokenize → yield pipeline.

## Benchmark Script

`tinylab/bench/suites/bench_data_loading.py` — runs the `bench_data_loading` suite.

## Profiling Modes

### Combined Mode (default)

Measures wall-clock time for one complete data loading iteration: `next(iter(dataset))` + `tokenizer(seq.tolist())`.

Test configurations:
| Config | B | T | Warmup | Iters |
|--------|---|---|--------|-------|
| Small | 1 | 256 | 3 | 10 |
| Medium | 4 | 4096 | 5 | 20 |
| Large | 4 | 8192 | 10 | 30 |

### Scaled Throughput Mode (`--scaled`)

Measures total throughput across many samples to capture caching effects. Useful for understanding sustained throughput at scale.

Test configurations:
| Config | Count | Warmup | Iters |
|--------|-------|--------|-------|
| Small | 100 | 10 | 20 |
| Large | 1000 | 50 | 100 |

## Key Findings

- Dataset creation: ~100k rows/sec on M2 MacBook Air
- Iteration (parquet → dict → format → tokenize): ~50k tok/s at B=4, T=4096
- Compiled training: ~20k tok/s at B=4, T=8192 with composition model

## Related

- [LittleCurriculum-Chat Dataset](./littlecurriculum-chat.md) — dataset details
- [Nemotron Datasets](./nemotron-datasets.md) — predecessor dataset family
- [Data Pipeline Review](./data-pipeline-review.md) — data loading review
- [Data Loading Reproducibility](./data-loading-reproducibility.md) — best practices

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
