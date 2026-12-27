---
title: HorizonKV (HKV) — Adaptive Tiered KV Cache Offloading for Constant-Memory Long-Context Inference
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [kv-cache, offloading, nvme, tiered-memory, mlx, apple-silicon, qwen4, deepseek-mla, moe, long-context, zig, aes-gcm, quest, arkvale, shadowkv, oasiskv, flexgen]
sources: [raw/articles/horizon-kv-tiered-offloading-2026.md]
confidence: medium
related: [extreme-kv-compression-gqa-tcq, fold-kv, flat-inference-monoid-fold, folded-kv-v2, multipole-bins, banded-swa, selective-attention]
---

# HorizonKV (HKV) — Adaptive Tiered KV Cache Offloading

**Author:** Ash Hart. Released **26 December 2026**, MIT-licensed. Repo: https://github.com/ashhart/HKV

Zero-retraining, drop-in KV-cache system: bounded **O(1) active GPU KV working set (10–56 MiB)** + near-constant host RAM, with cold int8 KV blocks paged to NVMe and selective recall maintaining exact or near-exact attention fidelity. Attaches to frozen pretrained Transformers, Sparse MoEs, hybrid QSA/Gated-DeltaNet models, Delta-Softmax reasoning caches, and MLA.

**Confidence: MEDIUM** — public MIT repo with bundled `verify_receipts.py` + JSON receipts under `reports/`, community PRs, adversarial audits, and *self-corrected* headline figures (early 10 MiB claims refined upward to ~51 MiB after independent verification). Self-correcting under audit is a strong credibility signal. Numbers remain author receipts until locally re-run.

## The Problem

Standard KV cache scales as O(L × H_kv × D × T × b). At T = 10⁶ this exceeds tens of GiB even for 4-bit models — saturating unified memory on Apple Silicon or HBM on discrete GPUs, constraining batch size and concurrency.

## Architecture: Three Storage Tiers

Controlled by `tier_policy` (`nvme`, `ram_first`, `auto`):

1. **Hot** — GPU-resident working set: fixed budget of recent tokens + dynamically selected blocks
2. **Warm** — optional host RAM for index/intermediate pages under explicit budget; cold pages spill lazily
3. **Cold** — NVMe, 4 KiB-aligned **int8 blocks** (typically B=16 tokens), written with OS page-cache bypass (`F_NOCACHE` macOS, `posix_fadvise(POSIX_FADV_DONTNEED)` / `O_DIRECT` Linux)

Sessions resume from NVMe **without full re-prefill** (cold session open ~17 ms; TTFT ~556 ms vs tens of minutes of re-prefill).

## Core Mechanisms

- **DC-Box / QBox block selection:** Dual-Channel Exact Min-Max plus Midpoint Box Bound pruning. Per page: exact start/end bounds + midpoint-centered box; query scoring evaluates an upper-bound union of min-max and midpoint channels → aggressive pruning with **certified zero upper-bound violations** in tested configs.
- **MLA Level-2 Super-Boxes** (`.mla.sbox`, `sbox_size=8`) with per-head rank interleaving and coalesced parallel reads.
- **Qwen4 path:** native sparse indexer + NVMe tier. Pure GQA and MLA use DC-Box/Super-Box.
- **Layer-wise zero-drift Flash-style prefill** — peak GPU occupancy near single-layer footprint.
- **Staggered double-buffered async NVMe prefetch** — overlaps I/O + decryption with GPU compute; p99 refresh stalls reported ~83 ms → ~15.6 ms at 1M tokens.
- **Optional per-session AES-256-GCM AEAD** on cold blocks + manifests, HKDF-derived keys, instant crypto-shredding on close.
- **Pure-Zig native core** — multi-threaded SIMD box scoring, AES, POSIX/Windows I/O; no OpenSSL dependency. Zig 0.17+ auto-compiled on first use.
- **Quantization:** primarily int8 with IEEE-754 fp16 scales; optional certified exact INT8 decode (float64 interval screening + fp16 reranking). Hybrid models preserve recurrent state (GatedDeltaNet/SSM) across checkpoints. Atomic generation-isolated checkpoints + private delta files for safe concurrent sessions.

## Supported Backends and Models

Adapters: Apple Silicon **MLX (primary)**, PyTorch/CUDA, ROCm, Windows, vLLM KVConnector. Families: dense GQA (Llama, Qwen2/3, Mistral, Phi-3, Cohere, OLMo2), hybrid Qwen3.5/Qwen3-Next and **Qwen4-35B-A3B** (linear + QSAIndexer MoE), pure full-attention Sparse MoE (Qwen3-MoE), MLA (DeepSeek-V2/V3, Kimi-K2). Sliding-window, soft-capping, and unknown block layouts are **rejected cleanly**. Install: `pip install git+https://github.com/ashhart/HKV.git`.

## Representative Receipts (author-reported, Dec 2026)

**Apple M5 Max (128 GB), Qwen4-35B-A3B-4bit @ 1,048,576 tokens:**
- Full-attention GPU KV: 25 GiB → **~10–51 MiB** (refined to ~51 MiB after early 10 MiB claims)
- Peak GPU memory: ~57.6 GiB → **~31 GiB**
- Decode 36–83 tok/s (refresh interval + async prefetch dependent); prefill 276–639 tok/s
- **8/8 needle recall at depths 5–95%**; multi-hop facts 674K tokens apart; competitive KL/PPL vs full KV
- NVMe footprint O(T): ~10.7 GiB at 1M tokens

**Other models:** Qwen3-30B-A3B @256K — 580× KV reduction, 100% 128K recall. DeepSeek MLA — peak GPU ~51 GiB → ~8.5 GiB, 2200× KV reduction. Llama-3.1-8B LongBench exceeded full-KV baselines in early reports; 95% fact recall @64K vs **0% for H2O and PyramidKV** under identical budgets.

## Limitations (stated by the source)

- Memory is **relocated, not eliminated** — cold storage linear on disk
- Compute not strictly O(1) — index scans / Super-Box traversals grow with context (Level-2 structures + async prefetch mitigate)
- Extreme lengths: prefill slowdowns, occasional p99 refresh spikes
- Accuracy depends on native indexer or DC-Box identifying salient blocks; **disabling the disk tier collapses recall** on some tasks to pure-eviction levels
- Early headline figures (10 MiB) refined upward after independent verification and code audits
- Rapid iteration (v0.2–v0.5.x within 48 hours); re-fetch repo HEAD before relying on any summary

## Prior Art Catalogued

| System | Idea | Link |
|--------|------|------|
| **Quest** (Tang et al., ICML 2024) | query-aware page selection via min/max key metadata | arXiv:2406.10774 |
| **ArkVale** (Chen et al., NeurIPS 2024) | recallable page eviction, bounding-volume digests, async CPU backup | arXiv:2405.17433 |
| **OasisKV** (Xiao et al., 2026) | lookahead sparse prefetch from lower tiers via speculative decoding | arXiv:2608.08097; impl: github.com/zellige-ai/basinkv |
| **ShadowKV** (Sun et al., ICML 2025) | low-rank key cache on GPU + value offload, sparse reconstruction | arXiv:2410.21465 |
| **FlexGen** (Sheng et al., 2023) | hierarchical GPU/CPU/disk placement for throughput | arXiv:2303.06865 |
| **H2O** (Zhang et al., NeurIPS 2023) | heavy-hitter oracle eviction | arXiv:2306.14048 |
| PyramidKV/PyramidInfer | layer-wise budget allocation | — |
| Others | StreamingLLM, SnapKV, InfLLM, InfiniGen, PQCache, LMCache, oMLX; low-rank (Palu, EigenAttention); 2-bit (KIVI, KVQuant); offloaders (ZeRO-Offload, DirectKV NVLink-C2C) | — |

**Distinguishing combination:** cold int8 NVMe with cache-bypass I/O + dual-channel exact box bounds with certified pruning + staggered async prefetch + optional AEAD + drop-in MLX/multi-backend adapters, no mandatory calibration or weight updates.

## Implementation Directions (from source)

1. Clone repo; run bundled `verify_receipts.py` + model-specific JSON receipts under `reports/`
2. Port Zig native I/O + box-scoring kernels to more platforms (Windows `O_BINARY`, pure CUDA graphs, ROCm)
3. Integrate L4 tier + DC-Box/Super-Box index into custom engines (Assure's planned CUDA/Linux `O_DIRECT` path with salience, diff-update, fail-closed verification — noted by @BJeremijenko)
4. Combine with speculative decoding (OasisKV-style lookahead) or hybrid low-rank + page offload (ShadowKV-style)
5. Tighter certified bounds, adaptive block sizes, learned page digests — preserving zero-retraining + constant-host-RAM invariants
6. Benchmark RULER, LongBench, multi-hop needle, sustained multi-session; record exact SSD byte counters and phys_footprint

## tinylab Relevance Assessment

### Very high — runs on the user's own model and platform class

The headline receipt is **Qwen4-35B-A3B on Apple Silicon MLX** — the exact model family tinylab's local llama-server runs (README: Qwen4-35B-A3B-GGUF, M4 Max 48G, 128K ctx, q8_0 KV). Concrete hooks:

1. **1M context on a 48 GB M4 Max:** the M5 Max 128 GB receipt shows peak GPU 57.6 → ~31 GiB at 1M tokens; the active-set design (10–56 MiB GPU KV + NVMe cold tier) is precisely what a 48 GB unified-memory box needs to go beyond 128K ctx. Current llama-server config caps at `--ctx-size 131072`; HKV's target regime is 8× that.
2. **Qwen4 native path:** HKV explicitly supports Qwen4-35B-A3B's linear + QSAIndexer MoE layout — no approximation needed.
3. **Composes with the quantization line:** [[extreme-kv-compression-gqa-tcq]] reduces bits (TCQ ~3.25 bpv); HKV relocates bytes (int8 NVMe + O(1) active set). Multiply the two: TCQ-quantized cold blocks would shrink the O(T) NVMe footprint further.
4. **Composes with folding:** [[flat-inference-monoid-fold]] / [[fold-kv]] shrink the *logical* cache (monoid bins); HKV shrinks the *physical* residency (tiers). Fold first, then page what remains.
5. **[[folded-kv-v2]] / [[multipole-bins]] synergy:** HKV's DC-Box certified bounds are a retrieval-acceleration layer over exactly the kind of binned summaries tinylab's folded-KV work produces.
6. **Validation path is bundled:** `verify_receipts.py` + JSON receipts make this one of the most directly checkable ingests — run it on M4 Max hardware before believing any number.

### Validation Recommendations

1. Clone HKV; run `verify_receipts.py` on the M4 Max; confirm the refined ~51 MiB active-set figure and decode tok/s range
2. Measure Qwen4-35B-A3B at 256K–1M ctx under HKV vs current llama-server q8_0 config: VRAM/unified-memory residency, TTFT, decode tok/s, needle recall
3. Compare recall at 64K+ against H2O/PyramidKV-style eviction under identical budgets (source claims 95% vs 0%)
4. Test the no-disk-tier degradation case to map the recall cliff
5. If adopting: evaluate the AEAD crypto-shred path for session privacy, and the Zig core's macOS I/O behavior under sustained multi-session load

### Caveats

- All performance numbers are author receipts (Dec 2026); repo iterated v0.2→v0.5.x within 48 hours — figures may be stale against HEAD
- The early 10 MiB headline was wrong and corrected upward; treat any single number as provisional until `verify_receipts.py` is run locally
- MLX adapter is primary; the llama.cpp/GGUF path used by tinylab's current server is NOT listed — integration would go through the PyTorch/CUDA or vLLM KVConnector adapters, or a port

## Cross-References

- [[extreme-kv-compression-gqa-tcq]] — complementary: quantization (bits) vs offloading (residency); composable
- [[fold-kv]] — monoid KV folding entity page
- [[flat-inference-monoid-fold]] — logical cache shrinkage (folding) vs physical (tiering)
- [[folded-kv-v2]] — binned KV summaries; DC-Box could accelerate retrieval over them
- [[multipole-bins]] — cumulant summary algebra underlying bin designs
- [[banded-swa]] — tinylab window mechanism (HKV rejects sliding-window layouts cleanly — check interaction)
- [[selective-attention]] — attention-side sparsity alternative

## References

1. HorizonKV repo — https://github.com/ashhart/HKV (MIT, Ash Hart, 26 Dec 2026)
2. Quest — https://arxiv.org/abs/2406.10774
3. ArkVale — https://arxiv.org/abs/2405.17433
4. OasisKV — https://arxiv.org/abs/2608.08097 — https://github.com/zellige-ai/basinkv
5. ShadowKV — https://arxiv.org/abs/2410.21465
6. FlexGen — https://arxiv.org/abs/2303.06865
7. H2O — https://arxiv.org/abs/2306.14048
8. KIVI — https://arxiv.org/abs/2402.02750 · KVQuant — https://arxiv.org/abs/2401.18079