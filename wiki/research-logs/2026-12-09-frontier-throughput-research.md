---
---
title: Frontier Research — Throughput Optimization (Dec 9, 2026)
created: 2026-12-09
updated: 2026-12-09
type: research-log
tags: [throughput, optimization, fused-kernels, attention, ssm, mamba, amx, mimo]
confidence: high
state: [CURRENT]
---

# Frontier Research — Throughput Optimization (Dec 9, 2026)

## Sources

1. **AttnFuse** (arXiv:2609.13612, Sep 2026) — Composable DSL for compiling attention to fused GPU kernels. University of Wisconsin-Milwaukee.
2. **Mamba-3** (arXiv:2603.15569, Mar 2026) — Improved sequence modeling using state space principles. CMU + Princeton + Together AI.
3. **Hyperscale Lottery** (arXiv:2604.07935v2, Jul 2026) — How SSMs have sacrificed edge efficiency. KU Leuven + Stanford.
4. **RescuCore** (arXiv:2611.20409, Nov 2026) — Integrated GPU core for Mamba-3. Accel-Sim cycle-accurate simulation.
5. **Fused-Softmax** (arXiv:2611.09225, Nov 2026) — Efficient quantized attention. AMD.
6. **TLX GLU Fusion** (AMD blog, Aug 2026) — Fused GEMM + GLU epilogue via Triton TLX. AMD MI350X.
7. **PyTorch Inductor GEMM Fusion** (blog, Apr 2026) — TorchInductor CuteDSL backend, epilogue fusion.
8. **TileGEMM** (ICPP 2026) — Boosting GEMM on AMX CPUs by exploiting data reuse.

---

## 1. AttnFuse: Fused Attention DSL (arXiv:2609.13612)

**Core insight:** PyTorch's `flex_attention` applies `score_mod` *after* the QKᵀ multiplication. RoPE is a *pre*-matmul transformation and cannot be expressed. The workaround applies RoPE in a separate kernel, paying **two extra memory round-trips** per attention layer.

**Solution:** A 10-combinator DSL (`rope`, `causal`, `sliding_window`, `full`, `block_sparse`, `alibi`, `additive_bias`, `softmax`, `relu_attention`, `scaled_dot_product`) that compiles to a **single fused Triton kernel**. RoPE is a first-class pre-matmul operation.

**Results:**
- 2.10× speedup over `flex_attention` on causal+RoPE at N=4096 (RTX 3090)
- Runs Llama-3-8B training step within 5% of hand-tuned SDPA on H100
- Block-sparse BigBird mask: 3.21× over flex_attention (84 µs vs 270 µs)

**Rotation Calculus:** Whether fused RoPE beats pre-rotation depends on the GPU's compute-to-bandwidth ratio. Fusion wins on Ampere; crossover at N* ≈ 5,500 on Hopper. This is a derived algebraic principle confirmed experimentally.

**Relevance to our SSD architecture:**
- Our `_chunkwise_cross_forward` calls RoPE *before* attention logits (ssd.py line 640-647), then softmax, then intra-chunk attention — all separate ops. This is exactly the "two extra memory round-trips" problem AttnFuse solves.
- AttnFuse demonstrates that a **small, attention-specific compiler** can close the gap between flexible research code and production kernels.
- The Rotation Calculus is directly applicable: our chunk size C=64, d_head=64. The compute-to-bandwidth ratio on M4 Max (546 GB/s unified memory) determines whether fusing RoPE into the SSD intra-chunk kernel is profitable.
- Our intra-chunk attention is [B·nc, h, C, d_head] × [h, d_head, C] — a batched set of C×C matmuls. Fusing RoPE + attention + softmax into one kernel would eliminate materializing the intermediate Q_rot, K_rot, and score matrices.

---

## 2. Mamba-3: MIMO for Decode Arithmetic Intensity (arXiv:2603.15569)

**Core insight:** SSM decoding saturates memory bandwidth with idle compute. SISO decoding has arithmetic intensity ≈ 2.5 ops/byte, while bfloat16 matmul has ≈ 295 ops/byte. The gap is enormous.

**Solution:** MIMO (Multi-Input, Multi-Output) expands the state update from outer-product to matrix-multiply, increasing arithmetic intensity by R× (R=4 in Mamba-3). Memory traffic stays similar (for small R) while FLOPs increase R×.

**Key numbers:**
- SISO: arithmetic intensity = 2.5 ops/byte
- MIMO (R=4): arithmetic intensity = Θ(R) ops/byte
- MIMO increases decoding FLOPs by 4× at fixed state size, while maintaining similar wall-clock decode latency

**Chunked algorithm:** MIMO chunks scale as CR=N=P. Setting C_MIMO = C_SISO/R maintains SISO intra-chunk FLOP count while increasing chunks by R×, giving R× total FLOP count increase.

**MIMO instantiation:** Keeps original SISO projection + element-wise scale each dimension to size R with a learnable, data-independent vector. Parameter count increases additively (DP+PR) instead of multiplicatively (DP→DPR).

**Kernel fusion:** Mamba-3 SISO fuses IP, SSM+Rotary+Gate, OP into one Triton kernel. MIMO uses TileLang with the same fusion level. Decode uses CuTe + Triton with IP, Rotary, SSM+Gate, OP.

**Relevance to our SSD re-inject:**
- Our `in_proj` issue (two separate calls for q_src and kv_src sharing weights) is analogous to the MIMO parameterization problem. MIMO shows that sharing projections and scaling dimensionally is more efficient than separate calls.
- Our chunk size C=64 with d_head=64 already sets C=d_head, which is the optimal setting from the Mamba-3 paper. This means our intra-chunk FLOP count is already at the theoretical minimum for linear-time SSD.
- The MIMO insight about arithmetic intensity is relevant: our C×C attention (64×64) has very low arithmetic intensity (~8k MACs per chunk). Increasing chunk size would increase intra-chunk FLOPs but hurts the O(T) guarantee.

---

## 3. Hyperscale Lottery: MIMO Costs Edge (arXiv:2604.07935v2)

**Core insight:** Mamba-3's MIMO, designed to saturate hyperscale GPUs at B≫1, imposes a **48% latency penalty at B=1** for 15M-parameter models and **22% at 880M**. This is the "Hyperscale Lottery" — architectures optimized for cloud throughput sacrifice per-token edge efficiency.

**Mechanism:** MIMO converts state updates from vector outer products to matrix-matrices, increasing operational intensity by R×. This helps B≫1 decode but is "actively harmful during the prefill phase, where the additional computation provides no throughput benefit."

**Scaling:** D_model scales by 1/√R to maintain parameter count. SSM operations scale as L·D·N·R. Net effect: 2× increase in computation and energy per token. Dense projections scale as D_model² while state updates scale as D_model. Shrinking models disproportionately increases state-update latency.

**Table data (880M, B=1):**
| Variant | Total GOps/token | State-update GOps/token | Op. Intensity | A100 Throughput |
|---|---|---|---|---|
| Mamba-2 SSD | 1.46 | 0.075 | 31.7 | 22,601 tok/s |
| Mamba-3 MIMO | 1.71 | 0.189 | 37.0 | N/A |

**Relevance to our SSD re-inject:**
- Our benchmark uses B=2, which is closer to edge than hyperscale. The Hyperscale Lottery warns that MIMO-like optimizations (increasing R) may hurt us.
- Our d_model=256, d_head=64, n_layers=5 is a small model. The Hyperscale Lottery shows the penalty worsens as models shrink.
- **Recommendation:** Keep mamba3_mimo_rank=2 (our current setting) and avoid increasing it. The MIMO benefit only materializes at high batch sizes on GPUs.

---

## 4. RescuCore: Specialized Mamba-3 GPU Core (arXiv:2611.20409)

**Core insight:** Mamba-3's algorithmic innovations (MIMO, exponential-trapezoidal discretization, RoPE) create complex execution patterns that interleave dense projections, elementwise ops, and sequential state updates. Despite kernel fusion, operations remain fragmented across many kernels.

**Solution:** RescuCore — a specialized GPU execution unit integrated alongside CUDA Cores and Tensor Cores within each SM subpartition. Handles discretization, normalization, RoPE, MIMO computation, recurrent state updates, and output gating.

**Results (cycle-accurate Accel-Sim simulation):**
- 1.4×–9.4× speedup and 1.4×–5.0× energy reduction during prefill
- 1.3×–2.8× speedup and 1.2×–2.6× energy reduction during autoregressive decoding

**Relevance:** This confirms our finding that SSM execution is fragmented across many kernels. RescuCore solves this with hardware specialization. For our software-only optimization path, the equivalent is kernel fusion — exactly what AttnFuse demonstrates for attention.

---

## 5. Fused-Softmax: Quantized Attention (arXiv:2611.09225, AMD)

**Core insight:** Low-precision matrix throughput grows far faster than vector-arithmetic throughput. Softmax has become the pipeline bottleneck for attention.

**Solution:** Move softmax work onto matrix cores using a speculatively frozen row maximum and affine exponential approximation. The max subtraction folds into the score GEMM's accumulator. Exponential evaluation uses Schraudolph's method folded into the score GEMM operands.

**Results:** MXFP8/6/4 kernels reach 3.0/4.0/4.6 PFLOP/s on AMD MI355X. 2.1×–3.2× speedup over BF16 attention.

**Relevance:** Our SSD intra-chunk attention uses softmax per chunk. Fusing softmax into the C×C GEMM would eliminate the vector-arithmetic bottleneck. This is particularly relevant for our C=64 chunks where softmax dominates the per-chunk cost.

---

## 6. TLX GLU Fusion: Fused GEMM + Epilogue (AMD blog, Aug 2026)

**Core insight:** After a GEMM produces intermediate activation X, a separate kernel reloads X from HBM to apply the gate (GLU: out = X + X*Y). The gate is entirely memory-bound as a standalone operation. An unfused path pays 4× the memory traffic (176 MB for M=1024, N=21568) for one math expression.

**Solution:** Four successive kernel versions eliminating:
1. Bias add (folded into accumulator)
2. Y load staging (direct-to-LDS async loads)
3. Software pipelining (overlap computation with memory)
4. Epilogue gate (collapse to single fma: `fma(X, Y, X)`)

**Results:** V4 kernel reaches 357/502/619 TFLOPS for K=256/512/1024, **up to 1.8× higher than torch.compile** baseline, and outperforms rocBLAS even though rocBLAS computes only the matmul (V4 fuses bias + gate on top).

**Relevance to our MLP:**
- Our MLP uses `x + x * gate` (GLU-style gating). This is exactly the pattern TLX optimizes.
- Our `block_4_mlp` = 25.6ms at T=32k, `block_4_n2` (RMSNorm) = 18.5ms. These are the forward bottlenecks.
- Fusing the MLP's up-projection + activation + gate + down-projection into a single kernel could eliminate the intermediate memory round-trip.

---

## 7. PyTorch Inductor Epilogue Fusion (blog, Apr 2026)

**Core insight:** Inductor fuses GEMM epilogues (bias add, ReLU, etc.) into Triton/CUTLASS GEMM templates, but **cuBLAS kernels are opaque** — nothing can be scheduled into them. Epilogue fusion only works when template autotuning (`mode="max-autotune"`) picks a Triton template over cuBLAS.

**CuteDSL roadmap:** TorchInductor is adding epilogue fusion to the CuteDSL backend. `cutlass_api` already provides epilogue-fusion-capable (EFC) kernels supporting auxiliary tensor loads/stores, elementwise operations, and activations (relu, sigmoid, tanh).

**Relevance:** Our `torch.compile` with `reduce-overhead` may not be fusing because it dispatches to cuBLAS (opaque). On CPU, the equivalent is Intel MKL/DNNL which is also opaque. We may need to write custom fused kernels to achieve what AttnFuse achieves via Triton.

---

## 8. TileGEMM: AMX Data Reuse (ICPP 2026)

**Core insight:** AMX tiles (32×32 for bfloat16) can be reused across multiple GEMM computations without reloading from memory. TileGEMM exploits data reuse patterns in GEMM tiling to boost AMX performance.

**Results:** 7.27–20.40% improvement over MKL and OpenBLAS BFloat16 GEMM.

**Relevance:** Our C×C intra-chunk attention (64×64) with C=64 means each chunk's B-matrix (the C×d_head keys) can be reused across multiple C×C GEMMs within the same chunk. TileGEMD demonstrates that AMX tile reuse on CPU can extract 7–20% from small GEMMs.

---

## Summary: Actionable Optimizations for Our SSD Re-Inject

| Priority | Optimization | Source | Expected Impact |
|---|---|---|---|
| **P0** | Fuse `in_proj` + RoPE + attention logits + softmax + intra_matmul + out_proj | AttnFuse | 2.1× on fused attention path |
| **P0** | Fuse MLP: up_proj + activation + gate + down_proj | TLX GLU Fusion | 1.5–1.8× on MLP path |
| **P1** | Replace sigmoid gate with ReLU² | AMX paper | Eliminates 2.7× SiLU overhead |
| **P1** | Fuse softmax into C×C GEMM epilogue | Fused-Softmax | Eliminates softmax vector bottleneck |
| **P2** | Use `max-autotune` mode to enable Triton templates over cuBLAS | PyTorch Inductor | Enables epilogue fusion |
| **P2** | Keep mimo_rank=2, do not increase | Hyperscale Lottery | MIMO hurts B=2 prefill |
| **P3** | Exploit AMX tile reuse for C×C chunks | TileGEMM | 7–20% on small GEMMs |

---

## Related

- [[2026-12-09-amx-throughput-optimization|AMX Throughput Optimization — GEMM and Dispatch Strategies]] — Diamos blog post analysis: dispatch floor, GEMM size requirements, ReLU² vs SiLU, fused kernels.
- [[bench/output/benchmark/RESULTS.md]] — Current benchmark results showing backward degradation at T=16k+
- [[bench_deep_bottleneck.py]] — Deep profiler showing SSD ops are NOT the bottleneck
