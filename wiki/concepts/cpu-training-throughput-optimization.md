---
title: CPU Training Throughput Optimization
created: 2026-12-04
type: reference
tags: []
state: current
sources: []
updated: 2026-12-04
---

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
6. **Set `TORCHINDUCTOR_VECTORIZE=1`** — enables SIMD vectorization for element-wise ops (mul, add, fill_ = 30% backward). Added to config `compile.env`.
7. **Avoid `max-autotune`** on macOS — triggers C++ compilation errors with precompiled headers.
8. **Use `torch.profiler` with `record_shapes=True` + `with_stack=True`** on the compiled model to get ATen kernel breakdown with shape grouping. Record function labels on compiled models show tiny times because the compiled graph runs as a single opaque C++ function — the ATen kernel breakdown is the reliable data for compiled models.

### Method

Script: `scripts/profile_quick.py` (BS=4, seq=16K) and `scripts/profile_quick_sft.py` (BS=1, seq=131K). Both use `torch.profiler` with `record_shapes=True, with_stack=True` on the **compiled** model. Record function labels are patched onto the uncompiled model via monkey-patching but the actual profiling runs the compiled model, so the labels capture the profiler's internal context tracking, not the C++ execution time. The **ATen kernel breakdown** is the reliable data.

### BS=4, seq=16,384 (Pretrain)

| Metric | Value |
|--------|-------|
| Compiled backward | 3,259 ms |
| Throughput | 7,952 tok/s |
| ATen events | 208 |

| ATen Kernel | Time (ms) | % of Backward |
|-------------|----------|---------------|
| aten::bmm | 12.85 | 41.7% |
| aten::mm | 8.05 | 26.1% |
| aten::mul | 5.20 | 16.9% |
| aten::div | 0.83 | 2.7% |
| aten::copy_ | 0.74 | 2.4% |
| aten::native_layer_norm_backward | 0.51 | 1.7% |
| aten::add | 0.39 | 1.3% |
| aten::silu | 0.35 | 1.1% |
| aten::cat | 0.31 | 1.0% |
| aten::fill_ | 0.28 | 0.9% |

**bmm + mm + mul = 84.7% of backward.** Nearly identical distribution to the uncompiled profiling data.

### BS=1, seq=131,072 (SFT)

| Metric | Value |
|--------|-------|
| Compiled backward | 85,868 ms |
| Throughput | 1,525 tok/s |
| ATen events | 208 |

| ATen Kernel | Time (ms) | % of Backward |
|-------------|----------|---------------|
| aten::bmm | 33.38 | 40.8% |
| aten::mm | 23.24 | 28.4% |
| aten::mul | 13.86 | 16.9% |
| aten::add | 2.29 | 2.8% |
| aten::copy_ | 1.82 | 2.2% |
| aten::div | 1.71 | 2.1% |
| aten::native_layer_norm_backward | 0.73 | 0.9% |
| aten::fill_ | 0.67 | 0.8% |
| aten::add_ | 0.51 | 0.6% |
| aten::silu | 0.48 | 0.6% |

**bmm + mm + mul = 86.1% of backward.** Same distribution as BS=4/16K — the kernel mix is invariant to batch size and sequence length.

### Record Function Labels (compiled model)

The record function labels capture the profiler's internal context tracking for the monkey-patched functions, but the actual C++ execution runs as a single `CompiledFunctionBackward`. The label times are tiny fractions of the total because they measure the overhead of entering/exiting the `record_function` context managers, not the computation.

| Label | Time (ms) | % of Total |
|-------|----------|-----------|
| LoGo.local | 0.097 | 20.5% |
| CompositionModel.body | 0.093 | 19.8% |
| Block.mixer | 0.075 | 16.0% |
| Block.norm1 | 0.065 | 13.8% |
| Block.mlp | 0.045 | 9.6% |

**Key insight:** Record function labels on compiled models are **not useful** for timing. The ATen kernel breakdown is the ground truth. Use `torch.profiler` with `group_by_input_shape=True` and `with_stack=True` on the compiled model for the ATen breakdown, and use `record_function` on the **uncompiled** model for the Python-level call graph.

### Comparison: Compiled vs Uncompiled

| Config | Compiled Bwd (ms) | Uncompiled Bwd (ms) | Ratio |
|--------|-------------------|---------------------|-------|
| BS=4, seq=16K | 3,259 | 15,736 | **4.8x** |
| BS=1, seq=131K | 85,868 | 16,873 | **0.5x** |

**Surprising result:** The BS=1/131K compiled backward (85,868 ms) is **5x slower** than the BS=4/16K uncompiled backward (15,736 ms). This is because:
1. The 131K sequence has 8x more tokens than 16K, and the backward cost scales super-linearly with sequence length for this architecture (SSD intra-chunk attention is O(T × C²/CS) per position).
2. The compiled model at 131K has a much larger graph to fuse, so the C++ kernel is bigger and slower.
3. Memory bandwidth is the hard limit — at 131K, the model must stream ~131K × 256 × 4 bytes ≈ 134 MB of activations through L3 cache, which takes ~100+ ms even at peak bandwidth.

**Conclusion:** The ATen kernel distribution is stable across configurations. The top 3 kernels (bmm 41%, mm 27%, mul 17%) dominate regardless of batch size or sequence length. This means any optimization must target these three operations specifically.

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

## Backward Pass Deep Profiling (2026-11-29)

### Per-Parameter Gradient Norms

#### Pretrain Shape: batch=4, seq_len=16,384

| Component | Grad Norm | % of Total |
|-----------|----------|-----------|
| _emb | 20.35 | 92.9% |
| blocks (all) | 7.75 | 35.4% |
| nf | 2.33 | 10.6% |
| alpha_reinject | 0.50 | 2.3% |
| router | 0.11 | 0.5% |

Top individual params:
- `_emb`: 20.35 (92.9%)
- `blocks.0.mixer.ssd_global.in_proj.weight`: 5.74 (26.2%)
- `blocks.1.mixer.ssd_global.in_proj.weight`: 3.77 (17.2%)
- `nf.weight`: 2.33 (10.6%)
- `blocks.2.mixer.ssd_global.in_proj.weight`: 1.24 (5.6%)

#### SFT Shape: batch=1, seq_len=131,072

| Component | Grad Norm | % of Total |
|-----------|----------|-----------|
| _emb | 31.59 | 95.1% |
| blocks (all) | 9.98 | 30.0% |
| nf | 2.52 | 7.6% |
| alpha_reinject | 0.54 | 1.6% |
| router | 0.07 | 0.2% |

### ATen Kernel Breakdown (torch.autograd.profiler)

#### Pretrain: batch=4, seq_len=16,384

| Function | Time (ms) | % of Backward |
|----------|----------|---------------|
| aten::bmm | 5,842 | 37.3% |
| aten::mm | 4,732 | 30.2% |
| aten::mul | 2,731 | 17.4% |
| aten::fill_ | 449 | 2.9% |
| aten::add_ | 411 | 2.6% |
| aten::div | 310 | 2.0% |
| aten::native_layer_norm_backward | 248 | 1.6% |
| aten::copy_ | 235 | 1.5% |
| aten::silu_backward | 233 | 1.5% |

#### SFT: batch=1, seq_len=131,072

| Function | Time (ms) | % of Backward |
|----------|----------|---------------|
| aten::bmm | 21,005 | 35.2% |
| aten::mm | 15,928 | 26.7% |
| aten::mul | 10,354 | 17.4% |
| aten::add_ | 5,017 | 8.4% |
| aten::fill_ | 2,622 | 4.4% |
| aten::div | 893 | 1.5% |
| aten::native_layer_norm_backward | 723 | 1.2% |
| aten::silu_backward | 554 | 0.9% |

### SSD Internal Forward Breakdown (uncompiled)

#### Pretrain: batch=4, seq_len=16,384, chunk_size=64 (256 chunks)

| SSD Operation | Time (ms) | % of SSD |
|---------------|----------|---------|
| in_proj | 37.5 | 5.4% |
| dt clamp+exp | 1.2 | 0.2% |
| log_A cumsum | 0.6 | 0.1% |
| **RoPE** | **103.0** | **14.8%** |
| **Intra-chunk attention (QK+softmax@V)** | **319.9** | **46.0%** |
| Right factors (einsum) | 30.7 | 4.4% |
| Center scan (256 chunks) | 9.6 | 1.4% |
| Left factors (einsum) | 133.7 | 19.2% |
| Combine+out_proj | 58.9 | 8.5% |
| **Total SSD forward** | **695.1** | **100%** |

#### SFT: batch=1, seq_len=131,072, chunk_size=64 (2,048 chunks)

| SSD Operation | Time (ms) | % of SSD |
|---------------|----------|---------|
| in_proj | 32.2 | 18.1% |
| dt clamp+exp | 2.0 | 1.1% |
| log_A cumsum | 0.3 | 0.2% |
| RoPE | 39.5 | 22.2% |
| Intra-chunk attention | 36.3 | 20.5% |
| Right factors | 13.9 | 7.8% |
| Center scan (2,048 chunks) | 14.9 | 8.4% |
| Left factors | 14.7 | 8.3% |
| Combine+out_proj | 23.9 | 13.5% |
| **Total SSD forward** | **177.6** | **100%** |

### Mixer Component Breakdown (Block 0, uncompiled)

#### Pretrain: batch=4, seq_len=16,384

| Component | Forward (ms) | Backward (ms) |
|-----------|-------------|---------------|
| SWA local | 76.5 | 91.6 |
| SSD global | 41.6 | 250.1 |
| GLU MLP | 15.6 | 153.8 |
| ContextNorm | ~0 | ~0 |
| Gate MLP | 3.4 | — |
| Blend | 1.8 | — |
| **Block total** | **~144** | **~844** |

#### SFT: batch=1, seq_len=131,072

| Component | Forward (ms) | Backward (ms) |
|-----------|-------------|---------------|
| SWA local | 90.5 | 615.4 |
| SSD global | 240.2 | 1,709.2 |
| GLU MLP | 163.8 | 396.6 |
| ContextNorm | ~0 | ~0 |
| Gate MLP | 7.3 | — |
| Blend | 101.6 | — |
| **Block total** | **~772** | **~3,603** |

### Key Findings

1. **aten::bmm + aten::mm + aten::mul = 85% of backward pass**. These are the three dominant ATen kernels. bmm (37%) and mm (30%) are matrix multiplications — attention QK^T, FFN projections, and SSD intra-chunk attention. mul (17%) is element-wise ops — gradient scaling, gate blending, residual connections.

2. **Embedding gradients dominate** (93-95% of total gradient norm). The embedding layer receives gradient signal from every position in the sequence, so its gradient norm is proportional to sequence length. However, the embedding has only ~65K params (256 vocab × 256 dim), so the compute cost is low.

3. **SSD backward is the largest single mixer component** (250ms pretrain, 1,709ms SFT). The backward through SSD involves:
   - Reversing in_proj (matmul backward)
   - Reversing intra-chunk attention (softmax backward + matmul backward)
   - Reversing right/left factor einsums
   - Reversing out_proj (matmul backward)

4. **SSD forward scales sub-linearly with sequence length** (695ms → 178ms for 8x more tokens). This is because:
   - Chunking keeps intra-chunk attention at O(C²) per chunk, not O(T²)
   - RoPE is O(T) but only sin/cos lookup
   - Center scan is O(T) with small state (64 per head)
   - The batch=1 vs batch=4 difference also matters (memory bandwidth vs compute bound)

5. **SWA local attention is 2-3x slower in backward than forward**. This is expected — softmax attention backward requires storing the attention weights and computing the full gradient through the softmax.

5. **The backward pass is ~3.3x the forward pass** (15,736ms vs 4,754ms for pretrain). This is typical for transformer models — backward needs to re-compute intermediate activations and apply chain rule through all operations.

## Python-Level Call Graph Profiling (2026-11-29)

### Method

`torch.compile` replaces the Python autograd graph with a single `CompiledFunctionBackward`, so `torch.autograd.profiler.group_by_stack_n` returns empty stacks. The solution is to profile the **uncompiled** model with `torch.profiler.record_function` labels on every Python function. This gives the per-function call graph. The ATen kernel breakdown from compiled profiling is the ground truth for *what* operations are slow; the record_function profiling tells us *which Python functions* produce them.

### record_function Labels (uncompiled model)

#### Pretrain: batch=4, seq_len=16,384

| Function | Time (ms) | % of Total |
|----------|----------|-----------|
| CompositionModel.body | 70,563 | 34.6% |
| CompositionModel.tied_logits | 44,489 | 21.8% |
| LoGoAttention._ssd_forward | 13,703 | 6.7% |
| MulBackward0 | 13,348 | 6.5% |
| LoGoAttention.local | 13,148 | 6.4% |
| SSD.center_factors | 11,079 | 5.4% |
| SSD.dt_clamp | 4,677 | 2.3% |
| SSD.intra_output | 3,088 | 1.5% |
| LoGoAttention.gate | 2,019 | 1.0% |
| SSD.out_proj | 1,823 | 0.9% |

#### SFT: batch=1, seq_len=131,072

| Function | Time (ms) | % of Total |
|----------|----------|-----------|
| SSD.in_proj | 386,337 | 23.3% |
| LoGoAttention._ssd_forward | 217,292 | 13.1% |
| SSD.center_factors | 216,316 | 13.1% |
| SSD.dt_clamp | 205,063 | 12.4% |
| LoGoAttention.global | 183,002 | 11.0% |
| LoGoAttention.local | 128,121 | 7.7% |
| MulBackward0 | 69,023 | 4.2% |
| CompositionModel.body | 51,190 | 3.1% |
| LoGoAttention.gate | 45,368 | 2.7% |
| SSD.right_factors | 31,724 | 1.9% |

### Granular SSD._chunkwise_forward Breakdown (SFT: batch=1, seq_len=131,072)

| SSD Step | Time (ms) | % of SSD |
|----------|----------|---------|
| **in_proj** (Linear forward) | 386,337 | 23.3% |
| **center_factors** (SSM scan loop) | 216,316 | 13.1% |
| **dt_clamp** (clamp + exp + cumsum) | 205,063 | 12.4% |
| LoGoAttention._ssd_forward (wrapper) | 217,292 | 13.1% |
| LoGoAttention.global (SSD branch) | 183,002 | 11.0% |
| LoGoAttention.local (SSD local branch) | 128,121 | 7.7% |
| right_factors (einsum B×V) | 31,724 | 1.9% |
| left_factors (einsum C×S) | 1,520 | 0.1% |
| intra_attn_logits (matmul Q×K) | 3,037 | 0.2% |
| intra_softmax (softmax) | 10,981 | 0.7% |
| intra_output (matmul @V) | 4,088 | 0.2% |
| combine (add + reshape) | 1,117 | 0.1% |
| out_proj (Linear forward) | 14,172 | 0.9% |

### Key Findings

1. **SSD.in_proj is the single largest function** at 23.3% of backward time for SFT. This is the large input projection `Linear(d_model, in_dim)` where `in_dim = q_dim + 2*kv_dim + n_heads + 2*n_state_total = 128 + 128 + 2 + 256 = 514`. For seq=131K, this is a `Linear(131072, 514)` matmul in the backward pass.

2. **SSD.center_factors (SSM scan loop) is 13.1%** — the scalar scan across chunks. For 131K with chunk_size=512, this is 256 iterations of the loop. Each iteration does a weighted state update. The loop is Python-level, not fused, so it cannot benefit from `torch.compile` kernel fusion.

3. **SSD.dt_clamp is 12.4%** — `dt.clamp(min, max)`, `exp(-dt)`, `log(A + 1e-8)`, `cumsum`. These are all element-wise operations on the full sequence, so they scale as O(T).

4. **LoGoAttention.local (SSD mode) is 7.7%** — the local branch uses SSD with window-sized chunks (chunk_size=32), so for 131K that is 4,096 chunks. The local and global branches share `in_proj` weights, but the local branch creates a temporary SSD instance and runs a second forward pass.

5. **CompositionModel.tied_logits is 21.8% for pretrain** — this includes the `log_softmax` + `gather` for negative sampling (n_negatives=128). With 128 negatives, the logit computation is expensive.

6. **The record_function total (1,657,523ms for SFT) is ~2.6x the compiled backward time (64,244ms)**. This confirms that `torch.compile` is doing massive kernel fusion — the uncompiled model does the same operations but with many more Python-level dispatches and intermediate tensor allocations.

## Research-Backed Optimizations Applied (2026-11-29)

### 1. SSD `center_factors` — Python for loop → vectorized cumsum

**Bottleneck:** `SSD.center_factors` accounts for 13.1% of SFT backward time. It is a Python `for` loop over 256 chunks (for 131K seq, chunk_size=512). Each iteration does a weighted state update: `S = W[c-1] * S + states[c]`.

**Research source:** PyTorch Mamba2 fused kernel blog (Feb 2026) identifies the State Passing loop as the primary serialization bottleneck. Tri Dao's Mamba2 algorithm (Part III) derives the closed-form solution for the chunkwise SSM scan.

**Mathematical derivation:**

The recurrence `S[c] = W[c-1] * S[c-1] + states[c]` where `W[c] = exp(G[c] - G[c-1])` expands to:

```
S[c] = P[c] * states[0] + P[c]/P[1] * states[1] + ... + states[c]
     = P[c] * cumsum_{k=0}^{c}(states[k] / P[k])
```

where `P[c] = prod_{j=0}^{c-1} W[j] = exp(G[c-1])` (with `P[0] = 1 = exp(0)`).

**Implementation:** Replaced the for loop with:
```python
P = torch.exp(G_prev)  # [B, nc, h]
weighted = (1.0 / P).unsqueeze(-1).unsqueeze(-1) * states
cumsum_weighted = torch.cumsum(weighted, dim=1)
S_state = P.unsqueeze(-1).unsqueeze(-1) * cumsum_weighted
S_state = S_state[:, -1]  # Final accumulated state (matches original)
```

**Verification:** Forward and backward pass match the original loop exactly (max diff < 1e-7). All 31 SSD + LoGo tests pass.

### 2. LoGo local SSD duplication — pre-create instance

**Bottleneck:** `_ssd_local_forward` creates a new `SSD` instance per forward pass and ties weights by replacing attributes. For `logo_local_mode="ssd"`, this means instantiating a full SSD module + replacing 3 Linear/Parameter attributes on every forward pass.

**Research source:** PyTorch Mamba2 blog emphasizes eliminating redundant kernel launches and allocations. Creating a new module per forward is wasteful even if weights are shared.

**Implementation:** Pre-create `_local_ssd` at `__init__` time with tied weight references:
```python
self._local_ssd = SSD(d_model=..., n_heads=..., d_head=..., ...)
self._local_ssd.in_proj = self._ssd_in_proj
self._local_ssd.out_proj = self._ssd_out_proj
self._local_ssd.readout_proj = self._ssd_readout
```

Then `_ssd_local_forward` simply calls `return self._local_ssd(h)`.

### 3. Compile mode + CPU env vars

**Bottleneck:** `reduce-overhead` mode minimizes kernel launch overhead but does not optimize GEMM selection. The `tied_logits` matmul (`hidden @ emb.t()`) costs 21.8% of pretrain backward.

**Research source:** PyTorch 2.5 max-autotune CPU GEMM tutorial shows C++ template GEMM outperforms ATen/mkl for linear operations. Up to 7% geomean speedup, 20% next-token latency improvement. Requires `TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS=CPP` and `TORCHINDUCTOR_FREEZING=1`.

**Implementation:** Updated smoketest config to:
- `compile.mode: max-autotune`
- `TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS: "CPP"`
- `TORCHINDUCTOR_FREEZING: "1"` (enables weight packing at compile time)

Config loader in `main.py` now reads `compile.env` dict and applies env vars before training starts.

### Expected Impact

|| Optimization | Target | Estimated Impact |
|-------------|--------|-----------------|
| Vectorized center_factors | 13.1% backward | 5-15% backward speedup (loop elimination) |
| Pre-created local SSD | 7.7% local branch | 1-3% total (allocation overhead) |
| max-autotune + CPP GEMM | 21.8% tied_logits | 5-10% tied_logits speedup |
| TORCHINDUCTOR_VECTORIZE=1 | 37% aten::mul/add/fill_ | 2-5% backward speedup (SIMD vectorization) |

**Combined estimated improvement:** 10-30% backward speedup → 3-10% total step speedup.

### TORCHINDUCTOR_VECTORIZE=1 (2026-11-29)

**Bottleneck:** `aten::mul` (17%), `aten::add_` (8.4%), `aten::fill_` (4.4%) = 30% of backward. These are element-wise operations — gradient scaling, gate blending, residual connections, softmax normalization.

**What it does:** Tells TorchInductor to emit vectorized SIMD instructions (AVX2/NEON) for element-wise loops instead of scalar Python/Tensor op dispatch. On Apple M-series (aarch64), this means NEON 128-bit vector ops.

**Implementation:** Added `TORCHINDUCTOR_VECTORIZE: "1"` to `compile.env` in the optimized smoketest config. `main.py` already loads `compile.env` vars before training.

**Expected impact:** 2-5% backward speedup. Element-wise ops are already fast in absolute terms, so this is a marginal but zero-cost optimization.

### TorchInductor Fusion Analysis (2026-11-30)

**Method:** Compiled the full loss function (body forward + tied_logits + cross_entropy + backward) with `torch.compile(mode='max-autotune')` and enabled `TORCH_LOGS=output_code,autotuning` to inspect generated C++ code. Config: BS=4, seq=16K, d_model=256, n_layers=5, n_rounds=2, logo=True, logo_local_mode='ssd'.

**Results:**

| Category | Count | Details |
|----------|-------|---------|
| Fused C++ kernels | 52 unique | Element-wise ops fused into single kernels |
| Separate matmul calls | 58 total | `bmm: 30, mm: 24, addmm: 3, _mm_plus_mm: 1` |
| Graph partitions | 67 | Each partition has its own fused kernels |
| Matmuls in single partition | 58 | The backward pass is one massive partition |

**What is fused (element-wise ops):**
- `cpp_fused__unsafe_view_mul_silu_split_18` — view + mul + SiLU + split
- `cpp_fused__unsafe_view_relu_threshold_backward_16` — view + ReLU + threshold_backward
- `cpp_fused__softmax__unsafe_view_clone_div_masked_fill_permute_slice_unsqueeze_view_3` — softmax backward chain
- `cpp_fused__to_copy__unsafe_view_add_arange_cos_div_flip_gt_logical_and_lt_masked_fill_mul_neg_permute_pow_sin_slice_slice_backward_squeeze_transpose_unsqueeze_view_where_19` — RoPE backward chain (50+ ops fused)
- `cpp_fused_select_backward_sigmoid_backward_0` — cross_entropy backward chain

**What is NOT fused (matmuls):**
- Each `extern_kernels.mm()` and `extern_kernels.bmm()` is a separate kernel launch
- Compiled via `cpp_CppMicroGemmFP32Vec_*` autotuning (separate kernel per shape)
- No fusion of consecutive matmul chains (e.g., gate×up is two separate mm calls)

**Conclusion:** TorchInductor on CPU C++ backend fuses element-wise ops aggressively but does NOT fuse matmul operations. Each `bmm`/`mm` is a separate kernel launch. The bottleneck is the **58 separate matmul kernel calls** causing memory bandwidth pressure, not unfused element-wise ops.

**Optimization implications:**
1. **Fused MLP** (weight concatenation): Reduces up-projection from 2 matmuls to 1, saving ~33% of up-projection matmul calls and ~33% of up-projection memory bandwidth. Already implemented.
2. **Algorithmic changes**: Reducing `d_ff` (up-projection dim) or using gated linear units with fewer parameters would have the biggest impact.
3. **No custom Triton kernel needed**: Triton is GPU-only. The CPU equivalent would be a C++ extension, but `torch.compile` with `max-autotune` already provides good GEMM performance via the C++ backend.

### Notes

- The `center_factors` vectorization is mathematically equivalent to the original loop (verified with unit tests).
- `max-autotune` on macOS may still have C++ compilation issues (see previous wiki note about `reduce-overhead`). If it crashes, fall back to `reduce-overhead` with `TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS=CPP` only.
- The `tied_logits` cost for pretrain (21.8%) is separate from the SSD bottleneck and may benefit more from adaptive_softmax / sampled softmax than from GEMM optimization.

## SSD Benchmark Results — segsum-based Implementation (2026-11-29)

### Method

Standalone `SSD` module (no LoGoAttention wrapper, no MLP) with composition config values:
- `d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=512`
- `dt_min=0.001, dt_max=0.1`
- `torch.compile` disabled (measuring raw SSD throughput)
- `TORCHINDUCTOR_VECTORIZE=1, FREEZING=1, OMP_NUM_THREADS=12`
- Each test: 2 warmup passes + 5 timed fwd+bwd passes (fresh model per test)
- NaN check: fresh fwd+bwd, count NaN/INF in all parameter gradients

### Results

#### Batch Size = 4 (pretrain shape)

| SeqLen | Fwd(ms) | Bwd(ms) | Total(ms) | Tok/s fwd | Tok/s total | NaN% |
|--------|---------|---------|-----------|-----------|-------------|------|
| 1,024 | 6.0 | 12.5 | 18.5 | 684,902 | 221,513 | 0.0000% |
| 4,096 | 25.7 | 17.5 | 43.2 | 638,004 | 379,397 | 0.0000% |
| 16,384 | 137.3 | 24.2 | 161.5 | 477,446 | 405,892 | 0.0000% |
| 65,536 | 1,362.7 | 1,419.4 | 2,782.0 | 192,372 | 94,227 | 0.0000% |
| 131,072 | 15,173.8 | 9,646.4 | 24,820.2 | 34,552 | 21,123 | 0.0000% |

#### Batch Size = 1 (SFT shape)

| SeqLen | Fwd(ms) | Bwd(ms) | Total(ms) | Tok/s fwd | Tok/s total | NaN% |
|--------|---------|---------|-----------|-----------|-------------|------|
| 1,024 | 2.8 | 4.5 | 7.4 | 360,668 | 139,161 | 0.0000% |
| 4,096 | 5.7 | 7.4 | 13.1 | 721,010 | 312,361 | 0.0000% |
| 16,384 | 17.7 | 27.6 | 45.4 | 924,279 | 361,253 | 0.0000% |
| 65,536 | 61.5 | 86.2 | 147.7 | 1,065,206 | 443,598 | 0.0000% |
| 131,072 | 118.5 | 167.4 | 285.9 | 1,106,251 | 458,510 | 0.0000% |

### Analysis

1. **Zero NaN gradients at all seq_lens** — the segsum-based SSD implementation is numerically stable from 1K to 128K. This confirms the fix for the pre-existing `1/P` backward overflow issue.

2. **Forward scales super-linearly at batch=4**: 6ms → 15,174ms (2,500x) for 128x sequence increase. At batch=4, the forward pass is compute-bound (large matmuls), so scaling follows O(T) × batch. At batch=1, forward is much faster (118ms at 128K) — memory bandwidth limited.

3. **Backward is 2-3x forward at short seq_lens** (1K-16K), but **forward dominates at long seq_lens** (64K-128K at batch=4). This is because:
   - At short seq_lens, backward has fixed overhead (grad accumulation, param updates for all parameters)
   - At long seq_lens, the forward matmul cost (O(T × d²)) dominates both fwd and bwd

4. **Batch=1 is more efficient at scale**: 458,510 tok/s total at 128K (BS=1) vs 21,123 tok/s at 128K (BS=4). This is because batch=1 hits better memory locality (single sequence in cache) and avoids inter-batch synchronization overhead. The per-token throughput is ~22x higher at BS=1 vs BS=4 for 128K.

5. **Optimal operating point**: For the full LoGo model (SSD + SWA + MLP), the previous training benchmarks showed:
   - Pretrain (BS=4, seq=16K): ~3,094 tok/s
   - SFT (BS=1, seq=131K): ~6,049 tok/s

   The standalone SSD benchmark at BS=1, seq=131K shows 458,510 tok/s, which is ~76x higher than the full model. This confirms the MLP (GLU + 2 matmuls) and SWA attention are the dominant cost in the full model, not SSD.

6. **Backward/forward ratio flips**: At BS=4, seq=1K, bwd/fwd = 2.1x. At BS=4, seq=128K, bwd/fwd = 0.64x. At BS=1, seq=1K, bwd/fwd = 1.6x. At BS=1, seq=128K, bwd/fwd = 1.4x. The BS=4 case shows an interesting crossover where forward becomes more expensive than backward at very long sequences.

## Mamba-2 Recurrent Mode (2026-11-30)

### Overview

Mamba-2 has two execution modes:

1. **SSD (chunkwise) mode** — used for training/prefill. Splits the sequence into chunks of size C. Each chunk attends to itself with softmax attention (intra-chunk). Between chunks, a short SSM scan of length T/C passes states forward. Most work is matrix multiplications (tensor-core friendly). This is what our current SSD implements.

2. **Recurrent (step) mode** — used for autoregressive decoding. Processes one token at a time with a constant-size state of N per head. O(1) per step, O(N) memory. The per-step update is:
   ```
   A_bar_t = exp(dt_t * A)          # decay per head, in (0, 1)
   B_bar_t = dt_t * B_t             # discretized input
   h_t = A_bar_t * h_{t-1} + B_bar_t * x_t  # state update (outer product)
   y_t = C_t^T * h_t + D * x_t    # output
   ```
   This is the same recurrence that Mamba-1 uses for decoding.

### Chunkwise vs Recurrent Interpretation of SSD

Tri Dao's blog (Part III, Algorithm) explains that the SSD algorithm has two equivalent interpretations:

**Block Matrix Decomposition:**
- Partition the semiseparable matrix into C×C blocks
- Diagonal blocks → intra-chunk attention (softmax form)
- Off-diagonal blocks → low-rank factorization via batched matmuls + SSM scan

**Chunking and State Passing (the recurrent view):**
- Step 1: Intra-chunk outputs — what is the output per chunk assuming initial state = 0?
- Step 2: Chunk states — what is the final state per chunk assuming initial state = 0?
- Step 3: **Pass states** — a recurrence on chunk final states (short sequence T/C)
- Step 4: Output states — given the true initial state, compute output contribution from carry

Step 3 is the only sequential part. It operates on T/C chunks (not T tokens), so it is tiny compared to the rest.

### Recurrent Mode for Training?

**Key insight from Tri Dao's blog:** The recurrent mode is designed for inference (token-by-token decoding). For training, the SSD chunkwise mode is preferred because:
- It uses matrix multiplications (tensor cores) — 16x faster FLOPs on GPU
- The only sequential part (Step 3: inter-chunk scan) is on T/C chunks, not T tokens
- Total training FLOPs are the same, but hardware efficiency is much better

**However, there is a potential CPU benefit:** On CPU, the bottleneck is separate kernel launches (58 matmul calls). The SSD chunkwise mode has O(T/C) intra-chunk matmuls (QK^T, attention output, decay, states, readout). If we **process chunks sequentially** (like recurrent mode but at the chunk level), we eliminate the per-chunk loop overhead and can fuse more operations.

### Recurrent Chunk Mode (Hybrid)

A "chunkwise recurrent" mode would:
1. Process one chunk at a time (not all in parallel)
2. Carry the SSM state forward between chunks
3. Eliminate the T/C separate intra-chunk matmul launches
4. Replace with a single larger fused kernel per chunk

This is what the RetNet "chunkwise algorithm" does: compute the quadratic form on each chunk one-at-a-time, pass the final state to the next chunk. Tri Dao's blog notes this is "essentially equivalent to the SSD algorithm specialized to a restricted case."

### Trade-offs for Our Model

| Aspect | SSD Chunkwise (current) | Recurrent Chunk |
|--------|------------------------|-----------------|
| Parallelism | High (all chunks at once) | Low (chunks sequential) |
| Kernel launches | O(T/C) per round | O(1) per chunk round |
| Memory | O(T) activations | O(C) activations |
| GPU fit | Good (tensor cores) | Bad (no parallelism) |
| CPU fit | Poor (58 separate launches) | Potentially better (fusable) |
| Seq len scaling | O(T) with large constant | O(T) with smaller constant |

### Recommendation

For CPU training, the recurrent chunk mode could reduce the 58 matmul kernel launches by fusing per-chunk operations. The implementation would:
1. Replace the parallel chunk loop with a sequential chunk loop
2. Carry `states` and `final_state` between chunks
3. Eliminate the `segsum` inter-chunk scan (replaced by single-state recurrence)
4. Allow torch.compile to fuse intra-chunk operations into fewer kernels

The cost: loss of parallelism across chunks. On CPU with OMP=12, this may not matter much because the chunks are already being parallelized by OpenMP. The real gain would be from fewer kernel launches and better fusion.

### Config Parameters

The `logo_local_window`, `logo_local_chunk_size`, `logo_global_window`, `logo_global_chunk_size` params are now passed through the training pipeline. They allow tuning:
- **Local window** (SWA or SSD): sliding window size for local context
- **Local chunk size**: chunk size for intra-chunk SSD attention
- **Global window**: not yet used (future recurrent mode target)
- **Global chunk size**: chunk size for global SSD attention

Increasing `logo_global_chunk_size` from 512 to 1024 or 2048 would reduce the number of chunks, directly cutting SSD bmm kernel launches by 2-4x. This is the highest-impact tuning knob available today.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
