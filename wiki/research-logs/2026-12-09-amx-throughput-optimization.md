---
---
title: AMX Throughput Optimization — GEMM and Dispatch Strategies
created: 2026-12-09
updated: 2026-12-09
type: research-log
tags: [amx, throughput, optimization, gemm, dispatch, ssd, composition-model]
confidence: high
state: [CURRENT]
---

# AMX Throughput Optimization — GEMM and Dispatch Strategies

## Source

- **Blog post:** http://gregdiamos.com/2026/09/07/outrageously-small-neural-networks.html
- **Paper:** arXiv:1910.09362 — "Outrageously Small Neural Networks" (Diamos et al., 2026)
- **Code:** `vendor/amx-reasoning-v1-instruct/m2r/model/moe.py`, `torch_model.py`
- **Hardware:** Intel Xeon 6 (Emerald Rapids / Granite Rapids) with AMX tile instructions

## Key Findings

### 1. Dispatch Floor = 1.4-1.5 µs — Number of GEMM Calls Is a First-Order Cost

The dispatch overhead (routing tokens to experts, gathering weights) costs 1.4-1.5 µs per dispatch call. A per-token MoE would spend its entire budget in dispatch.

**AMX fix:** Block routing + concatenated experts into a single matmul.
- 256 consecutive tokens share the same k experts (top-k=2)
- Gathered experts concatenate into ONE GEMM: `[h_1 .. h_k] [D_1 ; .. ; D_k]`
- This is exact — the matmul the AMX sees is identical to a dense `d_ff = k * d_ff_e` MLP
- Tokens per expert = `route_block` (256), NOT `n_tokens / n_experts`
- Classic top-1 grouping at E=1024 and T=32,768 gives 32 rows per GEMM → 89 GF/s
- Block routing + concat → 1,524 GF/s (17x improvement)

**Our SSD application:** We issue **two separate `in_proj` calls** in `_chunkwise_cross_forward` (line 596-597: `self.in_proj(q_src)` and `self.in_proj(kv_src)`). Since q_src and kv_src share the same `in_proj` weights, this doubles the dispatch overhead. Fix: fuse into one call or use a single `in_proj` with shared weights.

### 2. 70 MFLOP Per GEMM Minimum to Clear 1,500 GF/s — Small GEMMs Are Wasteful

Small GEMMs cannot saturate the AMX pipeline. Need M·N ≳ 150,000 at K=256.

**Our SSD application:** Our GEMMs are:
- `in_proj`: [B·T, d_model] × [d_model, in_dim] — at T=32k, B=2: 65,536 × 256 × 1,024
- `out_proj`: [B·T, q_dim] × [q_dim, d_model]
- **Intra-chunk attention:** [B·nc, h, C, d_head] × [h, d_head, C] — C×C = 64×64 = 4,096 per chunk

The C×C intra-chunk attention (64×64) is tiny — only ~8k MACs per chunk. At nc=512 chunks (T=32k), that is 512 small GEMMs, each well below the 70 MFLOP floor. This is the primary throughput bottleneck.

### 3. Compiled Body Runs at 1,810 GF/s Forward, 699 Fwd+Bwd

The elementwise epilogue (silu, multiply, gate) is larger than the GEMM itself. `torch.compile` fuses it into the matmul, making the GEMM the dominant cost.

**Our SSD application:** Our forward pass has many elementwise ops between GEMMs:
- RoPE (ssd.py line 640-647)
- Softmax (ssd.py line 658)
- Mask filling (ssd.py line 657)
- BC normalization (ssd.py line 616-624)
- These all prevent fusion. Fix: fuse RoPE + attention + softmax + out_proj into a single kernel.

### 4. ReLU² vs SiLU — Memory Floor Matters

`relu2(a)*b` costs the same as `a*b` (memory floor). `silu(a)*b` is **2.7x** either. Full MLP: 1,529 GF/s vs 1,134 GF/s.

**Our SSD application:** Our gate uses `torch.sigmoid` (logo_attention.py line 822). Fix: replace with ReLU² or a cheaper approximation.

### 5. Sparse Gradient Scatter By Hand — Buffers Not Parameters

`index_select` on an autograd-owned bank has a DENSE backward: it allocates and zeroes the whole bank for every gather. Measured 121-159 ms vs 24-28 ms.

**AMX fix:** Banks are BUFFERS, not parameters. A custom `_Gather` Function scatters the k touched rows into an fp32 gradient bank itself. The gradient accumulates in fp32 because several blocks in a step hit the same expert and bf16 has eight mantissa bits.

**Our SSD application:** Our re-inject gate is a single parameter. No sparse ops. Not applicable.

### 6. No Graph Breaks From Dynamic Shapes

Dynamic shapes cause recompilation, killing fused performance.

**AMX fix:** Bucketed graded gather to cap shape count.

**Our SSD application:** Our chunked layout is fixed (C=64). No dynamic shapes. Good.

## Bottleneck Summary (Our SSD Re-Inject Architecture at T=32k, B=2)

| Op | Time (ms) | % of Fwd | AMX-optimizable? |
|---|---|---|---|
| `block_4_mixer` (local SSD) | 63.8 | 4.1% | Yes — fuse in_proj + RoPE + attn + softmax + out_proj |
| `block_3_mixer` (local SSD) | 49.3 | 3.2% | Same |
| `block_2_mixer` (local SSD) | 48.8 | 3.1% | Same |
| `block_1_mixer` (local SSD) | 48.8 | 3.1% | Same |
| `block_0_mixer` (full mode) | 32.4 | 2.1% | Yes — also fuse SWA + gate + norm |
| `block_4_mlp` | 25.6 | 1.6% | Yes — fuse gate/up/down |
| `block_3_n2` (RMSNorm) | 18.6 | 1.2% | No — already fused (F.rms_norm) |

SSD internal ops total ~40ms (2.5% of forward time). The bottleneck is not SSD — it is the dispatch overhead of many small GEMMs and elementwise ops that prevent kernel fusion.

## Optimization Strategy

The AMX paper's core insight: **dispatch overhead dominates when GEMMs are small**. Our architecture already chunks (C=64), but the per-chunk GEMMs are tiny. The fix is not to change chunking — it is to **fuse the elementwise ops into the GEMM kernels** so the dispatch floor becomes negligible.

Priority actions:
1. **Fuse `in_proj` + RoPE + attn_logits + softmax + intra_matmul + out_proj** into a single kernel
2. **Replace sigmoid gate with ReLU² or GeLU** (memory floor)
3. **Use torch.compile with reduce-overhead** (already enabled, verify it is fusing)
4. **Eliminate the duplicate `in_proj` call** in `_chunkwise_cross_forward` (q_src and kv_src share weights)

## Related

- [[v0-model]] — our replication of the AMX paper model
- [[composition-model-gradient-flow-fixes|CompositionModel — Structural Gradient Flow Fixes]]
- [[bench_ssd_inject_throughput.py]] — throughput benchmark script
- [[bench_deep_bottleneck.py]] — deep bottleneck profiler
- [[bench/output/benchmark/RESULTS.md]] — benchmark results
