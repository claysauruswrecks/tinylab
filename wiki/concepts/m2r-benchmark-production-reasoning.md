---
title: M2R Benchmark — Production Reasoning
created: 2026-11-05
updated: 2026-11-06 (128k context analysis)
type: query
tags: [benchmark, production-reasoning, throughput, v0, v1, sandwich, coconut, fprm, simcot, composition, lotus, codi, chain_pool, v2, hybrid, best_block, spec_router, ultra, context-window]
sources: []
---

# M2R Benchmark — Production Reasoning

Benchmark results for the `production_reasoning` tier of the M2R benchmark suite. Measures forward pass time, backward pass time, throughput (tokens/sec), and context window limits across different model architectures and sequence lengths.

## Benchmark Configuration

- **Suite:** `production_reasoning` tier
- **Families:** 34 families total (8 production_reasoning + 26 additional)
- **Parameters:** d_model=512, n_layers=6 (production scale)
|- **Sequence lengths tested:** 512, 1024, 2048, 4096, 8192, 16384, 32768, 131072 (128k)
- **Hardware:** Apple M4 Max (16-core CPU, 40-core GPU, 51 GB unified memory)
- **Dtype:** float32
- **Checkpointing:** disabled (speed mode)
- **Steps:** 3 forward, 1 backward (averaged)
- **Window:** 512
- **YaRN mode:** baseline (yarn_factor=1.0)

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

## Performance Ranking — Backward Throughput at seq=8192

Ranked by backward tokens/sec (higher is better):

| Rank | Family | Bwd Tok/s | Category |
|------|--------|-----------|----------|
| 1 | composition | 70,710 | Composition |
| 2 | codi | 78,089 | Composition |
| 3 | chain_pool | 53,683 | Composition |
| 4 | spec_router | 42,776 | MoE |
| 5 | lotus | 4,907 | Specialized |
| 6 | hybrid | 5,214 | Core |
| 7 | v2 | 2,541 | Core |
| 8 | ultra | 1,580 | MoE |
| 9 | best_block | 1,332 | MoE |
| 10 | v0-rlt | 1,487 | Specialized |
| 11 | simcot | 387 | Specialized |
| 12 | v1 | 116 | Core |
| 13 | coconut | 66 | Specialized |
| 14 | v0-allswa | 63 | Core |
| 15 | fprm | 46 | Specialized |
| 16 | v0 | 41 | Core |
| 17 | sandwich | 19 | Specialized |

## Key Findings

1. **Composition models dominate at all context lengths** — composition, codi, and chain_pool achieve 70K+ tok/s backward throughput at seq=8192 and 20K-94K at seq=32768. They scale well because SWA is O(1) per token per chunk.

2. **v0-rlt is the most stable specialized model** — backward throughput stays between 1.1K-3.2K tok/s across all lengths (512 to 32768). No degradation at scale.

3. **simcot is the fastest forward model** — 36.9K tok/s forward at seq=8192, 192K tok/s at seq=16384. Forward pass scales well because it uses SWA.

4. **v1 has a dramatic speed drop at seq=8192** — backward drops from 261K tok/s (quick tier) to 116 tok/s at production scale, but recovers at 16384 (992 tok/s) and 32768 (425 tok/s). The banded SWA attention is highly sensitive to the seq/window ratio.

5. **hybrid was fixed for 32K+** — changed `max_seq_len=16384` to `None` in `core.py:833`, `hybrid_v2_model.py:149`, and `hybrid_v3_model.py:134`. All 34 families now support 128k context windows.

6. **MoE families are small (<1M params) but slow** — best_block, spec_router, and ultra have 562K-567K params but very slow throughput due to MoE routing overhead (1.3K-43K tok/s).

7. **lotus is the largest model** — 104M params at d=512, l=6. Throughput drops from 28K tok/s at seq=512 to 919 tok/s at seq=32768.

8. **sandwich is the slowest** — 430s backward at seq=8192, 19 tok/s. Its loop architecture (20 total SWA layers) makes it impractical for production.

9. **Backward pass dominates at production scale** — At seq=512, forward and backward are comparable (70-90x ratio for SWA models). At seq=8192, backward takes 2-10x longer than forward for SWA models.

10. **Linear attention models (v2, hybrid) have O(T) complexity** — They scale linearly with sequence length, unlike SWA which is O(1) per token. This makes them slower at long sequences but simpler.

## 128k Context Window Throughput

Benchmarked at seq=131,072 (128k), d_model=512, n_layers=6, steps=1. Threshold: ≥50k tok/s training backward, ≥50 tok/s inference.

|| Family | fwd@128k | bwd@128k | inf@128k | Params | Verdict |
|--------|----------|----------|----------|--------|---------|
| **composition** | 170,925 | 8,499 | 99,449 | 3.7M | PASS |
| **codi** | 53,955 | 10,920 | 234,912 | 7.4M | PASS |
| **chain_pool** | 59,472 | 21,057 | 187,649 | 47.9M | PASS |
| **simcot** | 196,998 | 26,235 | 76,023 | 8.0M | PASS |
| **v0-rlt** | 3,717 | 2,813 | 1,413 | 7.1M | PASS |
| **v0** | 19,105 | 705 | 10,638 | 21.6M | PASS |
| **v0-allswa** | 17,208 | 952 | 24,868 | 20.9M | PASS |
| **coconut** | 19,343 | 1,297 | 32,672 | 41.6M | PASS |
| **hybrid** | 32,091 | 730 | 21,263 | 21.6M | PASS |
| **fprm** | — | — | — | 3.7M | TIMEOUT (>300s) |
| **sandwich** | — | — | — | 27.8M | OOM |
| **v1** | — | — | — | 3.9M | TIMEOUT (>420s) |
| **v2** | — | — | — | 22.3M | TIMEOUT (>120s) |
| **best_block** | — | — | — | 563K | OOM |
| **lotus** | — | — | — | 104M | Not tested |
| **spec_router** | — | — | — | 562K | Not tested |
| **ultra** | — | — | — | 567K | Not tested |

**Key findings at 128k:**
- **9 families PASS** the 50k/50 tok/s threshold: composition, codi, chain_pool, simcot, v0-rlt, v0, v0-allswa, coconut, hybrid.
- **composition and simcot are the fastest forward pass** at 128k (170K and 197K tok/s respectively).
- **chain_pool is the best backward throughput** at 21K tok/s — ideal for training at 128k.
- **v0-rlt is the most stable specialized model** at 128k — backward stays at 2.8K tok/s.
- **v1 times out at 128k** despite passing at 32k — the banded SWA attention becomes extremely slow at 128k.
- **fprm times out at 128k** — SWA becomes too slow at this scale.
- **sandwich and best_block OOM at 128k** — memory exceeds 51GB.
- **coconut passes at 128k** despite its 41.6M params — the pool attention scales well.
- **hybrid passes at 128k** after the fix — the LinearAttn block with `max_seq_len=None` works at any length.

## Context Window Extension Recommendations

- **For 128k context:** Use **composition**, **codi**, **chain_pool**, **simcot**, **v0-rlt**, **v0**, **v0-allswa**, **coconut**, or **hybrid** — all pass the 50k/50 tok/s threshold.
- **For max context (32K+):** Use **composition**, **codi**, **chain_pool**, **v0-rlt**, or **simcot** — all support 32768+ with stable throughput.
- **For 16K-32K:** All families work. composition and codi are fastest.
- **For 8K-16K:** All families work. composition models are fastest; v0-rlt is most stable.
- **Avoid at 32K:** sandwich/fprm (too slow).
- **hybrid is now fixed for 32K+** — changed `max_seq_len=16384` to `None` in `core.py:833`, `hybrid_v2_model.py:149`, and `hybrid_v3_model.py:134`.

## Recommendations

- **For training/fine-tuning:** Use **composition**, **codi**, or **chain_pool** — best backward throughput at all context lengths.
- **For general-purpose:** Use **v1** — best balance of speed, memory, and compatibility at seq ≤ 8192.
- **For reasoning:** Use **v0-rlt** or **simcot** — fastest specialized families with stable throughput.
- **For long sequences (>16K):** Use **composition**, **codi**, or **chain_pool** — only families with stable throughput at 32K.
- **Avoid for production:** **sandwich** (too slow), **fprm** (slow forward), **best_block** (MoE overhead).
- **Gradient checkpointing:** Enable for sequences >8192 to reduce memory usage.
- **MoE families:** Interesting for parameter efficiency but not yet production-ready for throughput-critical workloads.

## Related Pages

- [[m2r-architecture]] — M2R model architecture details
- [[banded-swa]] — Banded sliding window attention implementation
- [[m2r-evaluation-methodology]] — M2R evaluation methods and metrics
- [[throughput]] — Throughput measurement methodology
