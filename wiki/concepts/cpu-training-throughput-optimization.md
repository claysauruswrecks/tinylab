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

## Files

- `tinylab/train/loop.py` — training loop, throughput calculation, early stopping
- `tinylab/train/main.py` — compile setup, warmup
- `tinylab/model/composition_model.py` — `compiled_loss`, `enable_compile`, `compiled_body`
- `tinylab/data/dataset.py` — streaming dataset, `_process_batch`, `_format_messages`
