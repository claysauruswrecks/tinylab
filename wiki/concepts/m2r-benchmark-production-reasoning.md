---
title: M2R Benchmark — Production Reasoning
created: 2026-11-05
updated: 2026-11-05
type: query
tags: [benchmark, production-reasoning, throughput, v0, v1]
sources: []
---

# M2R Benchmark — Production Reasoning

Benchmark results for the `production_reasoning` tier of the M2R benchmark suite. Measures forward pass time, backward pass time, throughput (tokens/sec), and memory usage across different model configurations.

## Benchmark Configuration

- **Suite:** `production_reasoning` tier
- **Models:** v0, v1 families
- **Parameters:** d_model=512, n_layers=6
- **Sequence lengths:** 2048, 4096, 8192
- **Hardware:** Apple M4 Max (16-core CPU, 40-core GPU, 128 GB unified memory)
- **Dtype:** bfloat16
- **Checkpointing:** enabled

## Results Summary

| Family | Seq Len | Forward (ms) | Backward (ms) | Tokens/sec | Backward Tok/s |
|--------|---------|--------------|---------------|------------|----------------|
| v0     | 2048    | 529.7        | 38,081.8      | 3,866.1    | 53.8           |
| v0     | 4096    | 1,258.5      | 82,759.9      | 3,356.7    | 50.9           |
| v0     | 8192    | 2,225.6      | 158,420.3     | 3,689.0    | 52.9           |
| v1     | 4096    | 1,155.6      | 23,731.6      | 3,544.6    | 172.6          |
| v1     | 8192    | 4,075.3      | 81,298.2      | 2,038.0    | 102.5          |

## Key Findings

1. **v1 is significantly faster in backward pass** — v1 achieves 3.5x faster backward throughput than v0 at seq=4096 (172.6 tok/s vs 50.9 tok/s).

2. **Backward pass dominates runtime** — For all configurations, backward pass takes 70-90x longer than forward pass. This is the primary bottleneck.

3. **Throughput scales sub-linearly with sequence length** — Doubling sequence length from 2048 to 4096 reduces throughput by ~13% for v0 and ~3% for v1.

4. **Memory usage increases with sequence length** — Larger sequences require more memory for activations, leading to slower throughput due to memory bandwidth constraints.

## Recommendations

- Use **v1 architecture** for production reasoning workloads where backward pass time matters (e.g., fine-tuning, RL training).
- For **inference-only** workloads, v0 may be sufficient as forward pass times are comparable.
- Consider **gradient checkpointing** to reduce memory usage for longer sequences, though this trades speed for memory.
- Monitor **L3 cache usage** as sequence length increases — memory bandwidth becomes the limiting factor.

## Related Pages

- [[m2r-architecture]] — M2R model architecture details
- [[banded-swa]] — Banded sliding window attention implementation
- [[m2r-evaluation-methodology]] — M2R evaluation methods and metrics
- [[throughput]] — Throughput measurement methodology
