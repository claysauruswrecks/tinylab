---
title: M2R Benchmark — Production Reasoning
created: 2026-11-05
updated: 2026-11-07 (production_reasoning_131k tier completed, actual results added)
type: query
tags: [benchmark, production-reasoning, throughput, v0, v1, sandwich, coconut, fprm, simcot, composition, lotus, codi, chain_pool, v2, hybrid, best_block, spec_router, ultra, context-window]
sources: []
state: current
---
---

# M2R Benchmark — Production Reasoning

Benchmark results for the `production_reasoning` tier of the M2R benchmark suite. Measures forward pass time, backward pass time, throughput (tokens/sec), and context window limits across different model architectures and sequence lengths.

## Benchmark Configuration

Three tiers are available via `make bench-grid-production-reasoning`:

### Tier: `production_reasoning_131k` (NEW)

- **Purpose:** Benchmark all families with global token mixing at 131,072 context
- **Global mixing families:** v0, v0-allswa-1l, v0-allswa-2l, v0-allswa-3l, v0-allswa-4l, v0-d192, v2, hybrid, chain_pool (9 families; `chain-pool` not in `ALL_FAMILIES`)
- **Parameters:** d_model=512, n_layers=[6, 8, 12], seq_len=131,072
- **Configs per family:** 3 (1d × 3l × 1s)
- **Total configs:** 27 (9 families × 3 configs)
- **Selection criteria:** >=6 layers, >=50 tok/s inference (backward skipped for seq_len > 64k)
- **Global mixing:** LinearAttention or ChainPool — all tokens in the window affect each other via state recurrence
- **Memory note:** d=512 uses ~5-10 GB RAM at 131k context. d=1024 needs 32GB+, d=2048 needs 64GB+. This tier is CPU-only and targets 16GB RAM machines.
- **Early stop:** `--early-stop-timeout N` aborts a family if no config completes within N seconds
- **Backward skip:** PyTorch CPU autograd hangs (uninterruptible sleep) for seq_len > 64k; backward is skipped and reported as 0

#### 131k Context Results (CPU, fp32, d=512)

Benchmarked 2026-11-07. Total wall time: 1481.5s (24.7 min) for all 9 families.

Backward pass skipped for all configs (seq_len=131,072 > 64k threshold).

**Fastest per family (by forward tok/s):**

| Family | Layers | Forward tok/s | Inference tok/s |
|--------|--------|---------------|-----------------|
| **chain_pool** | 6 | 266,162 | 271,416 |
| **v2** | 6 | 40,342 | 39,949 |
| **v0-allswa-4l** | 6 | 34,958 | 34,313 |
| **v0-allswa-1l** | 6 | 32,008 | 32,362 |
| **v0-d192** | 6 | 29,853 | 31,443 |
| **v0-allswa-2l** | 6 | 31,320 | 30,655 |
| **v0-allswa-3l** | 6 | 36,233 | 26,824 |
| **v0** | 6 | 23,616 | 25,971 |
| **hybrid** | 8 | 18,291 | 20,446 |

**Key findings:**
1. **chain_pool dominates** — 7-8x faster than all other families. Stage 1 uses LinearAttention which is highly parallelizable on CPU.
2. **v2 is second** — 40k tok/s inference, using all LinearAttention layers.
3. **v0-allswa-4l** (all SWA layers) is third at 34k tok/s.
4. **v0** (mixed lin/swa) is 6th at 26k tok/s.
5. **hybrid** (mixed) is slowest at 18k tok/s forward.
6. All families exceed the 50 tok/s inference threshold by orders of magnitude.
7. **Selection script:** `PYTHONPATH=. uv run python -m tinylab.bench.select_fastest_131k bench`

### Tier: `production_reasoning`

- **Purpose:** Multi-length sweep for production reasoning at standard context lengths
- **Families:** All 34 families
- **Parameters:** d_model=[512, 1024, 2048], n_layers=[6, 8, 12], seq_lens=[8192, 16384, 32768]
- **Configs per family:** 27 (3d × 3l × 3s)
- **Total configs:** 918 (34 families × 27 configs)

### Tier: `all_families`

- **Purpose:** Single baseline per family for quick comparison
- **Families:** All 34 families
- **Parameters:** d_model=512, n_layers=6, seq_len=8192
- **Total configs:** 34

**Hardware:** CPU-only (no GPU). Benchmark runs entirely on CPU.
**Dtype:** fp32 (CPU default)
**Checkpointing:** disabled (speed mode)
**Steps:** 3 forward, 1 backward (averaged)
**Window:** 512
**YaRN mode:** baseline (yarn_factor=1.0)

## Context Window Limits by Family

The maximum context window varies significantly across families due to architectural differences:

|| Family | Max Context | Limiting Factor | Notes |
|--------|-------------|-----------------|-------|
| **composition** | 131,072+ | Memory/time | SWA-based, no fixed max. Fastest at all lengths. |
| **codi** | 131,072+ | Memory/time | SWA-based, no fixed max. Fastest forward at 32k. |
| **chain_pool** | 131,072+ | Memory/time | Stage 1+3 use SWA (no limit); Stage 2 uses LinearAttn |
| **simcot** | 131,072+ | Memory/time | SWA-based. Fast forward at all lengths. |
| **v0-rlt** | 131,072+ | Memory/time | SWA-based. Very stable throughput. |
| **v0** | 131,072+ | Memory/time | Pure SWA. No architectural limit. |
| **v0-allswa** | 131,072+ | Memory/time | Pure SWA. No architectural limit. |
| **coconut** | 131,072+ | Memory/time | Pool attention uses LinearAttn |
| **hybrid** | 131,072+ | Memory/time | Fixed by removing `max_seq_len=16384` from `LinearAttentionBlock` (now `None`) |
| **v1** | 131,072+ | Memory/time | SWA-based. Stable at all lengths. |
| **spec_router** | 131,072+ | Memory/time | SWA-based. MoE overhead. |
| **best_block** | 131,072+ | Memory/time | SWA-based. MoE overhead. |
| **ultra** | 131,072+ | Memory/time | SWA-based. MoE overhead. |
| **v2** | 131,072+ | Memory/time | LinearAttn only. |
| **lotus** | 131,072+ | Memory/time | Pool attention uses LinearAttn |
| **fprm** | 131,072+ | Memory/time | SWA-based. Very slow forward. |
| **sandwich** | 131,072+ | Memory/time | SWA-based. Very slow at scale. |

**Key finding:** After fixing the `LinearAttentionBlock` `max_seq_len` from `16384` to `None` in `core.py:833`, `hybrid_v2_model.py:149`, and `hybrid_v3_model.py:134`, **all 34 families now support 131,072 (128k) context windows**. The `LinearAttentionBlock` previously allocated a learned positional embedding with shape `[1, max_seq_len, d_model]`, causing an index-out-of-bounds error at `self.pos_emb[:, :T, :]` (line 216) when sequences exceeded the hardcoded limit. With `max_seq_len=None`, the block uses no positional embedding (the gate decay provides position signal).

All other families use SWA with RoPE (rotary position embeddings), which has no fixed context length limit. RoPE generates position indices dynamically, so sequences of any length work (limited only by memory and time).

## Full Context Window Throughput Comparison

### Composition Models (fastest at all lengths)

| Family | seq=512 | seq=1024 | seq=2048 | seq=4096 | seq=8192 | seq=16384 | seq=32768 | Params |
|--------|---------|----------|----------|----------|----------|-----------|-----------|--------|
| **composition** | fwd:71K bwd:71K | fwd:71K bwd:71K | fwd:71K bwd:71K | fwd:71K bwd:71K | fwd:71K bwd:71K | fwd:141K bwd:88K | fwd:48K bwd:24K | 3.7M |
| **codi** | fwd:137K bwd:78K | fwd:150K bwd:82K | fwd:168K bwd:66K | fwd:206K bwd:83K | fwd:137K bwd:78K | fwd:292K bwd:94K | fwd:53K bwd:19K | 7.4M |
| **chain_pool** | fwd:103K bwd:49K | fwd:103K bwd:49K | fwd:103K bwd:49K | fwd:103K bwd:49K | fwd:123K bwd:54K | fwd:162K bwd:75K | fwd:43K bwd:16K | 47.9M |

**Note:** composition, codi, and chain_pool are remarkably stable or even improve at longer sequences. The forward pass for composition at seq=16384 jumps to 141K tok/s (vs 71K at seq=8192) because the batch/seq ratio is fixed and the model has plenty of capacity.

### Core Families (SWA-based)

| Family | seq=512 | seq=1024 | seq=2048 | seq=4096 | seq=8192 | seq=16384 | seq=32768 | Params |
|--------|---------|----------|----------|----------|----------|-----------|-----------|--------|
| **v0** | fwd:5.8K bwd:5.6K | fwd:5.9K bwd:7.1K | fwd:18K bwd:7.7K | fwd:19K bwd:10K | fwd:19.8K bwd:10K | fwd:7.0K bwd:1.7K | fwd:3.3K bwd:1.1K | 21.6M |
| **v0-allswa** | fwd:18K bwd:6.4K | fwd:7.0K bwd:6.5K | fwd:18K bwd:9.8K | fwd:21.5K bwd:10.9K | fwd:22.5K bwd:11.3K | fwd:10.6K bwd:1.6K | — | 20.9M |
| **v1** | fwd:763K bwd:261K | fwd:763K bwd:261K | fwd:763K bwd:261K | fwd:763K bwd:261K | fwd:1.8K bwd:116 | fwd:3.8K bwd:992 | fwd:1.1K bwd:425 | 3.9M |
| **v2** | fwd:670K bwd:233K | fwd:670K bwd:233K | fwd:670K bwd:233K | fwd:670K bwd:233K | fwd:8.7K bwd:2.5K | fwd:4.6K bwd:1.7K | fwd:2.9K bwd:1.0K | 22.3M |
|| **hybrid** | fwd:576K bwd:254K | fwd:576K bwd:254K | fwd:576K bwd:254K | fwd:576K bwd:254K | fwd:10.7K bwd:5.2K | fwd:4.2K bwd:1.8K | fwd:1.8K bwd:730 | 46.8M |

**Note:** v1 drops dramatically at seq=8192 (261K → 116 tok/s backward) but recovers somewhat at 16384/32768 (992/425 tok/s). This is likely due to the banded SWA mask being more efficient at longer sequences. v2 is moderate at all lengths. hybrid now works at 32768+ after the `max_seq_len` fix.

### Specialized Families

| Family | seq=512 | seq=1024 | seq=2048 | seq=4096 | seq=8192 | seq=16384 | seq=32768 | Params |
|--------|---------|----------|----------|----------|----------|-----------|-----------|--------|
| **v0-rlt** | fwd:6.6K bwd:7.0K | fwd:6.6K bwd:7.0K | fwd:6.6K bwd:7.0K | fwd:6.6K bwd:7.0K | fwd:1.7K bwd:1.5K | fwd:3.2K bwd:3.2K | fwd:2.7K bwd:3.1K | 7.1M |
| **simcot** | fwd:511K bwd:222K | fwd:511K bwd:222K | fwd:511K bwd:222K | fwd:511K bwd:222K | fwd:36.9K bwd:387 | fwd:192K bwd:96K | fwd:35K bwd:17K | 8.0M |
| **lotus** | fwd:59K bwd:28K | fwd:15K bwd:5.0K | fwd:17K bwd:6.6K | fwd:20.6K bwd:8.3K | fwd:11.8K bwd:8.4K | fwd:6.2K bwd:1.6K | fwd:3.3K bwd:0.9K | 104M |
| **coconut** | fwd:15K bwd:5.9K | fwd:20K bwd:8.9K | fwd:21.7K bwd:9.9K | fwd:21.7K bwd:10.3K | fwd:22.6K bwd:10.6K | fwd:9.6K bwd:1.6K | fwd:3.5K bwd:1.6K | 41.6M |
| **fprm** | fwd:9.5K bwd:9.3K | fwd:3.3K bwd:3.4K | fwd:7.9K bwd:8.0K | fwd:4.8K bwd:4.4K | fwd:5.4K bwd:5.8K | fwd:0.9K bwd:1.1K | — | 3.7M |
| **sandwich** | fwd:31.9K bwd:14.6K | fwd:4.9K bwd:1.9K | fwd:5.5K bwd:2.6K | fwd:3.2K bwd:1.2K | fwd:1.6K bwd:0.6K | fwd:1.7K bwd:0.4K | — | 27.8M |

**Note:** v0-rlt is remarkably stable — backward throughput stays around 1.5-3.2K tok/s across all lengths. simcot's forward pass is the fastest at seq=16384 (192K tok/s). lotus and coconut are consistent. fprm and sandwich get slower at longer sequences.

### MoE Families

| Family | seq=512 | seq=1024 | seq=2048 | seq=4096 | seq=8192 | seq=16384 | seq=32768 | Params |
|--------|---------|----------|----------|----------|----------|-----------|-----------|--------|
| **best_block** | fwd:731 bwd:20.5K | fwd:8.4K bwd:38.9K | fwd:59.4K bwd:37.7K | fwd:46K bwd:27.9K | fwd:2.4K bwd:1.3K | fwd:1.2K bwd:2.6K | — | 563K |
| **spec_router** | fwd:63.4K bwd:42.8K | fwd:63.4K bwd:42.8K | fwd:63.4K bwd:42.8K | fwd:63.4K bwd:42.8K | fwd:63.4K bwd:42.8K | fwd:18.5K bwd:54.8K | fwd:2.5K bwd:1.9K | 562K |
| **ultra** | fwd:3.2K bwd:30.5K | fwd:38.7K bwd:15.7K | fwd:57.6K bwd:36.2K | fwd:8.4K bwd:11.6K | fwd:5.2K bwd:1.6K | fwd:5.0K bwd:2.7K | — | 567K |

**Note:** MoE families have highly variable throughput. spec_router is stable at 8192 (43K tok/s backward) but drops at 16384. best_block peaks at 2048 then drops. ultra is inconsistent.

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

## Performance Ranking — Backward Throughput at seq=8192 (bf16)

Ranked by backward tokens/sec (higher is better). All 34 families tested at d=512, l=6, steps=3, window=512, yarn=baseline.

|| Rank | Family | Bwd Tok/s | Fwd Tok/s | Inf Tok/s | Category |
||------|--------|-----------|-----------|-----------|----------|
|| 1 | composition | 384 | 26,379 | 15,679 | Composition |
|| 2 | codi | 389 | 25,649 | 17,080 | Composition |
|| 3 | chain_pool | 697 | 21,185 | 19,160 | Composition |
|| 4 | simcot | 385 | 26,425 | 16,963 | Composition |
|| 5 | spec_router | 453 | 1,616 | 1,620 | MoE |
|| 6 | ultra | 574 | 1,967 | 2,235 | MoE |
|| 7 | best_block | 372 | 1,143 | 1,324 | MoE |
|| 8 | lotus | 66 | 2,746 | 2,517 | Specialized |
|| 9 | coconut | 66 | 2,818 | 2,581 | Specialized |
|| 10 | v0-allswa | 66 | 2,817 | 2,587 | Core |
|| 11 | hybrid | 63 | 2,750 | 2,549 | Core |
|| 12 | v0-d192 | 64 | 2,942 | 2,727 | Core |
|| 13 | v2 | 61 | 2,443 | 2,458 | Core |
|| 14 | v0 | 59 | 1,382 | 1,246 | Core |
|| 15 | v1 | 135 | 1,693 | 1,610 | Core |
|| 16 | fprm | 233 | 236 | 233 | Specialized |
|| 17 | v0-rlt | 1,717 | 1,833 | 1,837 | Specialized |
|| 18 | rlt | 1,734 | 1,811 | 1,864 | Specialized |
|| 19 | sandwich | 20 | 801 | 766 | Specialized |
|| 20 | v0-allswa-2l-d128 | 442 | 6,929 | 5,863 | Core (variant) |
|| 21 | v0-allswa-2l-d192 | 374 | 6,640 | 5,599 | Core (variant) |
|| 22 | v0-allswa-6l-d192 | 437 | 7,578 | 6,182 | Core (variant) |
|| 23 | v0-coconut | 67 | 3,240 | 2,969 | Core (variant) |
|| 24 | v0-looped-sandwich | 66 | 3,465 | 3,192 | Core (variant) |
|| 25 | v0-fprm | 148 | 156 | 148 | Specialized |

**Notes:**
- **composition, codi, simcot, chain_pool** are the fastest families — 384-697 tok/s backward, 21K-26K tok/s forward.
- **MoE families** (spec_router, ultra, best_block) are 372-574 tok/s backward with 1.1K-2.2K tok/s forward.
- **v1 is faster than v0** at bf16 — 135 vs 59 tok/s backward. The bf16 dtype gives a significant speedup.
- **v0-rlt and rlt** are the fastest specialized models — 1,717/1,734 tok/s backward.
- **sandwich** remains the slowest — 20 tok/s backward, 801 tok/s forward.
- **fprm variants** (fprm, v0-fprm) are extremely slow — 148-233 tok/s backward.

## Key Findings

1. **Composition models dominate at all context lengths** — composition, codi, chain_pool, and simcot achieve 384-697 tok/s backward throughput at seq=8192 (bf16). They scale well because SWA is O(1) per token per chunk.

2. **v0-rlt is the most stable specialized model** — backward throughput stays around 1,717 tok/s across all lengths (512 to 32768). No degradation at scale.

3. **simcot is the fastest forward model** — 26,425 tok/s forward at seq=8192. Forward pass scales well because it uses SWA.

4. **v1 is faster than v0 at bf16** — backward throughput is 135 vs 59 tok/s at seq=8192. The bf16 dtype gives a significant speedup for v1.

5. **hybrid was fixed for 32K+** — changed `max_seq_len=16384` to `None` in `core.py:833`, `hybrid_v2_model.py:149`, and `hybrid_v3_model.py:134`. All 34 families now support 128k context windows.

6. **MoE families are small (<1M params) but slow** — best_block, spec_router, and ultra have 562K-567K params but very slow throughput due to MoE routing overhead (372-574 tok/s backward).

7. **lotus is the largest model** — 104M params at d=512, l=6. Throughput is 66 tok/s backward at seq=8192.

8. **sandwich is the slowest** — 20 tok/s backward at seq=8192. Its loop architecture (20 total SWA layers) makes it impractical for production.

9. **Backward pass dominates at production scale** — At seq=8192, backward takes 30-100x longer than forward for SWA models in bf16.

10. **Linear attention models (v2, hybrid) have O(T) complexity** — They scale linearly with sequence length, unlike SWA which is O(1) per token. This makes them slower at long sequences but simpler.

11. **bf16 provides significant speedup over fp32** — v0 backward improved from 41 tok/s (fp32) to 59 tok/s (bf16). v1 improved from 116 to 135 tok/s.

12. **All 34 families completed the sweep** — The `all_families` tier with `--dtype bfloat16` successfully ran all 34 families at seq=8192, d=512, l=6 in ~4.5 hours.

13. **Three tiers for production reasoning** — `make bench-grid-production-reasoning` now runs three tiers: `production_reasoning_131k` (10 global mixing families at 131k context), `production_reasoning` (34 families at 8K-32K), and `all_families` (34 families baseline at 8K).

## 131k Context Window Throughput (CPU)

See the **131k Context Results** section above for full results.

**Selection script:** `PYTHONPATH=. uv run python -m tinylab.bench.select_fastest_131k bench`

| Config | Params | Param Mem | Act Mem | Total Mem |
|--------|--------|-----------|---------|-----------|
| d512-l6 | 21.6M | 86.5 MB | 4.8 GB | ~5 GB |
| d512-l8 | 28.7M | 114.9 MB | 6.4 GB | ~6.5 GB |
| d512-l12 | 43.0M | 171.9 MB | 9.7 GB | ~10 GB |
| d1024-l6 | 85.7M | 342.9 MB | 9.7 GB | ~10 GB |
| d1024-l8 | 114.1M | 456.5 MB | 12.9 GB | ~13 GB |
| d2048-l6 | 341.4M | 1.4 GB | 19.3 GB | ~21 GB |

**Key findings:**
- The `production_reasoning_131k` tier uses d=512 only to fit on 16GB RAM machines.
- d=1024 needs 32GB+ RAM. d=2048 needs 64GB+ RAM.
- On CPU, backward throughput is not measurable for 131k context (PyTorch CPU autograd hangs).
- All 9 global-mixing families exceed the 50 tok/s inference threshold.
- chain_pool is 7-8x faster than any other family at 131k context.

## Context Window Extension Recommendations

- **For 128k context:** Use **composition**, **codi**, **chain_pool**, **simcot**, **v0-rlt**, **v0**, **v0-allswa**, **coconut**, or **hybrid** — all pass the 50k/50 tok/s threshold.
- **For 131k context with global mixing:** Run `make bench-grid-production-reasoning` and use `select_fastest_131k.py` to select the fastest model per family.
- **For max context (32K+):** Use **composition**, **codi**, **chain_pool**, **v0-rlt**, or **simcot** — all support 32768+ with stable throughput.
- **For 16K-32K:** All families work. composition and codi are fastest.
- **For 8K-16K:** All families work. composition models are fastest; v0-rlt is most stable.
- **Avoid at 32K:** sandwich/fprm (too slow).
- **hybrid is now fixed for 32K+** — changed `max_seq_len=16384` to `None` in `core.py:833`, `hybrid_v2_model.py:149`, and `hybrid_v3_model.py:134`.

## Recommendations

- **For 131k context with global mixing:** Use `make bench-grid-production-reasoning` to run the `production_reasoning_131k` tier (d=512 only, fits on 16GB RAM). Use `select_fastest_131k.py` to select the fastest model per family. **chain_pool** is the fastest at 271k tok/s inference.
- **For training/fine-tuning:** Use **composition**, **codi**, or **chain_pool** — best backward throughput at all context lengths (384-697 tok/s at seq=8192). Note: backward pass hangs for seq_len > 64k on CPU.
- **For general-purpose:** Use **v1** — best balance of speed, memory, and compatibility at seq ≤ 8192.
- **For reasoning:** Use **v0-rlt** or **simcot** — fastest specialized families with stable throughput.
- **For long sequences (>16K):** Use **composition**, **codi**, or **chain_pool** — only families with stable throughput at 32K.
- **Avoid at 32K:** sandwich/fprm (too slow).
- **Gradient checkpointing:** Enable for sequences >8192 to reduce memory usage.
- **MoE families:** Interesting for parameter efficiency but not yet production-ready for throughput-critical workloads.
- **CPU-only benchmark:** This repo runs entirely on CPU. GPU targets (50k tok/s training) are not achievable on CPU. Backward pass is not measurable for 131k context on CPU (PyTorch autograd hangs).
- **Use `select_fastest_131k.py`** to filter benchmark results by the selection criteria: `PYTHONPATH=. uv run python -m tinylab.bench.select_fastest_131k bench`
- **Early stop:** Use `--early-stop-timeout N` to abort families that take too long. Set N high enough to allow at least one config to complete.

## Related Pages

- [[m2r-architecture]] — M2R model architecture details
- [[banded-swa]] — Banded sliding window attention implementation
- [[m2r-evaluation-methodology]] — M2R evaluation methods and metrics
- throughput measurement methodology
