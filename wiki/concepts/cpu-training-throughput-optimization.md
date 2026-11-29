# CPU Training Throughput Optimization

## Baseline Results (Composition Model, d256 l3 r3 w128)

### torch.compile Impact

| Config | Throughput | Time/Step |
|--------|-----------|-----------|
| No compile | 13,918 tok/s | 4,709 ms |
| compile reduce-overhead | **36,168 tok/s** | 1,812 ms |
| Speedup | **+160%** | -62% |

**Key finding:** `torch.compile(mode='reduce-overhead')` on CPU gives ~2.6x speedup. `max-autotune` crashes on macOS (C++ precompiled header mismatch). `default` mode also crashes.

### Batch/Sequence Shape (same total tokens per step)

| Config | Throughput |
|--------|-----------|
| batch=4, seq=16384 | 36,168 tok/s |
| batch=8, seq=8192 | 32,098 tok/s |
| batch=2, seq=32768 | 28,112 tok/s |

**Finding:** batch=4, seq=16384 is the sweet spot. Larger batch sizes don't help (memory bandwidth bound), and larger sequences hurt (less efficient compilation).

### OMP Thread Count (batch=4, seq=16384, compile reduce-overhead)

**System:** 16-core macOS aarch64 CPU

| Threads | Throughput | ms/step | Notes |
|---------|-----------|---------|-------|
| 1 | 11,546 tok/s | 5,676 | Single-threaded baseline |
| 4 | 15,306 tok/s | 4,282 | Sub-optimal — below 8-thread mark |
| 8 | 16,034 tok/s | 4,087 | Still in memory-bound regime |
| 10 | 33,445 tok/s | 1,960 | **Jump** — parallel kernels activate |
| 11 | 38,403 tok/s | 1,707 | Near peak |
| **12** | **39,508 tok/s** | **1,659** | **Optimal** |
| 14 | 37,709 tok/s | 1,738 | Slight drop from contention |
| 16 | 36,621 tok/s | 1,790 | Full core count — minor contention |

**Finding:** OMP=12 is optimal on this 16-core CPU. There is a sharp transition at OMP=10 from memory-bound (~16k tok/s) to compute-bound (~39k tok/s). The compiled kernels launch parallel work across threads, and 12 threads gives the best balance of parallelism vs contention. Set `OMP_NUM_THREADS=12` and `MKL_NUM_THREADS=12`.

### Data Pipeline

| Path | Time |
|------|------|
| Raw text tokenize | 10 ms/sample |
| SFT format + tokenize | 44 ms/sample |

**Finding:** SFT message formatting is ~4x slower than raw text. The `_format_messages` path does PUA marker injection, reasoning_content handling, and tool call wrapping.

## Recommendations

1. **Keep `--compile --compile-mode reduce-overhead`** — gives 2.6x speedup over no-compile.
2. **Set `OMP_NUM_THREADS=12`** in Makefile — optimal thread count for this 16-core CPU. Clear inductor cache between runs.
3. **Keep batch=4, seq=16384** for pretrain — best throughput shape.
4. **For SFT stages**, expect ~4x more data pipeline overhead per sample. Consider larger batch sizes for SFT to amortize formatting cost.
5. **Set `TORCHINDUCTOR_CPP_CACHE_PRECOMPILE_HEADERS=0`** — prevents C++ precompiled header errors across staged training runs. Already in Makefile (`INDUCTOR_FLAGS`).
6. **Avoid `max-autotune`** on macOS — triggers C++ compilation errors with precompiled headers.

## Real-World Smoketest Results (2026-11-29)

Full pipeline run with `reduce-overhead` + `OMP_NUM_THREADS=4` + `batch=4, seq=16384`:

### Stage 1: Pretrain (seq_len=16384, 1M tokens, 16 steps)

| Step | Throughput | Elapsed |
|------|-----------|---------|
| 0    | 0 tok/s   | 26s     |
| 4    | 2,740 tok/s | 96s   |
| 8    | 3,084 tok/s | 174s  |
| 12   | 3,127 tok/s | 260s  |
| **Overall** | **3,921 tok/s** | ~260s |

- Loss: 5.5645, Val loss: 6.8065
- Compile warmup: ~6s
- Model: 1,706,132 params (stored + trainable)

### Model-Only Benchmark (no data pipeline)

| Config | Throughput | Time/Step |
|--------|-----------|-----------|
| No compile | 13,918 tok/s | 4,709 ms |
| compile reduce-overhead | **36,168 tok/s** | 1,812 ms |

The model-only throughput (36k tok/s) is ~9x higher than the full pipeline (3,921 tok/s), confirming the data pipeline (formatting, tokenization, batch streaming) is the dominant bottleneck for this model size.

## Actual Training Step Profiling (2026-11-29)

### Per-Phase Breakdown (5-step average, steps 1-4 excluding compile warmup)

#### Pretrain Shape: batch=4, seq_len=16,384 (65,536 tokens/step)

| Phase | Avg Time | % of Step |
|-------|---------|----------|
| backward | 15,736 ms | 74.3% |
| forward | 4,754 ms | 22.4% |
| optimizer_step | 691 ms | 3.3% |
| grad_clip | 2.0 ms | 0.0% |
| batch_create | 0.2 ms | 0.0% |
| **Total** | **21,183 ms** | **100%** |
| **Throughput** | **3,094 tok/s** | |

#### SFT Shape: batch=1, seq_len=131,072 (131,072 tokens/step)

| Phase | Avg Time | % of Step |
|-------|---------|----------|
| backward | 16,873 ms | 77.9% |
| forward | 3,890 ms | 18.0% |
| optimizer_step | 903 ms | 4.2% |
| grad_clip | 3.7 ms | 0.0% |
| batch_create | 0.5 ms | 0.0% |
| **Total** | **21,669 ms** | **100%** |
| **Throughput** | **6,049 tok/s** | |

### Key Findings

1. **Backward pass dominates** at 74-78% of step time. Forward is 18-22%. The backward pass is the primary optimization target.
2. **Optimizer step is small** at 3-4% — Muon NS iteration cost is negligible (53 ms per largest 2D param, processed across all params in one step).
3. **SFT throughput is HIGHER than pretrain** (6,049 vs 3,094 tok/s) despite 8x longer sequences. This is because tok/s = batch_size × seq_len / step_time, and the step time barely increases (21.2s → 21.7s) because the backward pass scales sub-linearly with sequence length on CPU for this architecture (SSD + LoGo attention).
4. **Compile warmup is severe for 131k**: Step 0 takes 86s vs 20s for subsequent steps. The first step at 131k is ~4x slower due to `torch.compile` recompilation at the new sequence length.
5. **Data pipeline is truly negligible** at <0.1% of step time. The bottleneck is entirely in model compute.
6. **Muon NS cost analysis**: All 2D params are ≤514×256. Largest NS cost is ~53 ms (5 iterations of gram matrix + 2 addmm ops). Muon processes all 2D params together in one optimizer step, so the total NS overhead is bounded by the largest param per layer, not the sum of all params.

### Muon Newton-Schulz Cost by Parameter Shape

| Shape | Total NS (5 iters) |
|-------|-------------------|
| 256×256 | 56.5 ms |
| 514×256 | 52.8 ms |
| 256×128 | 7.9 ms |
| 128×256 | 9.0 ms |
| 64×256 | 2.0 ms |

### Optimization Implications

- **Backward pass optimization** is the highest-value target. This is where the gradient computation for attention + FFN + SSD happens.
- **Muon optimizer is not a bottleneck** — 3-4% of step time. No need to replace with AdamW.
- **SFT at 131k is feasible** — throughput is actually 6,049 tok/s (vs 3,094 for pretrain), so 1M tokens takes ~165s instead of ~210s.
- **Compile warmup is the real killer** — first step at a new sequence length takes 4x longer. Cache compiled graphs or use `reduce-overhead` (already done).
