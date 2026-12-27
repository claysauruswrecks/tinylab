---
source_url: https://github.com/ashhart/HKV
ingested: 2026-12-27
sha256: 305e278ac82d0c44583a04e5e84f5be8a26a6f030aac0664caefe59f9701c547
note: HorizonKV (HKV) by Ash Hart, released 26 Dec 2026; MIT-licensed tiered KV offloading system
---

**HorizonKV (HKV): Adaptive Tiered KV Cache Offloading for Constant-Memory Long-Context Inference**

HorizonKV is an MIT-licensed, zero-retraining KV cache system released on 26 December 2026 by Ash Hart (https://github.com/ashhart/HKV). It attaches to frozen pretrained Transformers, Sparse MoEs, hybrid QSA/Gated-DeltaNet models, Delta-Softmax reasoning caches, and Multi-Head Latent Attention (MLA) architectures. It enforces a bounded \(O(1)\) active GPU KV working set (typically 10–56 MiB) and near-constant host RAM for cold storage by paging quantized int8 KV blocks to NVMe while maintaining exact or near-exact attention fidelity through selective recall. Cold blocks are written with OS page-cache bypass (`F_NOCACHE` on macOS, `posix_fadvise(POSIX_FADV_DONTNEED)` or `O_DIRECT` on Linux). Sessions resume from NVMe without full re-prefill.

The system targets the KV cache memory wall. In standard attention, KV cache scales as \(O(L \times H_{kv} \times D \times T \times b)\), where \(L\) is layers, \(H_{kv}\) is KV heads, \(D\) is head dimension, \(T\) is sequence length, and \(b\) is bytes per element. At \(T = 10^6\) this routinely exceeds tens of GiB even for 4-bit models, saturating unified memory on Apple Silicon or HBM on discrete GPUs and constraining batch size and concurrency.

### Core Mechanisms

HorizonKV maintains three storage tiers controlled by `tier_policy` (`nvme`, `ram_first`, or `auto`):

- Hot working set resident on GPU (fixed budget of recent tokens plus dynamically selected blocks).
- Optional host RAM for index or intermediate pages, subject to an explicit budget; cold pages spill lazily.
- Persistent cold storage on NVMe as 4 KiB-aligned int8 blocks (typically \(B=16\) tokens).

Block selection uses Dual-Channel Exact Min-Max plus Midpoint Box Bound (DC-Box / QBox) pruning. For each page the system stores exact start/end bounds and a midpoint-centered box; query scoring evaluates an upper-bound union of the min-max channel and midpoint channel, enabling aggressive pruning with certified zero upper-bound violations in tested configurations. MLA variants employ Level-2 Super-Boxes (`.mla.sbox`, `sbox_size=8`) with per-head rank interleaving and coalesced parallel reads. Qwen4 leverages its native sparse indexer plus the NVMe tier; pure GQA and MLA models rely on the DC-Box / Super-Box path.

Prefill is performed layer-wise with zero-drift Flash-style kernels so peak GPU occupancy remains near the single-layer footprint. Decode employs staggered double-buffered asynchronous NVMe prefetch that overlaps I/O and decryption with GPU compute, reducing p99 refresh stalls (reported reductions from ~83 ms to ~15.6 ms at 1 M tokens). Optional per-session AES-256-GCM AEAD encrypts cold blocks and manifests with HKDF-derived keys and instant crypto-shredding on close. A pure-Zig native core supplies multi-threaded SIMD box scoring, AES, and POSIX/Windows I/O with no external OpenSSL dependency.

Quantization is primarily int8 with IEEE-754 fp16 scales; optional certified exact INT8 decode paths use float64 interval screening plus fp16 reranking. Hybrid models preserve recurrent state (GatedDeltaNet/SSM) across checkpoints. Atomic generation-isolated checkpoints and private delta files enable safe concurrent sessions.

### Supported Backends and Models

Adapters exist for Apple Silicon MLX (primary), PyTorch/CUDA, ROCm, Windows, and a vLLM KVConnector. Supported families include dense GQA (Llama, Qwen2/3, Mistral, Phi-3, Cohere, OLMo2), hybrid Qwen3.5/Qwen3-Next and Qwen4-35B-A3B (linear + QSAIndexer MoE), pure full-attention Sparse MoE (Qwen3-MoE), and MLA (DeepSeek-V2/V3, Kimi-K2). Sliding-window, soft-capping, and unknown block layouts are rejected cleanly. Installation is `pip install git+https://github.com/ashhart/HKV.git`; Zig 0.17+ is auto-compiled on first use.

### Representative Performance (Author Receipts, December 2026)

On Apple M5 Max (128 GB unified memory), Qwen4-35B-A3B-4bit at 1 048 576 tokens:

- Full-attention GPU KV reduced from 25 GiB to ~10–51 MiB (later receipts refined the active set to ~51 MiB after early 10 MiB claims).
- Peak GPU memory reduced from ~57.6 GiB to ~31 GiB.
- Decode speeds of 36–83 tok/s (depending on refresh interval and async prefetch); prefill 276–639 tok/s.
- 8/8 needle recall at depths 5–95 %, multi-hop facts 674 K tokens apart, and competitive KL/PPL versus full KV.
- Cold session open ~17 ms; time-to-first-token ~556 ms versus tens of minutes of re-prefill.

Comparable reductions appear on pure full-attention Qwen3-30B-A3B at 256 K (580× KV reduction, 100 % 128 K recall) and DeepSeek MLA (peak GPU from ~51 GiB to ~8.5 GiB, 2 200× KV reduction). Llama-3.1-8B LongBench scores exceeded full-KV baselines in early reports while matching 95 % fact recall at 64 K (versus 0 % for H2O and PyramidKV under identical budgets). NVMe footprint is \(O(T)\) (approximately 10.7 GiB at 1 M tokens for the Qwen4 case).

### Limitations and Tradeoffs

Memory is relocated rather than eliminated; cold storage remains linear on disk. Compute is not strictly \(O(1)\): index scans or Super-Box traversals grow with context, although Level-2 structures and async prefetch mitigate this. Extreme lengths still exhibit prefill slowdowns and occasional p99 refresh spikes. Accuracy is high when the native model indexer or DC-Box correctly identifies salient blocks; disabling the disk tier collapses recall on some tasks to levels comparable with pure eviction methods. Early headline figures (10 MiB) were later refined upward after independent verification and code audits. The system is under rapid iteration (v0.2–v0.5.x within 48 hours) and has incorporated community PRs and adversarial audits.

### Prior and Related Work

HorizonKV explicitly cites and extends page-level retrieval and offloading literature:

- **Quest** (Tang et al., ICML 2024): query-aware page selection via min/max key metadata. https://arxiv.org/abs/2406.10774
- **ArkVale** (Chen et al., NeurIPS 2024): recallable page eviction with bounding-volume digests and asynchronous CPU backup. https://arxiv.org/abs/2405.17433
- **OasisKV** (Xiao et al., 2026): lookahead sparse prefetch from lower tiers using speculative decoding. https://arxiv.org/abs/2608.08097 ; open implementation BasinKV: https://github.com/zellige-ai/basinkv
- **ShadowKV** (Sun et al., ICML 2025): low-rank key cache on GPU + value offload, sparse reconstruction. https://arxiv.org/abs/2410.21465
- **FlexGen** (Sheng et al., 2023): hierarchical GPU/CPU/disk placement for throughput. https://arxiv.org/abs/2303.06865
- **H2O** (Zhang et al., NeurIPS 2023): heavy-hitter oracle eviction. https://arxiv.org/abs/2306.14048
- **PyramidKV / PyramidInfer**: layer-wise budget allocation.
- **StreamingLLM**, **SnapKV**, **InfLLM**, **InfiniGen**, **PQCache**, **LMCache**, **oMLX**.

Additional relevant lines include low-rank KV approximation (Palu, EigenAttention), 2-bit quantization (KIVI, KVQuant), and system-level offloaders (ZeRO-Offload, DirectKV for NVLink-C2C). HorizonKV’s distinguishing combination is cold int8 NVMe with cache-bypass I/O, dual-channel exact box bounds that admit certified pruning, staggered async prefetch, optional AEAD, and drop-in adapters for both MLX and multi-backend PyTorch/CUDA without mandatory calibration or weight updates.

### Research and Implementation Directions for Local Agents

Local agents can:

1. Clone https://github.com/ashhart/HKV and execute the bundled `verify_receipts.py` plus model-specific JSON receipts under `reports/`.
2. Port the Zig native I/O and box-scoring kernels to additional platforms (Windows `O_BINARY`, pure CUDA graphs, ROCm).
3. Integrate the L4 tier and DC-Box / Super-Box index into custom inference engines (e.g., Assure’s planned CUDA/Linux `O_DIRECT` path with salience, diff-update, and fail-closed verification primitives noted by @BJeremijenko).
4. Combine with speculative decoding (OasisKV-style lookahead) or hybrid low-rank + page offload (ShadowKV-style) to further hide I/O.
5. Explore tighter certified bounds, adaptive block sizes, or learned page digests while preserving the zero-retraining and constant-host-RAM invariants.
6. Benchmark against RULER, LongBench, multi-hop needle, and sustained multi-session workloads on local hardware, recording exact SSD byte counters and phys_footprint.

Primary sources remain the live repository, author JSON receipts, and the cited prior-art papers. The design is actively evolving; agents should re-fetch the repository HEAD and verify metrics against the latest `verify_receipts.py` output rather than relying solely on any single public summary.
