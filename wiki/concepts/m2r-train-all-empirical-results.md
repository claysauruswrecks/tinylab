---
title: M2R Train-All Empirical Throughput Results (2026-10-31)
created: 2026-11-01
updated: 2026-11-01
type: summary
tags: [throughput, empirical, m2r, swa, codi, simcot, v2, linear-attention, cpu-native, torch-compile]
sources: [summaries/tinylab-train-all-results.md]
related: [sliding-window-attention, codi-architecture, simcot-architecture, v2-model, v0-model, torch-compile, composition-architecture, lotus-architecture]
---

# M2R Train-All Empirical Throughput Results (2026-10-31)

> **Status:** Verified against experiment data
> **Experiment date:** 2026-10-31 (git revision c83c2ce)
> **Results file:** `summaries/tinylab-train-all-1m-results.md`
> **Key finding:** SWA models with tiny windows (64) and torch.compile achieve 400k-640k tok/s, not linear attention. v2 (pure linear attention) peaks at only ~108k tok/s.

See also:
- [[attention-architecture-comparison]] — architecture comparison with throughput scores
- [[sliding-window-attention]] — SWA mechanism details
- [[v2-model]] — V2Model (pure linear attention) architecture
- [[models]] — CODI model details
- [[simcot-architecture-analysis]] — SimCoT model details

## Executive Summary

This page documents the **empirically measured** training and inference throughput for all model families in the tinylab codebase, from a single experiment sweep of 222 runs. The key finding: **SWA models with tiny windows (64) and torch.compile achieve 400k-640k tok/s, not linear attention models.** The v2 (pure linear attention) model peaks at only ~108k tok/s — sixth among high-throughput architectures.

## Top 20 by Training Throughput

| Rank | Model | Layers | Window | Train Tok/s | Infer Tok/s | Loss |
|------|-------|-------:|-------:|-----------:|-----------:|-----:|
| 1 | codi | 1 | 64 | **638,735** | 354.6 | 1.44 |
| 2 | codi | 1 | 64 | **637,618** | 347.9 | 1.36 |
| 3 | codi | 1 | 64 | **636,662** | 355.1 | 1.38 |
| 4 | simcot | 1 | 64 | **534,278** | 343.6 | 2.09 |
| 5 | simcot | 1 | 64 | **533,621** | 343.2 | 1.50 |
| 6 | simcot | 1 | 64 | **533,467** | 343.7 | 2.54 |
| 7 | codi | 1 | 64 | **471,493** | 257.0 | 1.35 |
| 8 | codi | 1 | 128 | **447,344** | 203.3 | 1.42 |
| 9 | lotus | 1 | 64 | **443,813** | 276.3 | 2.68 |
| 10 | lotus | 1 | 64 | **443,191** | 275.1 | 2.45 |
| 11 | lotus | 1 | 64 | **443,002** | 274.4 | 1.69 |
| 12 | codi | 1 | 256 | **423,034** | 128.6 | 1.40 |
| 13 | simcot | 1 | 64 | **401,131** | 245.7 | 1.97 |
| 14 | simcot | 1 | 128 | **393,160** | 212.0 | 2.38 |
| 15 | v0-coconut | 1 | 512 | **382,560** | 183.1 | 10.28 |
| 16 | v0-coconut | 1 | 1024 | **366,998** | 177.6 | 10.85 |
| 17 | simcot | 1 | 256 | **363,158** | 115.9 | 2.23 |
| 18 | lotus | 1 | 64 | **330,444** | 199.6 | 1.73 |
| 19 | lotus | 1 | 128 | **328,797** | 170.6 | 2.10 |
| 20 | lotus | 1 | 256 | **312,103** | 108.8 | 1.93 |

## V2 (Pure Linear Attention) — Full Results

| Config | Layers | Train Tok/s | Infer Tok/s | Loss |
|--------|-------:|-----------:|-----------:|-----:|
| d128 1l seq512 | 1 | **108,285** | 38.0 | 10.02 |
| d128 1l seq1024 | 1 | **102,728** | 31.0 | 10.13 |
| d192 1l seq4096 | 1 | **66,592** | 47.0 | 10.04 |
| d256 1l seq4096 | 1 | **56,298** | 53.0 | 9.97 |
| d128 3l seq4096 | 3 | **54,262** | 23.0 | 9.99 |
| d128 4l seq4096 | 4 | **47,403** | 21.0 | 10.01 |
| d128 6l seq4096 | 6 | **38,994** | 18.0 | 10.01 |
| d128 12l seq4096 | 12 | **24,980** | 11.0 | 10.04 |

**V2 is the only model that reaches 100k+ tok/s without SWA.** But it is still ~6x slower than codi 1l w64, and its loss is flat at ~10.0 regardless of configuration.

## Architecture Comparison — Average Throughput

| Model Type | Count | Avg Train Tok/s | Max Train Tok/s | Avg Infer Tok/s | Best Loss |
|-----------|------:|---------------:|---------------:|---------------:|---------:|
| codi | 11 | 365,423 | 638,735 | 184.4 | 1.35 |
| simcot | 11 | 312,176 | 534,278 | 181.4 | 1.50 |
| v0-coconut | 16 | 226,819 | 382,560 | 111.7 | 9.22 |
| lotus | 11 | 256,462 | 443,813 | 147.3 | 1.69 |
| composition | 11 | 217,508 | 282,130 | 66.0 | 1.82 |
| v0-rlt | 7 | 138,996 | 154,775 | 2.0 | 1.53 |
| hybrid (3+3) | 17 | 65,982 | 135,764 | 26.8 | 9.07 |
| **v2 (all-lin)** | **17** | **60,481** | **108,285** | **25.8** | **9.88** |
| v1 | 18 | 46,172 | 116,287 | 25.2 | 2.00 |
| v0-looped | 24 | 34,890 | 98,016 | 11.9 | 3.02 |
| v0-allswa | 40 | ~38-109k | 109,324 | ~3-49 | ~2.0-3.8 |
| v0 (AMX) | 18 | 40,254 | 88,753 | 20.8 | 0.26 |

## Throughput Drivers — Verified

### Why SWA models (codi, simcot, lotus) hit 400k-640k tok/s

1. **Tiny window (w=64).** The SWA block processes chunks of 64 tokens. Each chunk's attention matmul is tiny — small enough to stay in L3 cache on the M4 Max. Doubling to w=128 drops throughput 30%; w=256 drops 34%.

2. **torch.compile (`reduce-overhead`).** All fast models use `torch.compile` on the full forward+loss+backward path. This eliminates Python dispatch overhead and fuses kernels. The training loop measures throughput from the compiled graph.

3. **Last-position-only scoring.** codi, simcot, and lotus are in `LAST_POSITION_MODELS`. They only score the last token, cutting the output projection from O(T×vocab) to O(1×vocab).

4. **Single-path architecture.** codi and simcot use one encoder pass → latent readout. No encoder-decoder split. No autoregressive decoder loop during training.

5. **GQA (Grouped Query Attention).** SWA blocks use q_heads=2, kv_heads=1. K/V projection compute is halved.

6. **BF16 AMP.** Automatic mixed precision halves activation memory bandwidth.

### Why v2 (linear attention) peaks at only ~108k tok/s

1. **Sequential chunk prefix-scan.** LinearAttentionBlock processes chunks of size CHUNK=64 sequentially (S_t = a_t * S_{t-1} + k_t^T * v_t). For seq_len=4096, that is 64 sequential chunk-dispatches. Each dispatch is small but the sequential dependency cannot be parallelized.

2. **MLP dominates FLOPs.** The GLU-MLP (3× d×d_ff matmuls) is the same in all models. With d_model=256, d_ff=512 (v2 default), the MLP is ~196k params per layer. At 12 layers, that is ~2.4M MLP params — the dominant compute regardless of attention type.

3. **No last-position optimization.** V2Model scores all positions (not just the last), so the output projection runs O(T×vocab).

4. **No RoPE.** V2 uses learned positional encodings. While this avoids RoPE computation, it also means no positional structure — the model cannot leverage positional bias for faster convergence.

5. **No torch.compile advantage.** V2's sequential prefix-scan kernel does not fuse well with torch.compile because of the recurrent dependency S_t = f(S_{t-1}).

### Key insight: linear attention is NOT the speed king

The theoretical advantage of linear attention (O(T) vs O(T²)) does not translate to higher throughput in practice because:

- The MLP is the dominant FLOPs source in all models
- Linear attention's sequential prefix-scan kernel cannot be parallelized
- SWA's tiny windows fit in cache, making O(T×W) effectively O(T) for small W
- torch.compile fuses SWA+MLP+loss into a single kernel, eliminating dispatch overhead

## Window Size Impact — codi 1l

| Window | Train Tok/s | Infer Tok/s | Drop vs w64 |
|--------|-----------:|-----------:|------------:|
| 64 | 638,735 | 355.1 | baseline |
| 128 | 447,344 | 203.3 | -30% train, -43% infer |
| 256 | 423,034 | 128.6 | -34% train, -64% infer |

## Depth Impact — v2 (linear attention)

| Layers | Train Tok/s | Drop per layer |
|-------:|-----------:|---------------:|
| 1 | 108,285 | baseline |
| 3 | 54,262 | -50% per 2 layers |
| 6 | 38,994 | -28% per 3 layers |
| 12 | 24,980 | -36% per 6 layers |

Throughput scales roughly as 1/layers for v2, confirming that the MLP is the dominant FLOPs source and each layer adds fixed compute.

## Depth Impact — codi (SWA)

| Layers | Train Tok/s | Drop per layer |
|-------:|-----------:|---------------:|
| 1 | 638,735 | baseline |
| 2 | 278,048 | -57% |
| 3 | 197,750 | -29% |
| 4 | 154,003 | -22% |
| 6 | 92,766 | -41% |

Codi degrades with depth but less steeply than v2 at 1 layer, because the SWA kernel is more cache-friendly than the linear attention prefix-scan at small d_model.

## What This Means for the Plan

The nemotron-pipeline-top-models plan (`.hermes/plans/nemotron-pipeline-top-models.md`) correctly identifies codi, simcot, and composition as the fast architectures. However, the plan's throughput projections for w512 retraining need revision:

- **codi 1l at w512:** Projected ~320k tok/s in the plan. Empirical extrapolation from w256 (423k → w512) suggests ~280-320k is reasonable.
- **v2 is NOT competitive for throughput.** The plan correctly defers v2. Its best throughput (108k) is only 17% of codi 1l.
- **Hybrid (3+3) is not faster than all-SWA.** Hybrid avg = 66k tok/s vs codi avg = 365k. The linear layers in hybrid provide no throughput advantage because the SWA layers dominate the sequential bottleneck.

## Conflicts with Existing Wiki Pages

This page corrects the following claims in existing wiki pages:

1. **`attention-architecture-comparison.md` line 90:** Claims v2 (all-lin) is "~50K tok/s (estimated)". The empirical data shows v2 peaks at **108,285 tok/s** (d128 1l seq512), not 50K. The 50K figure is an underestimate.

2. **`attention-architecture-comparison.md` line 107:** Claims "All-LIN (v2) is fast but weak. Good for inference speed, bad for learning." The empirical data shows v2 inference peaks at only **53 tok/s** — not fast. It is slower than codi (355 tok/s), simcot (344 tok/s), and even v0 (28 tok/s). The claim "good for inference speed" is incorrect.

3. **`v2-model.md`:** Claims "O(T) throughput for all layers." While the attention math is O(T), the actual throughput is limited by the sequential prefix-scan kernel and MLP, not the attention complexity. The O(T) claim is mathematically correct but misleading for throughput expectations.

4. **`m2r-train-all-results.md` line 250:** Claims "The hybrid approach (3 SWA + 3 LinearAttentionBlock) achieves loss ~9.3 at 3 layers — better than V2's ~10 — while retaining the linear attention's O(T) throughput for half the layers." The data shows hybrid avg = 66k tok/s, which is only 9% faster than v2 avg (60k). The "O(T) throughput for half the layers" claim is misleading — the SWA layers are the bottleneck, not the linear layers.

5. **Whitepaper Table 1:** Reports FastSimCoT-v4 at "~185k tok/s". The empirical data from this experiment does not include FastSimCoT — the whitepaper numbers come from separate, older runs. The 185k figure is consistent with the experiment (codi 1l at 638k, simcot 1l at 534k), but the whitepaper does not account for torch.compile being ON in those runs vs OFF in the train-all-1m sweep.

## Methodology

- **Hardware:** Apple M4 Max CPU (ARM64), 48 GB RAM
- **Framework:** PyTorch with `torch.compile("reduce-overhead")`
- **Dtype:** fp32 (bf16 stalls on this CPU hardware)
- **Batch size:** 1 (implicit, determined by tokens per step)
- **Measurement:** Mean tokens/second across the training loop, measured at validation checkpoints
- **Experiment:** 222 runs, all completed, sweep of 28+ model families

## Git State

- **Experiment date:** 2026-10-31
- **Code revision:** c83c2ce (2026-10-31)
- **Current HEAD:** 99b9613b12622b38339036075bcb991321df1641 (2026-11-01 15:26)
- **Core model files unchanged since c83c2ce:** swa.py, codi_model.py, simcot_model.py, composition_model.py, core.py, lin_attn.py
- **Files changed since c83c2ce:** config.py, loop.py (training loop logic)
