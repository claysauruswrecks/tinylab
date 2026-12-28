---
title: Hierarchical Networks (H-Nets) — End-to-End Dynamic Chunking
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [tokenizer-free-models, dynamic-chunking, hierarchical-networks, byte-level, mamba, bitter-lesson, tokenization, ai-research]
sources: [raw/articles/hnets-dynamic-chunking-report-2026.md]
confidence: medium
related: [tokenizer-free-models, bpe-adversarial-vulnerabilities, jepa-symplectic-efficiency]
---

# Hierarchical Networks (H-Nets) — End-to-End Dynamic Chunking

Cartesia AI / CMU architecture family (Sukjun Hwang, Brandon Wang, Albert Gu) that replaces fixed external tokenizers with **learned, dynamic, multi-stage chunking inside the model**. Operates on raw bytes (or nucleotides, pixels) and learns content-dependent segmentations jointly with the modeling objective — a "more faithful bitter lesson" than BPE. Paper: [2507.07955](https://arxiv.org/abs/2507.07955) (July 2025, verified); scaling blogs "From Tokens to Bytes" I/II (Cartesia, Oct 28 2026, verified). Code: [github.com/goombalab/hnet](https://github.com/goombalab/hnet) (MIT, 954★, created 2025-07-11, verified); checkpoints on HF `cartesia-ai` (hnet_1stage/2stage L+XL, Chinese, Code). Source: user-provided report (2026-12-27); all claims cross-checked against blog + repo.

## Architecture

Recursive U-Net-style hierarchy. One stage = 5 modules:

1. **Encoder** E — lightweight (typically Mamba-2) over full-resolution input
2. **Dynamic Chunking (DC)** — learns which positions are chunk boundaries; compresses sequence
3. **Main network** M — heavy model (Transformer/SSM/hybrid) on compressed chunks
4. **Dechunk + residual** — expand to original resolution, add encoder residual, smooth
5. **Decoder** D — lightweight; finishes fine-grained representations

Multi-stage: the main network is itself an H-Net. 2026 two-stage models: outer stages Mamba-2 (4 layers each side), intermediate stage adds sliding-window attention, main network a deep 40-layer Transformer. Average compression ~7.6 bytes per innermost position vs ~4.57 bytes/BPE-token (blog-verified) — ~40% fewer positions than SmolLM3 processes on the same text.

## Dynamic Chunking Mechanism (key contribution)

- **Routing**: cosine similarity between query/key projections of adjacent encoder outputs; low similarity (semantic shift) → high boundary probability p_t ∈ [0,1], p_1 = 1; hard indicator b_t = 1[p_t ≥ 0.5] retains boundaries.
- **Smoothing**: EMA during dechunking for stability.
- **Upsampling**: straight-through estimator on confidence scores — gradients flow through discrete boundary decisions, causality preserved.
- **Ratio loss**: auxiliary loss targeting compression ratio N, balancing realized boundary fraction F against mean probability G.
- Cosine routing + smoothing are critical; entropy-proxy (BLT-style) and frozen-proxy boundaries underperform end-to-end learned ones on validation BPB across compute budgets (blog-verified claim).

### Exact Equations (verified verbatim vs paper HTML 2507.07955v2, added 2026-12-27)

**Routing (paper Eq 4):**
```
q_t = W_q (x̂)_t,  k_t = W_k (x̂)_t
p_t = ½(1 − q_tᵀk_{t−1} / (‖q_t‖‖k_{t−1}‖)) ∈ [0,1],  p_1 = 1 by definition
b_t = 1[p_t ≥ 0.5]
```
Low adjacent similarity (semantic shift) → high boundary probability.

**Smoothing (paper Eq 5):**
```
z̄_t = P_t ẑ_t + (1 − P_t) z̄_{t−1}
```
EMA over dechunked representations; high-confidence chunks (P_t≈1) stay discrete, low-confidence (P_t≈0.5) interpolate with previous context — self-correcting. Paper: this removes the need for stochastic exploration (GumbelSoftmax) for gradient flow.

**Upsampler confidence + STE (paper Eqs 6–7):**
```
c_t = p_t if b_t=1, else 1−p_t
STE(c_t) = c_t + stop_gradient(1 − c_t)
```

**Ratio loss (paper Eq 10):**
```
L_ratio = N/(N−1) · ((N−1)FG + (1−F)(1−G))
F = (1/L) Σ b_t  (realized boundary fraction),  G = (1/L) Σ p_t  (mean probability)
```
Minimum L_ratio = 1 when F = G = 1/N; inspired by MoE load-balancing (Fedus et al. 2022). Total objective: `L = L_AR + α Σ_s L_ratio^s` with **α = 0.03 fixed in all paper experiments** (α detail from paper, not in the re-synthesis report).

## Scaling Results (blog-verified, vendor-reported)

Cartesia built compute-optimal BPE Transformer ladders, converted each rung to 1-stage H-Net with matched FLOPs/params and identical ~4.57 bytes/chunk compression. Data: 70% English / 20% code / 5% math / 5% multilingual (by bytes); in-corpus BPE retrained for the baseline (worth the baseline ~1.1× compute).

| Comparison | Multiplier |
|---|---|
| In-domain validation loss | **1.28×** |
| Downstream (Paloma/OLMES) | **2.06×** |
| Code in-distribution (15 langs) | median **2.04×** (1.49× Markdown → 2.40× Go) |
| Code out-of-distribution (10 langs: OCaml, Prolog, Lean, Fortran) | median **3.10×**, up to **5.37× Prolog** |

**2-stage vs SmolLM3-3B** (compute-matched per byte within 2%): H-Net 3.67B params vs baseline 3.08B; reaches SmolLM3's final average downstream score after **~1T tokens vs ~11T** (SmolLM3: 8T/2T/1T phases). Outer encoder/decoder stages cost **~43% of H-Net FLOPs** (vs 8% for embedding+LM head in tokenized baseline). Identical AdamW recipe, no extra tuning.

**DNA** (vocab 4, target 6× compression): 6–7× compute gains; spontaneous codon-scale chunks in coding regions, longer chunks in non-coding, reading-frame adaptation — no domain supervision. **Vision** (pixel-space flow matching on JiT backbone): spatial/temporal/per-sample compute reallocation; unsupervised semantic grouping; chunks need not be spatially contiguous (infers 3D structure from 2D projections).

**Original paper (2025)**: 1-stage matches strong BPE Transformer at equal compute; 2-stage matches ~2× size; steeper data-efficiency curves; gains largest on Chinese, code, DNA (~4× data efficiency on DNA in early experiments); character-level robustness (case/orthographic perturbations).

## Emergent Behaviors

- In-context tokenization: novel terms start fragmented, coalesce on repetition; recurring motifs become single chunks.
- Context-dependent boundaries ("a" merges differently in English vs Italian).
- Higher code compression than BPE while generalizing better OOD.
- Robustness to case changes and small orthographic perturbations.

## Prior Art (IDs verified via API)

- **Hourglass Transformers** — [2110.13711](https://arxiv.org/abs/2110.13711) (Nawrot et al., "Hierarchical Transformers Are More Efficient Language Models"); fixed-size pooling, non-adaptive. Also "Efficient Transformers with Dynamic Token Pooling" — [2211.09761](https://arxiv.org/abs/2211.09761) (Nawrot, Chorowski, Łańcucki, Ponti, 2022; **ID added 2026-12-27**, API-verified; the re-synthesis report calls it "DPT" but that is not the paper's title and collides with DINOv2's Dense Prediction Transformer). This is the end-to-end boundary-predictor prior art the H-Net paper cites as unstable at scale (Gumbel-sigmoid reparameterisation; also Unigram/entropy-spike supervised variants).
- **MegaByte** — [2305.07185](https://arxiv.org/abs/2305.07185) (Yu et al. 2023; already indexed): fixed patches + local/global hierarchy.
- **BLT (Byte Latent Transformer)** — [2412.09871](https://arxiv.org/abs/2412.09871) (Pagnoni et al., Meta): entropy-based dynamic patching from a separate small byte model; local encoder / global Transformer / local decoder. Code: facebookresearch/blt. H-Nets differ: boundaries learned jointly, no separate entropy model at inference.
- **MrT5** — [2410.20771](https://arxiv.org/abs/2410.20771) (Kallini, Murty, Manning): dynamic token deletion/merging gates in a ByT5-style encoder.
- SpaceByte (Slagle 2024), MANTa (Anagnostidis 2024), MambaByte, LlamaByte, ByT5 — no IDs in report; isotropic byte models underperform hierarchical designs.

## Implementation Resources (verified)

- Official: `goombalab/hnet` — MIT; core DC in `hnet/modules/dc.py`, model in `hnet/models/hnet.py`; PyTorch ≥ 2.5.1; mamba_ssm from source recommended; `generate.py` for inference.
- Checkpoints: HF `cartesia-ai` — hnet_1stage_L/2stage_L/1stage_XL/2stage_XL (FineWeb-Edu 100B subset, compute-matched to GPT-3 Large/XL), + Chinese (FineWeb-Edu Chinese V2.1 46B) + Code (Pile Github).
- Community: `lucidrains/h-net-dynamic-chunking` (PyPI).
- Local recipe: match compression via ratio loss; Mamba-2/linear attention for outer stages; account for outer-stage FLOPs (43%!) when comparing to BPE baselines; causal masking + STE details essential.

## Verification Status (2026-12-27)

| Claim | Status |
|---|---|
| 2507.07955 = Hwang, Wang, Gu "Dynamic Chunking for End-to-End Hierarchical Sequence Modeling" | ✓ API verified |
| 2410.20771 MrT5 (Kallini, Murty, Manning); 2412.09871 BLT; 2110.13711 Hourglass; 2305.07185 MegaByte | ✓ API/title-search verified |
| 1.28× / 2.06× / 2.04× / 3.10× / 5.37× Prolog; 3.67B vs 3.08B; ~1T vs ~11T; 43% outer FLOPs; 7.6× compression; 4.57 BPE bytes; JiT vision; DNA codon emergence | ✓ blog verbatim (Oct 28 2026 post) |
| Repo: MIT, 954★, created 2025-07-11, dc.py/hnet.py structure, HF checkpoints, GPT-3 compute-matched | ✓ GitHub README verified |
| Scaling numbers | vendor-reported (Cartesia's own ladders); methodology unusually well documented (byte-matched data, in-corpus BPE retrain, matched optimizer) but no independent reproduction yet |
| Report's "1.8–2.1× downstream" | blog says 2.06× — consistent |
| Report's "~7–8 bytes per innermost position" | blog says ~7.6× — consistent |

**Confidence: MEDIUM** — paper, repo, and all headline numbers verified against primary sources; scaling multipliers remain vendor-reported without independent reproduction.

## Relevance to tinylab

1. **The evolved answer to [[tokenizer-free-models]]**: that page recommends raw bytes for sub-10M models (256-entry embedding, accept longer sequences). H-Nets are the scaled-up version of the same idea — learned chunking recovers BPE-like compression *endogenously*. For tinylab's unicode-tokenizer direction (special tokens only, BPE unchanged), H-Nets are the principled alternative if byte sequences get too long.
2. **Scale caveat for tiny models**: outer stages cost ~43% of FLOPs at 3.67B. At tinylab's 10M–100M scale the overhead ratio is unmeasured — the DC machinery (encoder+decoder+smoothing) may eat the compression gains. Test at small scale before adopting; the official repo's L checkpoints are the natural starting point.
3. **BLT comparison matters for design choice**: H-Nets beat entropy-proxy boundaries end-to-end — if tinylab ever adds patching to a byte model, learned cosine routing + STE is the validated pattern, not a separate entropy model.
4. **DNA/multimodal angle**: the spontaneous codon/reading-frame emergence is the cleanest public demonstration that learned segmentation discovers domain structure without supervision — relevant to any geochemistry-tokenization curiosity (nucleotide-style discrete sequences).

## Open Research Directions (from report)

Deeper/adaptive hierarchies (per-sample stage counts); hybrid main networks (SSM/MoE inner); raw audio/video/sensor streams; serving for variable-length chunk sequences (KV-cache analogs, cross-stage speculative decoding); information-theoretic analysis of learned chunking; data-efficient/continual regimes; routing/smoothing/ratio-loss ablations at scale; integration with retrieval, test-time compute, or diffusion (cf. BLT-D).

## See Also

[[tokenizer-free-models]] · [[bpe-adversarial-vulnerabilities]] · [[jepa-symplectic-efficiency]]