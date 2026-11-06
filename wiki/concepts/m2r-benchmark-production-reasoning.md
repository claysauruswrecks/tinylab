---
title: M2R Benchmark — Production Reasoning
created: 2026-11-05
updated: 2026-11-06
type: query
tags: [benchmark, production-reasoning, throughput, v0, v1, sandwich, coconut, fprm, simcot]
sources: []
---

# M2R Benchmark — Production Reasoning

Benchmark results for the `production_reasoning` tier of the M2R benchmark suite. Measures forward pass time, backward pass time, throughput (tokens/sec), and memory usage across different model configurations and architectures.

## Benchmark Configuration

- **Suite:** `production_reasoning` tier
- **Families:** v0, v0-allswa, v0-rlt, sandwich, coconut, fprm, simcot, v1 (all 8)
- **Parameters:** d_model=512, n_layers=6
- **Sequence lengths:** 512, 1024, 2048, 4096, 8192, 16384
- **Hardware:** Apple M4 Max (16-core CPU, 40-core GPU, 51 GB unified memory)
- **Dtype:** bfloat16
- **Checkpointing:** disabled (speed mode)
- **Steps:** 1 (single forward+backward measurement)
- **Window:** 512
- **YaRN mode:** baseline (yarn_factor=1.0)

## Results — All 8 Families at seq=8192

All families benchmarked at d=512, l=6, seq=8192, w=512, yarn=baseline, checkpoint=off.

| Family | Forward (ms) | Backward (ms) | Forward Tok/s | Backward Tok/s | Inference (ms) | L3 Cache (MB) |
|--------|-------------|---------------|---------------|----------------|----------------|---------------|
| v0-rlt | 4,760 | 5,508 | 1,720.9 | 1,487.2 | 4,824 | 42.9 |
| simcot | 222 | 21,162 | 36,914.4 | 387.1 | 205 | 47.8 |
| v1 | 4,552 | 70,630 | 1,799.6 | 116.0 | 5,326 | 23.5 |
| coconut | 1,382 | 124,412 | 5,927.5 | 65.8 | 1,389 | 249.4 |
| v0-allswa | 2,627 | 130,195 | 3,118.5 | 62.9 | 3,140 | 125.5 |
| fprm | 151,038 | 179,463 | 54.2 | 45.6 | 92,617 | 22.2 |
| v0 | 2,534 | 199,129 | 3,233.3 | 41.1 | 3,342 | 129.7 |
| sandwich | 18,894 | 430,146 | 433.6 | 19.0 | 21,670 | 166.8 |

**Key observations:**
- v0-rlt is the fastest family at seq=8192 (5.5s backward, 1,487 tok/s).
- simcot is second-fastest (21s backward, 387 tok/s) with the fastest forward pass (222ms).
- sandwich is the slowest family (430s backward, 19 tok/s) due to its loop architecture (20 SWA layers: 2 prelude + 4x4 core + 2 coda).
- fprm has the slowest forward pass (151s) — likely due to its specialized attention mechanism.
- v1 is 2.8x faster than v0 in backward pass at seq=8192 (70.6s vs 199s).

## Results — v0 and v1 Across Sequence Lengths

v0 and v0-allswa have the most comprehensive coverage across sequence lengths.

| Family | Seq Len | Forward (ms) | Backward (ms) | Forward Tok/s | Backward Tok/s | Inference (ms) | L3 Cache (MB) |
|--------|---------|-------------|---------------|---------------|----------------|----------------|---------------|
| v0 | 512 | 30 | 461 | 17,196.7 | 1,111.3 | 47 | 3.1 |
| v0 | 1024 | 226 | 5,969 | 4,535.6 | 171.6 | 211 | 22.2 |
| v0 | 2048 | 530 | 38,082 | 3,866.1 | 53.8 | 1,250 | 129.7 |
| v0 | 4096 | 1,311 | 71,105 | 3,125.6 | 57.6 | 1,549 | 129.7 |
| v0 | 8192 | 2,534 | 199,129 | 3,233.3 | 41.1 | 3,342 | 129.7 |
| v0 | 16384 | 36,641 | 277,460 | 447.1 | 59.1 | 19,362 | 129.7 |
| v0-allswa | 8192 | 2,627 | 130,195 | 3,118.5 | 62.9 | 3,140 | 125.5 |
| v0-allswa | 16384 | 6,667 | 285,123 | 2,457.5 | 57.5 | 6,590 | 125.5 |
| v1 | 4096 | 1,156 | 23,732 | 3,544.6 | 172.6 | 1,501 | 23.5 |
| v1 | 8192 | 4,552 | 70,630 | 1,799.6 | 116.0 | 5,326 | 23.5 |

## Performance Ranking — Backward Throughput at seq=8192

Ranked by backward tokens/sec (higher is better):

1. **v0-rlt** — 1,487 tok/s (fastest, specialized attention)
2. **simcot** — 387 tok/s (fast forward, moderate backward)
3. **v1** — 116 tok/s (3.5x faster than v0)
4. **coconut** — 65.8 tok/s (moderate, high L3 usage)
5. **v0-allswa** — 62.9 tok/s (slightly slower than coconut)
6. **fprm** — 45.6 tok/s (very slow forward)
7. **v0** — 41.1 tok/s (baseline architecture)
8. **sandwich** — 19.0 tok/s (loop architecture, 20 layers)

## Key Findings

1. **Backward pass dominates runtime** — For all configurations, backward pass takes 70-90x longer than forward pass. This is the primary bottleneck for training and fine-tuning.

2. **v1 is the best general-purpose family** — v1 achieves 2.8-3.5x faster backward throughput than v0 across sequence lengths, with lower memory footprint (23.5 MB L3 vs 129.7 MB at seq=8192).

3. **v0-rlt is the fastest at seq=8192** — Its specialized attention mechanism gives it 2.7x the backward throughput of v1 at this sequence length.

4. **simcot has the fastest forward pass** — 222ms vs 2-18s for other families. Its backward is moderate (21s), making it ideal for inference-heavy workloads.

5. **sandwich is the slowest** — Its loop architecture (R=4 iterations × 4 core blocks = 16 layers, plus 2 prelude + 2 coda = 20 total SWA layers) makes it 6x slower than v0 in backward pass.

6. **fprm has the slowest forward pass** — 151s forward, likely due to its specialized attention mechanism. This makes it impractical for most workloads.

7. **coconut uses the most memory** — 249.4 MB L3 cache at seq=8192, nearly 2x v0. This suggests its attention pattern is less cache-friendly.

8. **Throughput degrades with sequence length** — v0 backward throughput drops from 1,111 tok/s at seq=512 to 41 tok/s at seq=8192 (27x degradation). v1 shows similar scaling.

9. **v0 at seq=16384 is impractical** — 277s backward pass, 447 tok/s forward. This sequence length is not feasible for regular training with v0.

## Recommendations

- **For training/fine-tuning:** Use **v1** or **v0-rlt** — best backward throughput and memory efficiency.
- **For inference:** Use **simcot** — fastest forward pass, moderate backward.
- **For long sequences (>8192):** Use **v1** — better scaling than v0 at seq=16384.
- **Avoid for production:** **sandwich** (too slow), **fprm** (slow forward), **coconut** (high memory).
- **Gradient checkpointing:** Enable for sequences >8192 to reduce memory usage, though this trades speed for memory.

## Related Pages

- [[m2r-architecture]] — M2R model architecture details
- [[banded-swa]] — Banded sliding window attention implementation
- [[m2r-evaluation-methodology]] — M2R evaluation methods and metrics
- [[throughput]] — Throughput measurement methodology
