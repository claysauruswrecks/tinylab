---
source_url: "user-provided attachment (Technical Report: Hierarchical Networks (H-Nets): End-to-End Dynamic Chunking for Byte-Level and Multimodal Sequence Modeling)"
ingested: 2026-12-27
sha256: aa18a552b27668c5fd033c248bd85e228bb85a252ba1018fadd057c90ce03b71
note: "Verification 2026-12-27: arXiv 2507.07955 verified via API (Hwang, Wang, Gu - matches report authors). Blog from-tokens-to-bytes-part-1 fetched and ALL headline numbers verified verbatim: 1.28x in-domain validation loss, 2.06x downstream, code median 2.04x in-distribution / 3.10x OOD / 5.37x Prolog, 3.67B vs SmolLM3-3B 3.08B params, ~1T vs ~11T tokens to reach final score, 43% of FLOPs in outer encoder/decoder stages, ~7.6x compression vs 4.57 bytes/BPE-token, JiT pixel-space flow-matching vision extension, DNA codon/reading-frame emergence. GitHub goombalab/hnet verified: MIT, 954 stars, created 2025-07-11, dc.py/hnet.py structure, HF cartesia-ai checkpoints (GPT-3 compute-matched L/XL + Chinese + Code). Related IDs verified via API/title-search: MrT5 2410.20771 (Kallini, Murty, Manning), BLT 2412.09871 (Pagnoni et al.), Hourglass 2110.13711 (Nawrot et al.), MegaByte 2305.07185 (already indexed). Scaling multipliers are vendor-reported (Cartesia's own ladders) - methodology well documented but no independent reproduction. Report's '1.8-2.1x downstream' consistent with blog 2.06x; '~7-8 bytes/position' consistent with 7.6x."
---

**Hierarchical Networks (H-Nets): End-to-End Dynamic Chunking for Byte-Level and Multimodal Sequence Modeling**

### Executive Summary

Hierarchical Networks (H-Nets) are a family of end-to-end architectures introduced by Sukjun Hwang, Brandon Wang, and Albert Gu (Cartesia AI / CMU) that replace fixed external tokenizers with learned, dynamic, multi-stage chunking performed inside the model. By operating directly on raw bytes (or other atomic inputs such as nucleotides or pixels) and learning content- and context-dependent segmentations jointly with the modeling objective, H-Nets realize a more faithful application of the “bitter lesson”: intelligence emerges from general methods that learn their own abstractions from data rather than from human-engineered priors.

The original paper (arXiv:2507.07955, July 2025) demonstrated that a single-stage byte-level H-Net already matches or exceeds strong BPE-tokenized Transformers at equal compute, with multi-stage hierarchies improving scaling further. Subsequent Cartesia scaling work (October 2026 blogs “From Tokens to Bytes”) reported controlled 1-stage efficiency gains of 1.28× on validation loss (up to ~2× on downstream suites and 3–5× on code, especially out-of-distribution languages) and a ~3.7 B two-stage H-Net matching an open-source ~3 B SmolLM3-class model after roughly 1 T tokens versus 11 T (~10× data/compute reduction when FLOPs-per-byte are matched). Emergent behaviors include in-context tokenization (boundaries adapt to novel terms and repeated patterns) and biologically meaningful chunking on DNA without domain-specific priors.

This report synthesizes the architecture, mechanisms, scaling evidence, related work, implementation resources, and open research directions so that local agents can independently reproduce, extend, or integrate H-Nets into frontier local AI experiments.

### Motivation and the Bitter Lesson

Modern large language models achieve remarkable performance largely by scaling general architectures on raw data, yet they still rely on a frozen, human-designed preprocessing step: subword tokenization (typically BPE or unigram with engineered pretokenization rules). Tokenizers introduce arbitrary boundaries, language- and domain-dependent compression rates, vulnerability to orthographic noise, and a hard separation between “tokenization” and “modeling.” Information in natural signals is hierarchical—characters form words, words form sentences; nucleotides form codons and genes; pixels form edges and objects; audio samples form phonemes and phrases. Current isotropic Transformers (or even SSMs) process every input position with the same compute budget and lack an explicit mechanism for forming and reasoning over higher-level abstractions.

H-Nets address this by making hierarchy a first-class, differentiable, multi-stage component of the model. The core claim is that if models cannot learn language end-to-end from bytes, progress on less-understood modalities will remain limited. Language modeling on raw bytes therefore serves as a microcosm and necessary stepping stone.

**Primary sources**:  
- Original blog: [Hierarchical modeling | Cartesia](https://www.cartesia.ai/blog/hierarchical-modeling) (July 2025)  
- Scaling blogs: [From Tokens to Bytes I](https://www.cartesia.ai/blog/from-tokens-to-bytes-part-1) and [Part II](https://www.cartesia.ai/blog/from-tokens-to-bytes-part-2) (October 2026)  
- Paper: Hwang, Wang, Gu. “Dynamic Chunking for End-to-End Hierarchical Sequence Modeling.” arXiv:2507.07955 (July 2025). https://arxiv.org/abs/2507.07955  

### Core Architecture

An H-Net is a recursive U-Net-style hierarchy. A single stage consists of:

1. **Encoder** \(\mathcal{E}\): Lightweight network (typically Mamba-2 layers) that processes the full-resolution input (bytes, nucleotides, etc.) and produces contextualized representations.
2. **Dynamic Chunking (DC) module**: Learns to select a subset of positions as chunk boundaries, compressing the sequence.
3. **Main network** \(\mathcal{M}\): Heavy sequence model (Transformer, SSM, or hybrid) that operates on the compressed chunk sequence and performs the primary next-chunk (or next-byte after expansion) prediction.
4. **Dechunking / Upsampling + residual**: Expands the main-network outputs back to the original resolution, adds a residual connection from the encoder, and applies smoothing.
5. **Decoder** \(\mathcal{D}\): Lightweight network that finishes the fine-grained representations.

For multi-stage models the main network itself is an H-Net, enabling nested hierarchies. Typical configurations use Mamba-2 (or other linear-time) layers in the outer stages (where sequence length is longest) and place the bulk of capacity in the innermost main network.

**Pipeline (single stage)**:
\[
\hat{x} = \mathcal{E}(x), \quad (x', p) = \mathsf{Chunk}(\hat{x}), \quad \hat{z} = \mathcal{M}(x'), \quad z = \mathsf{Dechunk}(\hat{z}, p) + \mathsf{Linear}(\hat{x})
\]
followed by the decoder. Multi-stage versions recurse.

In the large 2026 two-stage models, outer stages use Mamba-2 (four layers each side), an intermediate stage adds sliding-window attention plus more Mamba-2, and the main network is a deep Transformer (e.g., 40 layers). Average compression reaches ~7–8 bytes per innermost position versus typical BPE rates of ~4–5 bytes/token.

### Dynamic Chunking Mechanism

Dynamic chunking is the key technical contribution. It must be fully differentiable, causal, and jointly optimized with the modeling objective.

**Routing module** (boundary prediction):  
For encoder outputs \(\hat{x}_t\), compute query and key projections and their cosine similarity:
\[
q_t = W_q \hat{x}_t, \quad k_t = W_k \hat{x}_t, \quad p_t = \frac12 \Bigl(1 - \frac{q_t^\top k_{t-1}}{\|q_t\|\|k_{t-1}\|}\Bigr) \in [0,1]
\]
with \(p_1 = 1\). Low similarity (semantic shift) yields high boundary probability \(p_t\). A hard indicator \(b_t = \mathbf{1}_{p_t \ge 0.5}\) selects boundaries; only those positions are retained by the downsampler.

**Smoothing module**: Exponential moving average during dechunking for stability:
\[
\bar{z}_t = P_t \hat{z}_t + (1-P_t)\bar{z}_{t-1}
\]

**Upsampling**: Uses a straight-through estimator (STE) on confidence scores so gradients can flow through the discrete boundary decisions while preserving causality.

**Ratio loss**: An auxiliary loss encourages a target average compression ratio \(N\):
\[
\mathcal{L}_{\text{ratio}} = \frac{N}{N-1}\bigl((N-1)FG + (1-F)(1-G)\bigr)
\]
where \(F\) is the realized fraction of boundaries and \(G\) is the average probability. This balances retention and confidence.

The original paper notes that cosine-similarity routing and smoothing are critical; pure entropy-based or frozen-proxy boundaries underperform end-to-end learned ones. Later work emphasizes the absence of lookahead (boundaries decided without future information) relative to some earlier hierarchical designs.

### Scaling Results

**Original paper (2025)**:  
On English (FineWeb-Edu), a 1-stage H-Net matches a strong BPE Transformer of similar size; a 2-stage model matches a Transformer of roughly twice the size and shows steeper data-efficiency curves. Gains are larger on Chinese, code, and DNA (nearly 4× data efficiency on DNA in early experiments). Character-level robustness improves markedly (e.g., on case and orthographic perturbations).

**2026 controlled scaling ladders**:  
Cartesia constructed compute-optimal BPE Transformer ladders (following modern recipes) and converted each rung to a 1-stage H-Net with matched outer-network FLOPs/parameters and identical average compression (≈4.57 bytes/chunk). Results (vendor-reported):
- In-domain validation loss: ~1.28× compute efficiency (same loss with 22 % less compute).
- Downstream (Paloma, OLMES): ~1.8–2.1×.
- Code: median ~2.0× in-distribution (15 languages), ~3.1× out-of-distribution (including OCaml, Prolog, Lean, Fortran; up to 5.37× on Prolog).

A larger two-stage byte-level H-Net (~3.67 B parameters) was compute-matched (FLOPs per byte within 2 %) against SmolLM3-3B. It reached SmolLM3’s final average downstream score after ~1 T tokens versus ~11 T. Outer encoder/decoder stages account for a substantial fraction of FLOPs (~43 %). H-Net compresses code more aggressively than BPE while still generalizing better.

End-to-end learned boundaries outperform both entropy-proxy (BLT-style) and frozen H-Net-proxy boundaries on validation BPB across compute budgets, confirming the value of joint optimization.

**Multimodal**: On DNA (nucleotide-level, vocabulary size 4), target 6× compression yields 6–7× compute gains; the model spontaneously discovers codon-scale chunks inside coding regions, longer chunks in non-coding regions, reading-frame adaptation, and other biologically coherent structures without any domain supervision. Vision experiments (pixel-space flow matching) show spatial and temporal compute reallocation and unsupervised semantic grouping.

### Prior and Related Work

H-Nets sit at the intersection of hierarchical Transformers, byte-level modeling, and learned tokenization. Key prior art:

- **Hourglass Transformers** (Nawrot et al., 2021/2022): Fixed-size pooling in intermediate layers with upsampling for autoregressive modeling. Efficient but non-adaptive.  
  Papers: “Hierarchical Transformers Are More Efficient Language Models”; “Efficient Transformers with Dynamic Token Pooling.”

- **Dynamic Pooling Transformer (DPT)** and related gradient-based boundary predictors: Early attempts at learned boundaries via stochastic reparameterization or supervised signals.

- **MegaByte** (Yu et al., 2023): Fixed patches + local/global hierarchy for long sequences.

- **SpaceByte** (Slagle, 2024): Heuristic chunking on spaces / space-like bytes.

- **MANTa** (Anagnostidis et al., 2024): Differentiable adaptive neural tokenization via soft matching.

- **MrT5** (Kallini et al., 2024/2025): Dynamic token deletion/merging gates inside a ByT5-style encoder for sequence-length reduction.

- **Byte Latent Transformer (BLT)** (Pagnoni et al. / Meta, 2024): Entropy-based dynamic patching driven by a separate small byte-level model; hierarchical local encoder / global Transformer / local decoder. Matches tokenized models at scale with better inference efficiency on predictable spans. Code: https://github.com/facebookresearch/blt

H-Nets are distinguished by fully end-to-end multi-stage recursion, cosine-similarity routing learned jointly with the main objective (no separate entropy model required at inference), smoothing + STE for stable gradients, and demonstrated superiority over both fixed-tokenization and entropy-heuristic hierarchical baselines when compute-matched. The 2026 work further shows that end-to-end boundary learning beats frozen or proxy methods.

Additional context: isotropic byte models (MambaByte, LlamaByte, ByT5) underperform hierarchical designs; classic subword tokenizers remain strong on English but degrade on code, non-Latin scripts, and domains without clear boundaries.

### Implementation Resources

- Official paper code and architecture: https://github.com/goombalab/hnet (MIT). Core dynamic chunking in `hnet/modules/dc.py`; model in `hnet/models/hnet.py`. Requires PyTorch ≥ 2.5 and recommended mamba_ssm build from source.
- Pretrained checkpoints (English, Chinese, code; 1- and 2-stage): https://huggingface.co/cartesia-ai
- Independent re-implementations of the DC module: lucidrains/h-net-dynamic-chunking (PyPI) and others.
- Generation example in the official repo (`generate.py`).

For local research: start with the official code, match compression ratios via the ratio loss, use Mamba-2 (or linear attention) for outer stages, and carefully account for FLOPs (sequence mixing + LM head) when comparing against BPE baselines. Causal masking and STE details are essential for correct autoregressive training.

### Emergent Behaviors and Qualitative Observations

- Context-dependent boundaries (e.g., “a” merges differently in English vs. Italian).
- In-context tokenization: novel terms start fragmented and coalesce on repetition; recurring motifs become single chunks.
- Higher compression on code than typical BPE while retaining better OOD generalization.
- DNA: spontaneous codon, exon/intron, promoter, and reading-frame structure.
- Robustness to case changes and small orthographic perturbations.

### Open Research Directions for Local Agents

1. **Deeper or adaptive hierarchies**: Dynamically choose number of stages or compression ratios per sample/context.
2. **Hybrid main networks**: Replace or mix the innermost Transformer with SSMs, linear attention, or mixture-of-experts while preserving end-to-end chunking.
3. **Multimodal and cross-modal**: Raw audio (phoneme/word emergence), video, sensor streams, or joint text–audio models (Cartesia’s original motivation).
4. **Systems and serving**: Variable-length chunk sequences, memory management, KV-cache analogs for hierarchical models, and speculative decoding across stages.
5. **Theoretical analysis**: Information-theoretic characterization of learned chunking, conditions for stable multi-stage training, and comparison of routing mechanisms (cosine vs. entropy vs. learned gates).
6. **Data-efficient or continual regimes**: Leverage the improved scaling curves for smaller pretraining budgets or domain adaptation.
7. **Ablations and alternatives**: Compare routing modules, smoothing variants, ratio-loss formulations, and residual designs at scale.
8. **Integration with other advances**: Combine with retrieval, test-time compute, or diffusion-style generation (cf. recent BLT-D work).

### Exhaustive Reference List

**Core H-Net**  
- Hwang, S., Wang, B., & Gu, A. (2025). Dynamic Chunking for End-to-End Hierarchical Sequence Modeling. arXiv:2507.07955. https://arxiv.org/abs/2507.07955 (code: https://github.com/goombalab/hnet; checkpoints: https://huggingface.co/cartesia-ai)  
- Cartesia Research. Hierarchical modeling (blog). https://www.cartesia.ai/blog/hierarchical-modeling  
- Cartesia Research. From Tokens to Bytes I: Scaling Hierarchical Networks. https://www.cartesia.ai/blog/from-tokens-to-bytes-part-1  
- Cartesia Research. From Tokens to Bytes II: Learning from Raw Data. https://www.cartesia.ai/blog/from-tokens-to-bytes-part-2  

**Related hierarchical / byte-level / learned tokenization**  
- Nawrot et al. Hierarchical Transformers Are More Efficient Language Models (Hourglass).  
- Nawrot et al. Efficient Transformers with Dynamic Token Pooling.  
- Yu et al. (2023). MegaByte: Predicting Million-byte Sequences with Multiscale Transformers.  
- Slagle (2024). SpaceByte.  
- Anagnostidis et al. (2024). MANTa.  
- Kallini et al. MrT5: Dynamic Token Merging for Efficient Byte-level Language Models. arXiv:2410.20771.  
- Pagnoni et al. (Meta). Byte Latent Transformer: Patches Scale Better Than Tokens. (code: https://github.com/facebookresearch/blt)  
- Isotropic byte models: MambaByte, LlamaByte, ByT5.  

**Supporting context**  
- Sutton, R. The Bitter Lesson.  
- State-space model literature (Mamba / Mamba-2) underlying outer layers.  
- Modern scaling-law recipes (Kimi, MAI, etc.) used for the 2026 ladders.  

This document is intended as a self-contained technical seed for local research agents. All claims above are drawn from the cited primary sources; independent verification via the released code and checkpoints is strongly recommended before large-scale experimentation.