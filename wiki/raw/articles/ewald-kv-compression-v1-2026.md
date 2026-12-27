---
source_url: https://x.com/AIGuyAL/status/2136937119268454661
ingested: 2026-12-27
sha256: 969bb29fb1d7340701cd3b4a119ac5f276bbe5f514b790db09609e5bf4d4f62b
note: v1 of the report (superseded by v3); GQA+Hadamard+Lloyd-Max+spinor merge only
---

# Extreme KV Cache Compression via Shared 4:1 GQA, Signed Hadamard Lloyd-Max Quantization, and SO(3)-Procrustes Spinor Merging

## Overview

This report documents experimental results on extreme compression of the key-value (KV) cache in transformer language models. The work combines a shared 4:1 Grouped Query Attention (GQA) bank with two-pass per-channel whitening, a Signed Hadamard transform, and Lloyd-Max non-uniform quantization at K4/V2 precision. The configuration uses B=64 blocks and stores FP16 scale and mean metadata (0.1094 KiB/token). At 128K context length the method reaches approximately 16 MiB total KV memory for a D=512 model, corresponding to compression factors of 191x–253x relative to a standard multi-head attention (MHA) baseline. Cosine similarity for the K4 reconstruction is reported at 0.9958. A separate decentralized SO(3)-Procrustes spinor merge procedure yields an additional +4.11% improvement over the best individual shard.

The source data originates from a public experimental post by @AIGuyAL (December 26, 2026). The accompanying table compares SpinorStack, Ewald-v3, and several Ewald + Hadamard K4/V2 variants against MHA baselines at 16K and 128K context lengths. All numbers below are taken from that table unless otherwise noted.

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

## Experimental Results (from source table)

The table title is “Ewald + Shared 4:1 GQA + Signed-Hadamard Lloyd-Max K4/V2 KV Scaling”. Key rows (D=512):

- Ewald + Hadamard K4/V2 (12L, FP16 meta): 0.1094 KiB/token, 3.78 MiB at 16K (101.6x), 16.03 MiB at 128K (191.6x).
- Ewald + Hadamard K4/V2 (16L, FP32 rings): 6.09 MiB at 16K (84.1x), 18.34 MiB at 128K (223.3x).
- Ewald + Hadamard K4/V2 (16L, BF16 rings): 3.92 MiB at 16K (130.6x), 16.17 MiB at 128K (253.3x).

Baseline MHA BF16 KV sizes are given as 384 MiB (12L, 16K) / 3.072 MiB (12L, 128K) and 512 MiB (16L, 16K) / 4.096 MiB (16L, 128K). The table also notes an outlier check (K4 cosine 0.9958, V2 cosine 0.9392) and a decentralized S^2 spinor merge result (+4.11% above best shard).

## Related Prior Work

### Grouped Query Attention
- Ainslie et al., “GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints,” EMNLP 2023.  
  https://arxiv.org/abs/2305.13245

### KV Cache Quantization
- Liu et al., “KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache,” ICML 2024.  
  https://arxiv.org/abs/2402.02750  
  Code: https://github.com/jy-yuan/KIVI
- Hooper et al., “KVQuant: Towards 10 Million Context Length LLM Inference with KV Cache Quantization,” NeurIPS 2024.  
  https://arxiv.org/abs/2401.18079  
  Code: https://github.com/SqueezeAILab/KVQuant
- Zandieh et al., “TurboQuant: Online Vector Quantization with Near-optimal Distortion Rate,” ICLR 2026.  
  https://arxiv.org/abs/2504.19874  
  Multiple open implementations exist (vLLM integration, PyTorch ports).

### Hadamard Transforms for Quantization
- Ashkboos et al., “QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs,” NeurIPS 2024.  
  https://arxiv.org/abs/2404.00456  
  Code: https://github.com/spcl/QuaRot
- Ye et al., “Less Random, More Incoherent: Greedy Hadamard Alignment for LLM Quantization,” 2026.  
  https://arxiv.org/abs/2612.01389
- Randomized Hadamard (or Walsh–Hadamard) transforms appear as the standard incoherence-processing step in QuIP#, SpinQuant, and related methods.

### Lloyd-Max Quantization
- Classic references: Lloyd (1957/1982), Max (1960).
- Recent LLM application: Park, “Scale-Weighted Lloyd-Max Activation Codebooks for Low-Bit LLM Quantization,” 2026.  
  https://arxiv.org/abs/2612.18502
- TurboQuant and related works use Lloyd-Max codebooks fitted to the post-rotation coordinate distribution (approximately \(\mathcal{N}(0, 1/d)\) or Beta).

### Orthogonal / Procrustes Model Merging
- Yang et al., “Orthogonal Model Merging,” 2026.  
  https://arxiv.org/abs/2602.05943  
  The method solves the orthogonal Procrustes problem and merges on the orthogonal group (closely related to the SO(3)-Procrustes spinor procedure described above).
- Standard model merging surveys: Ilharco et al. (Task Arithmetic), Yadav et al. (TIES-Merging), etc.

### Additional Related Techniques
- Whitening / channel-wise normalization prior to quantization appears in several activation quantization pipelines.
- Block-wise quantization with small metadata is standard (group size 32–128 is common in KIVI, GPTQ-style methods, etc.).
- Spinor representations and SO(3)/SU(2) equivariance are used in geometric deep learning and equivariant networks; their application to weight-space merging appears experimental in the source post.

## Implementation Guidance for Local Research Agents

1. Start with a standard GQA model (4:1 grouping) or convert an MHA checkpoint via the uptraining procedure in Ainslie et al.
2. Implement a fast Walsh–Hadamard transform (available in many linear-algebra libraries). Add a random or learned diagonal sign matrix.
3. Fit a Lloyd-Max codebook for the expected post-rotation distribution. For head dimension \(d \approx 128\), the Gaussian approximation \(\mathcal{N}(0, 1/d)\) is usually sufficient. Pre-compute the codebook once.
4. Apply two-pass per-channel whitening (subtract mean, scale by inverse standard deviation) before the Hadamard step. Store the FP16 scale and mean per block.
5. Quantize keys to 4 bits and values to 2 bits using the shared codebook. Pack the indices.
6. For the spinor merge: implement the orthogonal Procrustes solution (via SVD) restricted to SO(3). Represent rotations with unit quaternions or spinors if desired. The source post reports a decentralized variant; agents should experiment with both centralized and decentralized formulations.
7. Measure cosine similarity of reconstructed keys/values and end-to-end perplexity or long-context retrieval accuracy. Compare against KIVI, KVQuant, and TurboQuant baselines at matched average bits.

**Open questions from the source post.**  
The author invites direct discussion of “Loxo-Rel gamma_min at 128K.” This term is not expanded in the public post. Agents should treat it as a possible custom regularization or scaling parameter and search for related formulations or contact the author.

**Recommended next experiments.**  
- Ablate the contribution of whitening versus the Signed Hadamard alone.  
- Compare Lloyd-Max against uniform and other non-uniform codebooks (NF4, etc.) at the same bit width.  
- Test the spinor merge on larger sets of shards and measure catastrophic forgetting.  
- Integrate the quantizer into an existing inference engine (vLLM, llama.cpp, or a custom PyTorch cache) and measure actual wall-clock decoding throughput.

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
11. Source experimental post and table: @AIGuyAL, December 26, 2026. https://x.com/AIGuyAL/status/2136937119268454661

Additional code repositories and follow-up papers on Hadamard-based quantization, TurboQuant implementations, and orthogonal merging can be located by searching the arXiv identifiers above.
