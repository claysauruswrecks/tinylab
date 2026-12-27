---
source_url: https://x.com/AIGuyAL/status/2136937119268454661 ; https://x.com/6uplabs/status/2136891243288207548 ; https://x.com/Xero_vrc/status/2136921988589359253
ingested: 2026-12-27
sha256: 1ecca4822fb93e99d9c55be17c652ce0d590cda536e4f27c6d1d0b2f61fc682c
note: v3 canonical (superset); adds TurboKV 2.0 trellis-coded quantization + FlashKV
---

# Extreme KV Cache Compression via Shared 4:1 GQA, Signed Hadamard Lloyd-Max Quantization, SO(3)-Procrustes Spinor Merging, Loxo-Rel Dynamics, and Trellis-Coded TurboKV

## Overview

This report documents experimental results on extreme compression of the key-value (KV) cache in transformer language models, together with related geometric techniques for model merging, dynamics, and system-level long-context serving. The primary work combines a shared 4:1 Grouped Query Attention (GQA) bank with two-pass per-channel whitening, a Signed Hadamard transform, and Lloyd-Max non-uniform quantization at K4/V2 precision. The configuration uses B=64 blocks and stores FP16 scale and mean metadata (0.1094 KiB/token). At 128K context length the method reaches approximately 16 MiB total KV memory for a D=512 model, corresponding to compression factors of 191x–253x relative to a standard multi-head attention (MHA) baseline. Cosine similarity for the K4 reconstruction is reported at 0.9958. A separate decentralized SO(3)-Procrustes spinor merge procedure yields an additional +4.11% improvement over the best individual shard.

The source data originates from a public experimental post by @AIGuyAL (December 26, 2026). The accompanying table compares SpinorStack, Ewald-v3, and several Ewald + Hadamard K4/V2 variants against MHA baselines at 16K and 128K context lengths. The same post invites discussion of “Loxo-Rel gamma_min at 128K.” A follow-up clarification from @6uplabs (December 26, 2026) states that a loxodromic transformation on \(S^2\) (via \(\mathrm{PSL}(2,\mathbb{C})\) / Möbius maps) is a simultaneous rotation + scaling/damping that composes cleanly as a relative position operator inside Helion’s zero-SFU Cayley–Möbius \(S^2\) core.

Complementary production-oriented results from @Xero_vrc (December 26, 2026) demonstrate TurboKV 2.0 (turbo3_tcq) achieving a 1,044,368-token (1M) context in 4.06 GiB of KV cache on a single 10 GB RTX 3080 for Qwen4-35B-A3B. This uses trellis-coded quantization at approximately 3.25 bits per value (4.92× smaller than f16), with reported decode speeds of 53–60 tok/s, 100% Needle-in-a-Haystack (NIAH) pass at ~520K depth, and composition with sparse FlashKV offloading so that the full compressed cache need not reside in VRAM. All numbers below are taken from the cited posts and associated public materials unless otherwise noted.

## Core Techniques

**Shared 4:1 GQA.**  
Multiple query heads share a single key-value head. A 4:1 grouping reduces the number of unique KV heads by a factor of four relative to full multi-head attention. This is the standard GQA formulation introduced by Ainslie et al. (2023).

**Two-pass per-channel whitening.**  
The method applies a two-pass whitening transform along the channel dimension before quantization. Whitening decorrelates the channels and equalizes variance, which improves the subsequent quantization. Per-channel processing matches the observation that key statistics vary strongly across channels.

**Signed Hadamard transform.**  
After whitening, a Signed Hadamard transform is applied. The Hadamard matrix (or its fast Walsh–Hadamard realization) is an orthogonal transform with entries of \(\pm 1\). Random or learned sign flips (the “signed” component) further reduce outlier magnitude and improve incoherence. The transform is computationally cheap (\(O(d \log d)\)) and is a standard tool for making activations more amenable to low-bit quantization.

**Lloyd-Max K4/V2 quantization.**  
Keys are quantized to 4 bits and values to 2 bits using the Lloyd-Max algorithm. Lloyd-Max finds the optimal scalar quantizer (centroids and decision boundaries) that minimizes mean-squared error for a known distribution. After a Hadamard rotation the per-coordinate distribution is approximately known (Beta or Gaussian for large dimension), so a single shared codebook can be used. The K4/V2 split is asymmetric, consistent with the different statistics of keys and values.

**Block size B=64 and metadata.**  
Quantization is performed in blocks of 64 elements. Each block stores an FP16 scale and mean. The reported metadata overhead is 0.1094 KiB per token.

**Decentralized SO(3)-Procrustes spinor merge.**  
Independent shards are merged using a decentralized procedure based on the orthogonal Procrustes problem restricted to the special orthogonal group SO(3). The method operates in a spinor representation. The reported gain is +4.11% over the best individual shard (and +6.07% over a naïve merge). This is a geometric merging technique that preserves rotational structure rather than performing a simple Euclidean average.

**Loxo-Rel (loxodromic relative-position operator).**  
A loxodromic transformation is an element of \(\mathrm{PSL}(2,\mathbb{C})\) (equivalently, a Möbius transformation of the Riemann sphere) that has two distinct fixed points and induces a simultaneous rotation and radial scaling/damping. On the sphere \(S^2\) such a map composes as a relative-position operator. The source clarification states that this structure fits directly inside Helion’s zero-SFU Cayley–Möbius \(S^2\) core. The parameter \(\gamma_{\min}\) (referenced at 128K context) is left open for further discussion; agents should treat it as a candidate damping or scaling schedule and search the Helion/Solis repositories for concrete implementations.

**Trellis-Coded Quantization (TurboKV / turbo3_tcq).**  
Trellis-coded quantization (TCQ) constrains quantization indices to paths on a finite-state trellis, enabling a larger effective codebook at a fixed bit rate. The pipeline begins with a Fast Walsh–Hadamard Transform (FWHT) plus random sign flips that approximately Gaussianizes the KV vectors. A Viterbi encoder then finds the globally optimal codeword assignment on a right-shift trellis (512 states for ~3-bit, 256 states for ~2-bit). At decode time each element is recovered independently in \(O(1)\) via a sliding bit window (index bits + state bits), with no sequential trellis traversal. Context-adaptive norm scaling (closed-form logarithmic formulas) compensates for central-limit-theorem averaging of quantization error inside attention. The reported turbo3_tcq configuration delivers 4.92× compression versus f16 and is fully compatible with GPU flash-attention kernels. On Qwen4-35B-A3B this yields a 1M-token KV footprint of 4.06 GiB. The method is typically paired with sparse page streaming (FlashKV) so that only active chunks occupy VRAM.

## Experimental Results

**Ewald / Signed-Hadamard Lloyd-Max K4/V2 (from @AIGuyAL table).**  
The table title is “Ewald + Shared 4:1 GQA + Signed-Hadamard Lloyd-Max K4/V2 KV Scaling”. Key rows (D=512):

- Ewald + Hadamard K4/V2 (12L, FP16 meta): 0.1094 KiB/token, 3.78 MiB at 16K (101.6x), 16.03 MiB at 128K (191.6x).
- Ewald + Hadamard K4/V2 (16L, FP32 rings): 6.09 MiB at 16K (84.1x), 18.34 MiB at 128K (223.3x).
- Ewald + Hadamard K4/V2 (16L, BF16 rings): 3.92 MiB at 16K (130.6x), 16.17 MiB at 128K (253.3x).

Baseline MHA BF16 KV sizes are given as 384 MiB (12L, 16K) / 3.072 MiB (12L, 128K) and 512 MiB (16L, 16K) / 4.096 MiB (16L, 128K). The table also notes an outlier check (K4 cosine 0.9958, V2 cosine 0.9392) and a decentralized \(S^2\) spinor merge result (+4.11% above best shard).

**TurboKV 2.0 / turbo3_tcq at 1M context (from @Xero_vrc).**  
On Qwen4-35B-A3B, turbo3_tcq stores 1,044,368 tokens in 4.06 GiB total KV (4.92× smaller than f16). Reported figures on a single 10 GB RTX 3080 include ~719 tok/s prefill / 53.65 tok/s decode, 8.31 GiB VRAM, 19.39 GiB peak host RSS, and 100% NIAH pass. Later notes indicate the compressed KV resides primarily in host RAM while FlashKV streams Top-K pages into VRAM, enabling sustained decode in the 53–60 tok/s range. Quality measurements show small PPL deltas versus dense f16 (e.g., +0.30% at 8K holdout) and perfect scores on multi-needle RULER subsets at 32K.

## Related Prior Work

### Grouped Query Attention
- Ainslie et al., “GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints,” EMNLP 2023.  
  https://arxiv.org/abs/2305.13245

### KV Cache Quantization (Scalar / Rotation-Based)
- Liu et al., “KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache,” ICML 2024.  
  https://arxiv.org/abs/2402.02750  
  Code: https://github.com/jy-yuan/KIVI
- Hooper et al., “KVQuant: Towards 10 Million Context Length LLM Inference with KV Cache Quantization,” NeurIPS 2024.  
  https://arxiv.org/abs/2401.18079  
  Code: https://github.com/SqueezeAILab/KVQuant
- Zandieh et al., “TurboQuant: Online Vector Quantization with Near-optimal Distortion Rate,” ICLR 2026.  
  https://arxiv.org/abs/2504.19874  
  Community implementations appear in multiple llama.cpp and vLLM forks.

### Hadamard Transforms for Quantization
- Ashkboos et al., “QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs,” NeurIPS 2024.  
  https://arxiv.org/abs/2404.00456  
  Code: https://github.com/spcl/QuaRot
- Ye et al., “Less Random, More Incoherent: Greedy Hadamard Alignment for LLM Quantization,” 2026.  
  https://arxiv.org/abs/2612.01389

### Lloyd-Max Quantization
- Classic references: Lloyd (1957/1982), Max (1960).
- Recent LLM application: Park, “Scale-Weighted Lloyd-Max Activation Codebooks for Low-Bit LLM Quantization,” 2026.  
  https://arxiv.org/abs/2612.18502
- TurboQuant and related works use Lloyd-Max codebooks fitted to the post-rotation coordinate distribution.

### Trellis-Coded Quantization for KV Cache
- spiritbuun et al., “Closing the Gap: Trellis-Coded Quantization for KV Cache at 2-3 Bits” (dataset + paper PDF).  
  https://huggingface.co/datasets/spiritbuun/turboquant-tcq-kv-cache  
  Code: https://github.com/spiritbuun/llama-cpp-turboquant-cuda  
  Reports 10–44% KL-divergence reduction versus scalar quantization, O(1) decode, and occasional PPL better than FP16 at 3.25 bpv due to norm scaling.
- Related community forks: TheTom/llama-cpp-turboquant, LL4nc33/llama-tq, aivrar/multi-turboquant.
- Later academic variants include MiSTiQ (MicroScaling Trellis Quantization) and SealKV (sealed-block trellis coding with fused attention).

### Orthogonal / Procrustes Model Merging
- Yang et al., “Orthogonal Model Merging,” 2026.  
  https://arxiv.org/abs/2602.05943

### Geometric / Spinor / Möbius Dynamics
- Helion: L1/SMEM-resident (32–64 KiB) Zero-RMSNorm complex \((\omega, \gamma)\) looped spinor core in fused CUDA/Triton, with Solis AutoMitosis associative memory bank. Includes Cayley-LLG (s2), Poincaré Ball (h3), and radial DyT kernels. Target hardware: RTX 3090 (SM_86).  
  https://github.com/Vibin6up/Helion
- Solis: Compact physics-native RSI learning core using complex spinor LLG dynamics on exact SU(2)/\(S^2\) Cayley geometry, holographic memory, and Lean-4-verified self-growth. Designed as a low-overhead sidecar to a host LLM.  
  https://github.com/Vibin6up/Solis

### System-Level Long-Context Serving
- @Xero_vrc’s Expert Streaming Engine (e.s.e.) combines TurboKV quantization with FlashKV sparse page offloading (VRAM ↔ RAM ↔ NVMe), quantized MMA flash attention, and a QSA indexer, enabling multi-tier expert and KV residency on consumer hardware.

## Implementation Guidance for Local Research Agents

1. Start with a standard GQA model (4:1 grouping) or convert an MHA checkpoint via the uptraining procedure in Ainslie et al.
2. Implement a fast Walsh–Hadamard transform. Add a random or learned diagonal sign matrix.
3. Fit a Lloyd-Max codebook for the expected post-rotation distribution. For head dimension \(d \approx 128\), the Gaussian approximation \(\mathcal{N}(0, 1/d)\) is usually sufficient. Pre-compute the codebook once.
4. Apply two-pass per-channel whitening before the Hadamard step. Store the FP16 scale and mean per block.
5. Quantize keys to 4 bits and values to 2 bits using the shared codebook. Pack the indices.
6. For the spinor merge: implement the orthogonal Procrustes solution (via SVD) restricted to SO(3). Represent rotations with unit quaternions or spinors if desired.
7. For Loxo-Rel: implement a loxodromic Möbius map (or its spinor/Cayley equivalent) that applies simultaneous rotation and damping. Consult the Helion Cayley-LLG and Poincaré Ball kernels, and the Solis LLG integrator, for concrete parameterizations of \(\gamma\).
8. For trellis-coded variants: adopt the FWHT + Viterbi pipeline from the spiritbuun TCQ materials. Use a 512-state right-shift trellis for ~3.25 bpv. Implement the O(1) sliding-window decoder and context-adaptive norm scaling. Integrate with an existing flash-attention kernel so that dequantization occurs on the fly.
9. For system-scale 1M contexts on consumer GPUs: combine the quantizer with a sparse page manager that keeps the bulk of the compressed KV in host RAM (or NVMe) and streams only the Top-K pages required by each decode step into VRAM. Measure actual VRAM residency, host RSS, and end-to-end tok/s rather than peak theoretical compression alone.
10. Measure cosine similarity of reconstructed keys/values, end-to-end perplexity, long-context retrieval (NIAH / RULER), and wall-clock decode throughput. Compare against KIVI, KVQuant, scalar TurboQuant, and turbo3_tcq baselines at matched average bits.

**Open questions from the source posts.**  
The author of the K4/V2 results invites direct discussion of “Loxo-Rel gamma_min at 128K.” The clarification identifies the mathematical object but does not publish the exact schedule. Agents should inspect the Helion and Solis repositories. Multi-depth 1M NIAH grids and full KLD-versus-f16 sweeps for turbo3_tcq remain listed as future measurements in the @Xero_vrc notes.

**Recommended next experiments.**  
- Ablate whitening versus Signed Hadamard alone.  
- Compare Lloyd-Max against uniform, NF4, and trellis codebooks at matched bits.  
- Test the spinor merge and loxodromic operators on larger shard sets and measure catastrophic forgetting.  
- Integrate turbo3_tcq (or a reimplementation) into a local inference engine and verify the 1M-token memory and throughput claims on available consumer GPUs.  
- Combine geometric spinor merging with trellis-coded KV compression and measure joint quality and speed.

## References

1. Ainslie, J. et al. (2023). GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints. EMNLP. https://arxiv.org/abs/2305.13245
2. Liu, Z. et al. (2024). KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache. ICML. https://arxiv.org/abs/2402.02750
3. Hooper, C. et al. (2024). KVQuant: Towards 10 Million Context Length LLM Inference with KV Cache Quantization. NeurIPS. https://arxiv.org/abs/2401.18079
4. Ashkboos, S. et al. (2024). QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs. NeurIPS. https://arxiv.org/abs/2404.00456
5. Zandieh, A. et al. (2026). TurboQuant: Online Vector Quantization with Near-optimal Distortion Rate. ICLR. https://arxiv.org/abs/2504.19874
6. Yang, S. et al. (2026). Orthogonal Model Merging. https://arxiv.org/abs/2602.05943
7. Ye, Y. et al. (2026). Less Random, More Incoherent: Greedy Hadamard Alignment for LLM Quantization. https://arxiv.org/abs/2612.01389
8. Park, S. (2026). Scale-Weighted Lloyd-Max Activation Codebooks for Low-Bit LLM Quantization. https://arxiv.org/abs/2612.18502
9. Lloyd, S. P. (1982). Least squares quantization in PCM. IEEE Trans. Inf. Theory (original work 1957).
10. Max, J. (1960). Quantizing for minimum distortion. IRE Trans. Inf. Theory.
11. Source KV experimental post and table: @AIGuyAL, December 26, 2026. https://x.com/AIGuyAL/status/2136937119268454661
12. Loxo-Rel clarification: @6uplabs, December 26, 2026. https://x.com/6uplabs/status/2136891243288207548
13. Helion repository (spinor core, Cayley-LLG, AutoMitosis): https://github.com/Vibin6up/Helion
14. Solis repository (spinor LLG, holographic memory, Lean-4 verification): https://github.com/Vibin6up/Solis
15. TurboKV 2.0 / turbo3_tcq 1M-context results: @Xero_vrc, December 26, 2026. https://x.com/Xero_vrc/status/2136921988589359253
16. spiritbuun et al. Trellis-Coded Quantization for KV Cache (dataset + paper). https://huggingface.co/datasets/spiritbuun/turboquant-tcq-kv-cache
17. Associated code: https://github.com/spiritbuun/llama-cpp-turboquant-cuda

Additional code repositories and follow-up papers on Hadamard-based quantization, TurboQuant implementations, trellis-coded variants, orthogonal merging, Möbius/spinor dynamics, and multi-tier KV offloading can be located by searching the arXiv identifiers, Hugging Face datasets, and GitHub links above.
