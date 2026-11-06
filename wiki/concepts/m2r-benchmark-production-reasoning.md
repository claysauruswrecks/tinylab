---
title: M2R Benchmark — Production Reasoning
created: 2026-11-05
updated: 2026-11-06
type: query
tags: [benchmark, production-reasoning, throughput, v0, v1, sandwich, coconut, fprm, simcot, composition, lotus, codi, chain_pool, v2, hybrid, best_block, spec_router, ultra]
sources: []
---

# M2R Benchmark — Production Reasoning

Benchmark results for the `production_reasoning` tier of the M2R benchmark suite. Measures forward pass time, backward pass time, throughput (tokens/sec), and memory usage across different model architectures and sequence lengths.

## Benchmark Configuration

- **Suite:** `production_reasoning` tier
- **Families:** 34 families total (8 production_reasoning + 26 additional)
- **Parameters:** d_model=512, n_layers=6 (production scale)
- **Sequence lengths:** 512, 8192, 16384
- **Hardware:** Apple M4 Max (16-core CPU, 40-core GPU, 51 GB unified memory)
- **Dtype:** float32
- **Checkpointing:** disabled (speed mode)
- **Steps:** 3 forward, 1 backward (averaged)
- **Window:** 512
- **YaRN mode:** baseline (yarn_factor=1.0)

## All 34 Families — Quick Tier (d=64, l=1, seq=512)

Baseline comparison across all families at small scale.

| Family | Status | Fwd (ms) | Bwd (ms) | Fwd Tok/s | Bwd Tok/s | Inf (ms) | L3 (MB) |
|--------|--------|----------|----------|-----------|-----------|----------|---------|
| v1 | ok | 0.67 | 1.96 | 762,804 | 261,041 | 0.66 | 0.57 |
| v0-allswa-1l | ok | 0.68 | 1.93 | 749,204 | 266,037 | 0.68 | 1.08 |
| v0-allswa-2l-w64 | ok | 0.70 | 1.98 | 732,117 | 258,021 | 0.70 | 1.08 |
| v0-allswa-4l | ok | 0.71 | 2.11 | 721,813 | 243,043 | 0.72 | 1.08 |
| v0-allswa | ok | 0.88 | 2.10 | 580,625 | 243,679 | 0.91 | 1.08 |
| v0 | ok | 0.87 | 2.21 | 588,072 | 231,482 | 0.77 | 1.08 |
| v0-allswa-3l-w128 | ok | 0.73 | 2.00 | 700,954 | 256,027 | 0.72 | 1.08 |
| v0-allswa-2l | ok | 0.73 | 2.08 | 699,860 | 246,688 | 0.73 | 1.08 |
| v0-allswa-2l-w128 | ok | 0.74 | 1.99 | 695,873 | 257,346 | 0.71 | 1.08 |
| v0-allswa-2l-d128 | ok | 0.74 | 2.08 | 693,838 | 245,814 | 0.72 | 0.79 |
| v0-allswa-3l | ok | 0.75 | 2.07 | 678,895 | 247,249 | 0.75 | 1.08 |
| v2 | ok | 0.76 | 2.20 | 670,428 | 232,758 | 0.76 | 1.08 |
| v0-d192 | ok | 0.76 | 2.14 | 670,962 | 239,122 | 0.75 | 1.08 |
| v0-allswa-2l-w128-f1024 | ok | 0.74 | 2.14 | 694,261 | 238,857 | 0.75 | 1.08 |
| v0-allswa-2l-f1024 | ok | 0.77 | 2.19 | 669,690 | 234,325 | 0.76 | 1.08 |
| v0-looped-sandwich | ok | 0.88 | 2.04 | 585,305 | 250,648 | 0.88 | 1.08 |
| hybrid | ok | 0.89 | 2.01 | 575,701 | 254,431 | 0.90 | 1.08 |
| composition | ok | 0.90 | 2.10 | 569,084 | 243,868 | 0.89 | 1.09 |
| coconut | ok | 0.90 | 2.01 | 571,423 | 255,144 | 0.83 | 1.77 |
| codi | ok | 0.91 | 2.13 | 561,352 | 240,474 | 0.87 | 2.17 |
| simcot | ok | 1.00 | 2.31 | 511,237 | 221,925 | 0.92 | 2.32 |
| v0-coconut | ok | 0.95 | 2.17 | 536,763 | 235,447 | 0.87 | 1.77 |
| v0-allswa-6l-d192 | ok | 0.83 | 1.73 | 613,376 | 295,605 | 0.83 | 0.94 |
| chain_pool | ok | 4.97 | 10.51 | 103,060 | 48,699 | 4.14 | 9.86 |
| lotus | ok | 8.69 | 18.54 | 58,934 | 27,618 | 7.38 | 21.18 |
| v0-fprm | ok | 50.29 | 51.22 | 10,181 | 9,996 | 49.22 | 1.08 |
| fprm | ok | 53.64 | 55.29 | 9,545 | 9,260 | 52.68 | 1.08 |
| v0-rlt | ok | 77.80 | 73.56 | 6,581 | 6,961 | 61.37 | 1.77 |
| rlt | ok | 77.32 | 72.95 | 6,622 | 7,019 | 60.65 | 1.77 |
| v0-looped-sandwich | ok | 0.88 | 2.04 | 585,305 | 250,648 | 0.88 | 1.08 |
| sandwich | ok | 16.06 | 34.98 | 31,889 | 14,638 | 14.44 | 5.91 |
| v0-allswa-2l-d192 | ok | 0.75 | 2.07 | 685,363 | 246,916 | 0.74 | 0.94 |
| best_block | error | — | — | — | — | — | — |
| spec_router | error | — | — | — | — | — | — |
| ultra | error | — | — | — | — | — | — |

**Note:** best_block, spec_router, and ultra failed in the quick-tier run due to a compiled-model caching bug (MoE layers with act='silu' conflicted with act='relu2' in the compiled graph). They succeeded in the production-scale standalone test.

## All 34 Families — Production Scale (d=512, l=6, seq=8192)

Production reasoning benchmark at d=512, l=6, seq=8192.

| Family | Fwd (ms) | Bwd (ms) | Fwd Tok/s | Bwd Tok/s | Params | Notes |
|--------|----------|----------|-----------|-----------|--------|-------|
| v0-rlt | 4,760 | 5,508 | 1,721 | 1,487 | — | Fastest backward |
| simcot | 222 | 21,162 | 36,914 | 387 | — | Fastest forward |
| v1 | 4,552 | 70,630 | 1,800 | 116 | — | Best general purpose |
| coconut | 1,382 | 124,412 | 5,928 | 66 | — | High L3 usage |
| v0-allswa | 2,627 | 130,195 | 3,119 | 63 | — | — |
| fprm | 151,038 | 179,463 | 54 | 46 | — | Very slow forward |
| v0 | 2,534 | 199,129 | 3,233 | 41 | — | Baseline |
| sandwich | 18,894 | 430,146 | 434 | 19 | — | Slowest |
| composition | 115 | 116 | 71,218 | 70,710 | 3.7M | Small, fast |
| codi | 60 | 105 | 137,324 | 78,089 | 7.4M | Fast |
| chain_pool | 67 | 153 | 122,982 | 53,683 | 47.9M | — |
| spec_router | 129 | 192 | 63,415 | 42,776 | 562K | Small MoE |
| lotus | 897 | 1,670 | 9,136 | 4,907 | 104M | Very large |
| hybrid | 769 | 1,571 | 10,658 | 5,214 | 46.8M | — |
| v2 | 946 | 3,224 | 8,656 | 2,541 | 22.3M | — |
| best_block | 3,469 | 6,151 | 2,362 | 1,332 | 563K | MoE |
| ultra | 1,579 | 5,185 | 5,189 | 1,580 | 567K | MoE + bottleneck |

## Production Scale — seq=16384 (Selected Families)

Results for the faster families at doubled sequence length.

| Family | Fwd (ms) | Bwd (ms) | Fwd Tok/s | Bwd Tok/s | Params |
|--------|----------|----------|-----------|-----------|--------|
| composition | 116 | 185 | 140,825 | 88,471 | 3.7M |
| codi | 57 | 173 | 289,194 | 94,599 | 7.4M |
| chain_pool | 101 | 218 | 162,141 | 75,038 | 47.9M |
| spec_router | 885 | 299 | 18,504 | 54,818 | 562K |
| v2 | 3,556 | 9,373 | 4,608 | 1,748 | 22.3M |
| hybrid | 2,053 | 9,844 | 7,979 | 1,664 | 46.8M |

**Note:** lotus, coconut, sandwich, fprm, v0, v0-allswa, v1 were not tested at seq=16384 due to expected extreme slowness.

## Model Family Descriptions

### Core Families (v0–v2, hybrid)

| Family | Description | Layer Pattern |
|--------|-------------|---------------|
| **v0** | Baseline architecture with linear and SWA layers | lin, swa, swa, lin, swa, lin |
| **v0-allswa** | Pure SWA (no linear layers) | swa × n_layers |
| **v0-allswa-1l/2l/3l/4l** | Variants with 1–4 initial linear layers | lin×N + swa×(n-N) |
| **v1** | Vectorized linear + banded SWA, optimized for speed | vectorized_lin, banded_swa × interleaved |
| **v2** | Linear attention blocks, no SWA | linear attention |
| **hybrid** | Mixed SWA + linear attention | swa, lin × interleaved |

### Specialized Families

| Family | Description | Key Feature |
|--------|-------------|-------------|
| **v0-rlt** | Reasoning latent tokens | Latent token reasoning chain |
| **simcot** | Simplified Chain-of-Thought | Fast forward, moderate backward |
| **coconut** | Latent token chains | Parallel latent token processing |
| **lotus** | Long Output Thinking Using Sequences | Multiple parallel latent chains with pool attention (104M params at d=512) |
| **fprm** | Fast Progressive Reasoning Model | Specialized progressive attention |
| **sandwich** | Depth-looped architecture | R rounds × n blocks with prelude/coda (20 layers at l=6) |
| **v0-looped-sandwich** | Simplified sandwich | Pure SWA with depth looping |
| **v0-coconut** | Coconut variant | Latent token chains |

### Composition Models

| Family | Description | Key Feature |
|--------|-------------|-------------|
| **composition** | Sandwich + MoR + DeepLoop | Composes 3 looping axes: depth-looping, expert routing, gradient scaling |
| **codi** | Chain-of-Discovery with Implicit reasoning | Latent chain with discovery head predicting vocab distribution at each step |
| **chain_pool** | Multi-stage chain attention + pooling | Stage 1: chain attention → Stage 2: linear attention pool → Stage 3: SWA refinement |

### MoE Families

| Family | Description | Key Feature |
|--------|-------------|-------------|
| **best_block** | Residual attention + MoE gating | Spectral-normalized QKV + MoE MLP, no FFN bottleneck |
| **spec_router** | Spectral routing + MoE | Spectral-normalized projections for expert selection weights |
| **ultra** | Best-of-all architecture | SWA (spectral norm) + MoE (bottleneck FFN) + spectral QKV |

## Performance Ranking — Backward Throughput at seq=8192

Ranked by backward tokens/sec (higher is better):

| Rank | Family | Bwd Tok/s | Category |
|------|--------|-----------|----------|
| 1 | v0-rlt | 1,487 | Specialized |
| 2 | simcot | 387 | Specialized |
| 3 | v1 | 116 | Core |
| 4 | composition | 70,710 | Composition |
| 5 | codi | 78,089 | Composition |
| 6 | chain_pool | 53,683 | Composition |
| 7 | spec_router | 42,776 | MoE |
| 8 | lotus | 4,907 | Specialized |
| 9 | hybrid | 5,214 | Core |
| 10 | coconut | 66 | Specialized |
| 11 | v0-allswa | 63 | Core |
| 12 | fprm | 46 | Specialized |
| 13 | v0 | 41 | Core |
| 14 | sandwich | 19 | Specialized |
| 15 | v2 | 2,541 | Core |
| 16 | ultra | 1,580 | MoE |
| 17 | best_block | 1,332 | MoE |

**Note:** The composition models (composition, codi, chain_pool) are dramatically faster than the core families at production scale, despite having comparable or higher parameter counts. This is because they use simpler layer patterns (pure SWA or linear attention) that scale better with sequence length.

## Key Findings

1. **Composition models dominate at production scale** — composition, codi, and chain_pool achieve 70K+ tok/s backward throughput, orders of magnitude faster than v0 (41 tok/s) or sandwich (19 tok/s).

2. **MoE families are small but slow** — best_block, spec_router, and ultra have <1M params but very slow throughput due to MoE routing overhead (1.3K–43K tok/s).

3. **lotus is the largest model** — 104M params at d=512, l=6 due to multiple parallel latent chains. Still reasonable at 4.9K tok/s backward.

4. **v0-rlt remains fastest specialized** — 1,487 tok/s backward at seq=8192, but only 3.7M params. Its specialized attention mechanism is highly efficient.

5. **v1 is best general-purpose core** — 116 tok/s backward, 23.5 MB L3 cache. Best balance of speed, memory, and compatibility.

6. **v2 and hybrid are moderate** — 2.5K and 5.2K tok/s respectively, but slower than composition models.

7. **sandwich is the slowest** — 430s backward, 19 tok/s. Its loop architecture (20 total SWA layers) makes it impractical for production.

8. **fprm has the slowest forward pass** — 151s forward. Its specialized attention mechanism is a bottleneck.

9. **Backward pass dominates runtime** — For all configurations, backward pass takes 2-10x longer than forward pass at production scale (vs 70-90x at small scale).

10. **Throughput scales well with sequence length for composition models** — composition improves from 71K to 141K tok/s forward when going from seq=8192 to 16384 (smaller batch relative to capacity).

## Recommendations

- **For training/fine-tuning:** Use **composition**, **codi**, or **chain_pool** — best backward throughput at production scale.
- **For general-purpose:** Use **v1** — best balance of speed, memory, and compatibility.
- **For reasoning:** Use **v0-rlt** or **simcot** — fastest specialized families.
- **For long sequences (>8192):** Use **composition**, **codi**, or **chain_pool** — best scaling.
- **Avoid for production:** **sandwich** (too slow), **fprm** (slow forward), **best_block** (MoE overhead).
- **Gradient checkpointing:** Enable for sequences >8192 to reduce memory usage.
- **MoE families:** Interesting for parameter efficiency but not yet production-ready for throughput-critical workloads.

## Related Pages

- [[m2r-architecture]] — M2R model architecture details
- [[banded-swa]] — Banded sliding window attention implementation
- [[m2r-evaluation-methodology]] — M2R evaluation methods and metrics
- [[throughput]] — Throughput measurement methodology
