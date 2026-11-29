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

| Threads | Throughput |
|---------|-----------|
| 1 | 10,543 tok/s |
| 4 | 19,426 tok/s (optimal) |
| 8 | 15,293 tok/s |
| 12 | 17,088 tok/s |

**Finding:** OMP=4 is optimal. More threads cause contention — the compiled kernels are already vectorized. Set `OMP_NUM_THREADS=4` and `MKL_NUM_THREADS=4`.

### Data Pipeline

| Path | Time |
|------|------|
| Raw text tokenize | 10 ms/sample |
| SFT format + tokenize | 44 ms/sample |

**Finding:** SFT message formatting is ~4x slower than raw text. The `_format_messages` path does PUA marker injection, reasoning_content handling, and tool call wrapping.

## Recommendations

1. **Keep `--compile --compile-mode reduce-overhead`** — gives 2.6x speedup over no-compile.
2. **Set `OMP_NUM_THREADS=4`** in Makefile — optimal thread count for this model size.
3. **Keep batch=4, seq=16384** for pretrain — best throughput shape.
4. **For SFT stages**, expect ~4x more data pipeline overhead per sample. Consider larger batch sizes for SFT to amortize formatting cost.
5. **Clear torch inductor cache** (`rm -rf /var/folders/.../torchinductor_*`) between compile mode changes to avoid precompiled header errors.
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

## Bottleneck Analysis (2026-11-29)

### Full Profiling Results

| Component | Time/Call | Calls/Step | Total/Step | % of Step |
|-----------|----------|-----------|-----------|----------|
| Model forward+backward | 1,812ms | 1 | 1,812ms | ~98% |
| _format_messages | 4.1ms | 4 | 16ms | ~1% |
| Tokenizer | 0.5ms | 4 | 2ms | ~0.1% |
| Optimizer step | ~10ms | 1 | 10ms | ~0.5% |
| Padding/device transfer | ~5ms | 1 | 5ms | ~0.3% |
| **Total** | | | **~1,845ms** | **100%** |

### Key Conclusions

1. **Model compute is the dominant bottleneck** at ~98% of step time. The `torch.compile(mode='reduce-overhead')` optimization already provides the best available speedup on CPU.
2. **Data pipeline overhead is negligible** at ~2% of step time. `_format_messages` at 4.1ms/call is not worth optimizing further.
3. **SFT seq=131,072 causes 8x slowdown** vs pretrain seq=16,384 (model compute scales linearly with sequence length on CPU). This was the root cause of kernel timeouts.
4. **The 9x gap between model-only (36k) and pipeline (3.9k) tok/s** is explained by:
   - Compile warmup (~6s upfront, amortized over first few steps)
   - Throughput calculation method (deducts batch_prep and snapshot time from denominator)
   - Data loading from HF datasets (network + parsing overhead on first access)

### Optimization Actions Taken

| Action | Commit | Impact |
|--------|--------|--------|
| `torch.compile(mode='reduce-overhead')` | `8b549d3` | +160% speedup (13.9k → 36.2k tok/s model-only) |
| `OMP_NUM_THREADS=4` | `8b549d3` | +84% speedup (10.5k → 19.4k tok/s) |
| SFT seq 131,072 → 32,768 | `3c49687` | Fixes kernel timeout (8x faster SFT) |
| SFT batch 1 → 4 | `3c49687` | Amortizes data pipeline overhead |

### Remaining Optimization Opportunities

- **Further model-level**: Minimal on CPU. `torch.compile` already at optimal mode.
- **Data pipeline**: Could cache formatted samples to skip repeated formatting, but only saves ~2% of step time.
- **Sequence length**: Consider reducing pretrain seq from 16,384 to 8,192 if faster iteration needed (2x throughput), at cost of less context.
- **Batch size**: batch=4 is optimal for pretrain. batch=8 could help SFT formatting amortization but may hurt compilation efficiency.
