---
title: Composition Model — Inference Throughput Benchmark (16k–128k)
created: 2026-12-01
updated: 2026-12-01
type: research-log
tags: [throughput, inference, cpu, benchmark, recurrent, torch-compile, ssd, composition, kv-cache]
sources: [bench_full.json, scripts/bench_inference.py]
state: current
---
---

# Composition Model — Inference Throughput Benchmark (16k–128k)

## Setup

- **Hardware:** Apple M4 Max, 16-core CPU, 128 GB unified memory
- **Model:** Composition d256, l5, n_rounds=2, logo=True (2.4M params)
- **Checkpoint:** `final_composition__d256__5l256__lr0p01__uni__131072__20261201_1329.pt` (131k seq trained)
- **torch:** 2.15.0, CPU only, no CUDA
- **OMP/MKL:** OMP_NUM_THREADS=12, MKL_NUM_THREADS=12, OPENBLAS_NUM_THREADS=12
- **TorchInductor:** FREEZING=1, VECTORIZE=1, CPP cache headers=0, GEMM_BACKENDS=CPP
- **Tokenizer:** Unicode (vocab_size=256)
- **Benchmark script:** `scripts/bench_inference.py`
- **Results:** `bench_full.json`

## Benchmark Configurations

Four inference modes tested:

1. **Eager** — standard `model.body()` in autoregressive loop, no compile, no cache
2. **Compiled** — `torch.compile(model.body, mode="reduce-overhead")` in autoregressive loop
3. **Recurrent** — `Block.step()` with cached SSM states (O(1) per token), no compile
4. **Compiled+Recurrent** — both `torch.compile` on body and recurrent `Block.step()`

Prompt processing also tested in eager vs compiled mode.

## Phase 1: Short Sequence (128 tokens) — Detailed Results

| Test | tok/s | avg ms | min ms | max ms |
|---|---|---|---|---|
| Prompt (eager) | 6,116 | 20.9 | 20.0 | 22.7 |
| Prompt (compiled) | 2,106 | 60.8 | 21.2 | 145.7 |
| Gen (eager, greedy) | 27.2 | 735.5 | 586.2 | 943.7 |
| Gen (eager, sampled) | 27.9 | 717.3 | 688.1 | 748.7 |
| Gen (compiled, greedy) | 28.4 | 704.7 | 593.1 | 875.8 |
| Gen (compiled, sampled) | 34.2 | 584.0 | 578.8 | 586.6 |
| Gen (recurrent, greedy) | 82.3 | 242.9 | 238.4 | 251.5 |
| Gen (recurrent, sampled) | 62.9 | 317.8 | 250.4 | 426.9 |
| Gen (compiled+rec, greedy) | 81.5 | 245.3 | 240.7 | 250.0 |
| Gen (compiled+rec, sampled) | 79.2 | 252.6 | 251.3 | 254.1 |

## Phase 2: Sequence Length Sweep — Generation

| SeqLen | Gen(Eager) | Gen(Recurrent) | Speedup |
|---|---|---|---|
| 16,384 | 1.5 tok/s | 17.0 tok/s | **11.3x** |
| 32,768 | 0.8 tok/s | 14.3 tok/s | **17.9x** |
| 65,536 | 0.4 tok/s | 6.5 tok/s | **16.3x** |
| 131,072 | 0.2 tok/s | 5.1 tok/s | **25.5x** |

## Prompt Processing (compiled vs eager)

| SeqLen | Prompt(Eager) | Prompt(Compiled) | Speedup |
|---|---|---|---|
| 16,384 | 34,665 tok/s | 48,745 tok/s | 1.41x |
| 32,768 | 25,516 tok/s | 28,420 tok/s | 1.11x |
| 65,536 | 26,408 tok/s | 27,577 tok/s | 1.04x |
| 131,072 | 24,892 tok/s | 27,798 tok/s | 1.12x |

## Key Findings

1. **Recurrent mode is essential for long sequences** — Without it, generation at 128k is 0.2 tok/s (one token every 5 seconds). Recurrent stays at 5.1 tok/s.

2. **Speedup grows with sequence length** — Eager degrades quadratically (re-processes full context each step). Recurrent stays O(1). Speedup ratio: 11.3x at 16k → 25.5x at 128k.

3. **torch.compile on generation adds negligible overhead** — Compiled+recurrent (81.5 tok/s) vs recurrent alone (82.3 tok/s) at 128 tokens. The bottleneck is the Python loop overhead (sampling, tensor ops per-token), not the forward pass compilation.

4. **Prompt compilation gives modest 1–1.4x speedup** — Both eager and compiled prompt processing are fast enough for practical use. Worth keeping for consistency with training config.

5. **Sampling overhead dominates decode** — Recurrent greedy (82.3 tok/s) vs recurrent sampled (62.9 tok/s) at short seq. The top_p sampling in Python is the decode bottleneck.

6. **Recurrent gen degrades with seq length** — 17 tok/s at 16k → 5 tok/s at 128k. Likely due to SSM state caching memory pressure or OMP contention at large sequence lengths.

7. **torch.compile prompt has high variance** — Min 21ms, max 146ms at 128 tokens. Template instantiation on first run causes long tail. Subsequent runs stable at ~21ms.

8. **Compiled prompt variance decreases at long seq** — At 128k, prompt compiled shows tight variance (4.18–4.95s vs eager 4.59–5.83s).

## Bottleneck Analysis

### Eager generation (why it degrades)
Each autoregressive step calls `model.body()` on the full accumulated sequence. For a 128k sequence, this means computing attention over 128k tokens for every single new token generated. This is O(T²) per token where T is the current sequence length.

### Recurrent generation (why it's better)
`Block.step()` processes only the current token with cached SSM states. The SSD state is O(heads × n_state × d_head) per layer — constant regardless of sequence length. This gives true O(1) per-token decoding.

### Remaining bottleneck (why recurrent still degrades)
Even at O(1) per token, the 128k case is 3.3x slower than 16k (5.1 vs 17 tok/s). Likely causes:
- SSM state tensor is large: 5 layers × 2 heads × 32 state × 64 d_head = 204,800 floats per layer, ~1 MB total. At 128k context, the input embedding lookup and RoPE computation still scale with context.
- OMP contention: 12 threads competing for memory bandwidth on large tensors.
- The `Block.step()` still computes RoPE on the single token but the embedding lookup for the new token is constant. The real cost is the SSD `_step` which processes a padded chunk (chunk_size=64) with intra-chunk attention.

## Recommended Configurations

| Use Case | Mode | Expected tok/s |
|---|---|---|
| Short generation (<1k context) | Recurrent greedy | 80+ tok/s |
| Short generation with sampling | Recurrent sampled | 63 tok/s |
| Long context (16k) | Recurrent greedy | 17 tok/s |
| Long context (65k) | Recurrent greedy | 6.5 tok/s |
| Max context (128k) | Recurrent greedy | 5 tok/s |
| Prompt processing | Compiled | 25–49k tok/s |

## Files

- `scripts/bench_inference.py` — Benchmark harness
- `bench_full.json` — Raw benchmark results (JSON)
- `tinylab/infer.py` — `generate()` with `use_recurrent` support
- `tinylab/model/core.py` — `Block.step()` method
- `tinylab/model/logo_attention.py` — `step()` with cached KV/SSM states
- `tinylab/model/ssd.py` — `_step()` for O(1) recurrent decoding

## See Also

- [[ssd-chunkwise-attention|SSD Chunkwise Attention]] — Mamba-2 structured state space model
- [[lo-go-token-level-local-global|LoGo — Token-Level Dynamic Local-Global Attention]] — Coupled local/global branches
- [[cpu-training-throughput-optimization|CPU Training Throughput Optimization]] — Training-side compile.env settings
- [[l2-resident|L2-Cache-Resident Inference]] — Model size and cache residency
- [[2026-11-11-composition-16k-sweep|Composition Model — 16k Context Sweep]] — Training sweep
- [[m2r-benchmark-speed-demon-131k|M2R Benchmark — Speed Demon Analysis]] — 131k context benchmark
- [[context-window-extension|Context Window Extension Methods]] — RoPE, YaRN, NTK-Aware
