---
title: Extreme KV Cache Compression — GQA + Hadamard Lloyd-Max + SO(3) Spinor Merge + TurboKV TCQ
created: 2026-12-27
updated: 2026-12-28
type: concept
tags: [kv-cache, quantization, gqa, hadamard, lloyd-max, trellis-coded-quantization, turboquant, procrustes, spinor-merge, loxodromic, mobius, flashkv, long-context, consumer-gpu, qwen4]
sources: [raw/articles/ewald-kv-compression-v3-2026.md, raw/articles/ewald-kv-compression-v2-2026.md, raw/articles/ewald-kv-compression-v1-2026.md]
confidence: low
related: [folded-kv-v2, fold-kv, flat-inference-monoid-fold, integer-su2-spinor, llg-and-living-bonds, mars-v4-spinor-othello-engine, banded-swa, selective-attention]
---

# Extreme KV Cache Compression — GQA + Hadamard Lloyd-Max + SO(3) Spinor Merge + TurboKV TCQ

Three evolving December 26 2026 reports (v1 → v2 → v3, saved in order; **v3 is canonical superset**) documenting extreme KV-cache compression on consumer hardware, plus geometric model-merging and Möbius-dynamics add-ons. Source posts: @AIGuyAL (Ewald K4/V2 table), @6uplabs (Loxo-Rel clarification), @Xero_vrc (TurboKV 2.0 1M-context results).

**Origin posts:**
- KV table: https://x.com/AIGuyAL/status/2136937119268454661
- Loxo-Rel clarification: https://x.com/6uplabs/status/2136891243288207548
- TurboKV 1M results: https://x.com/Xero_vrc/status/2136921988589359253

**Confidence: LOW overall** — all numbers self-reported from X posts; no independent replication recorded. The TurboKV/TCQ sub-claims are the most checkable (public code + dataset + specific receipts) and rate MEDIUM within this page.

## 1. Ewald + Shared 4:1 GQA + Signed-Hadamard Lloyd-Max K4/V2

Pipeline (D=512 model):

1. **Shared 4:1 GQA** — 4 query heads per KV head (Ainslie et al. 2023, arXiv:2305.13245); 4× fewer unique KV heads vs MHA.
2. **Two-pass per-channel whitening** — subtract mean, scale by inverse std; decorrelates channels, equalizes variance (key statistics vary strongly per channel).
3. **Signed Hadamard transform** — fast Walsh–Hadamard (O(d log d)) + random/learned diagonal sign flips; reduces outliers, improves incoherence (QuaRot/SpinQuant/QuIP# family).
4. **Lloyd-Max K4/V2** — keys 4-bit, values 2-bit, optimal scalar quantizer (centroids + boundaries minimizing MSE) fitted to the post-rotation distribution (≈ N(0, 1/d) Gaussian for d≈128); single shared codebook; asymmetric split matches K/V statistics.
5. **B=64 blocks, FP16 scale+mean metadata** — 0.1094 KiB/token overhead.

**Results table (D=512, "Ewald + Shared 4:1 GQA + Signed-Hadamard Lloyd-Max K4/V2 KV Scaling"):**

| Variant | Meta/token | 16K | 128K |
|---------|-----------|-----|------|
| 12L, FP16 meta | 0.1094 KiB/tok | 3.78 MiB (101.6×) | 16.03 MiB (191.6×) |
| 16L, FP32 rings | — | 6.09 MiB (84.1×) | 18.34 MiB (223.3×) |
| 16L, BF16 rings | — | 3.92 MiB (130.6×) | 16.17 MiB (253.3×) |

Outlier check: K4 cosine **0.9958**, V2 cosine **0.9392**. Baselines cited as MHA BF16: 384 MiB (12L, 16K) and 512 MiB (16L, 16K).

⚠️ **Data-quality flag:** the source table lists baselines as "384 MiB (12L, 16K) / 3.072 MiB (12L, 128K)" and "512 MiB (16L, 16K) / 4.096 MiB (16L, 128K)". The 128K baselines are ~128× *smaller* than the 16K ones — internally inconsistent; almost certainly 3072/4096 MiB typos. Compression ratios (191×–253×) are consistent with the corrected reading. Treat all table numbers as unverified until re-derived.

## 2. Decentralized SO(3)-Procrustes Spinor Merge

Independent shards merged via the orthogonal Procrustes problem restricted to SO(3), in spinor representation — geometric merge preserving rotational structure instead of Euclidean averaging. Reported: **+4.11% over best individual shard**, +6.07% over naïve merge. Related: Yang et al., "Orthogonal Model Merging" (arXiv:2602.05943). Application to weight-space merging is experimental per the source. Spinor/SU(2) machinery links to [[integer-su2-spinor]] and the cirnosad ecosystem ([[cirnosad]]).

## 3. Loxo-Rel — Loxodromic Relative-Position Operator

A **loxodromic transformation** ∈ PSL(2,ℂ) (Möbius map of the Riemann sphere) with two distinct fixed points induces simultaneous **rotation + radial scaling/damping**; on S² it composes as a relative-position operator. @6uplabs clarification: fits inside **Helion's zero-SFU Cayley–Möbius S² core**. γ_min at 128K remains an open parameter (candidate damping/scaling schedule; not published).

- **Helion** (https://github.com/Vibin6up/Helion): L1/SMEM-resident (32–64 KiB) Zero-RMSNorm complex (ω, γ) looped spinor core, fused CUDA/Triton, Solis AutoMitosis associative memory bank; Cayley-LLG (s²), Poincaré Ball (h³), radial DyT kernels; target RTX 3090 (SM_86).
- **Solis** (https://github.com/Vibin6up/Solis): compact physics-native RSI learning core, complex spinor LLG on exact SU(2)/S² Cayley geometry, holographic memory, Lean-4-verified self-growth; sidecar to host LLM.

**Direct technique overlap:** the exact Cayley–Möbius LLG integrator (Cayley SO(3) precession + Möbius Gilbert damping, no trig/exp in hot path) is the same core documented on [[mars-v4-spinor-othello-engine]] — Loxo-Rel is that machinery repurposed as a relative-position operator. Möbius/loxodromic maps also appear in hyperbolic networks and spherical CNNs (spiraling flows between fixed points).

## 4. TurboKV 2.0 / turbo3_tcq — Trellis-Coded KV Quantization (@Xero_vrc)

**Headline receipt: 1,044,368-token (1M) context in 4.06 GiB KV on a single 10 GB RTX 3080 for Qwen4-35B-A3B** — ~3.25 bits/value, 4.92× smaller than f16.

Pipeline:
1. **FWHT + random sign flips** — approximately Gaussianizes KV vectors (same incoherence step as §1).
2. **Viterbi encoder on a right-shift trellis** — 512 states for ~3-bit, 256 states for ~2-bit; globally optimal codeword assignment at fixed rate (larger effective codebook than scalar quantization).
3. **O(1) decode via sliding bit window** — index bits + state bits; no sequential trellis traversal at inference.
4. **Context-adaptive norm scaling** — closed-form logarithmic formulas compensating for CLT averaging of quantization error inside attention.
5. **Flash-attention compatible** — dequantization on the fly; paired with **FlashKV sparse page streaming** (VRAM ↔ RAM ↔ NVMe) so the full compressed cache need not reside in VRAM.

**Reported figures (Qwen4-35B-A3B, RTX 3080 10 GB):** ~719 tok/s prefill / 53.65 tok/s decode (53–60 sustained with host-resident KV + Top-K page streaming), 8.31 GiB VRAM, 19.39 GiB peak host RSS, **100% NIAH pass at ~520K depth**; PPL +0.30% at 8K holdout vs dense f16; perfect multi-needle RULER at 32K. Occasional PPL *better* than FP16 at 3.25 bpv due to norm scaling (spiritbuun report: 10–44% KL-divergence reduction vs scalar quantization).

**Public artifacts (the checkable part):**
- Dataset + paper: https://huggingface.co/datasets/spiritbuun/turboquant-tcq-kv-cache
- CUDA code: https://github.com/spiritbuun/llama-cpp-turboquant-cuda
- Community forks: TheTom/llama-cpp-turboquant, LL4nc33/llama-tq, aivrar/multi-turboquant
- Later academic variants: **MiSTiQ** (MicroScaling Trellis Quantization), **SealKV** (sealed-block trellis coding with fused attention)
- @Xero_vrc's Expert Streaming Engine (e.s.e.): TurboKV + FlashKV offloading + quantized MMA flash attention + QSA indexer, multi-tier expert/KV residency on consumer hardware

## 5. Prior Work Catalogued

- **GQA:** Ainslie et al. 2023 (arXiv:2305.13245)
- **KV quantization:** KIVI (arXiv:2402.02750, github.com/jy-yuan/KIVI), KVQuant (arXiv:2401.18079, SqueezeAILab), TurboQuant (arXiv:2504.19874, ICLR 2026; llama.cpp/vLLM forks)
- **Hadamard for quantization:** QuaRot (arXiv:2404.00456, spcl/QuaRot), greedy Hadamard alignment (arXiv:2612.01389); QuIP#/SpinQuant/RotateKV family
- **Lloyd-Max:** Lloyd 1957/1982, Max 1960; Park 2026 scale-weighted codebooks (arXiv:2612.18502)
- **Model merging:** Orthogonal Model Merging (arXiv:2602.05943); Task Arithmetic, TIES-Merging
- **Complementary direction:** [[flat-inference-monoid-fold]] — monoid folding (lossless-ish, reversible unfold) vs quantization (lossy, bit-rate); the two compose (fold old context, quantize what remains)

## 6. Implementation Guidance (condensed from source)

1. GQA 4:1 model (or uptrain MHA checkpoint per Ainslie et al.)
2. FWHT + random/learned diagonal sign matrix
3. Lloyd-Max codebook for post-rotation distribution (N(0, 1/d) at d≈128 suffices); precompute once
4. Two-pass per-channel whitening before Hadamard; FP16 scale/mean per B=64 block
5. K→4-bit, V→2-bit shared codebook; pack indices
6. Spinor merge: SVD-based orthogonal Procrustes on SO(3); unit quaternions/spinors; centralized vs decentralized variants
7. Loxo-Rel: loxodromic Möbius map (or spinor/Cayley equivalent); consult Helion Cayley-LLG / Poincaré Ball kernels and Solis LLG integrator for γ parameterization; γ_min schedule unpublished
8. TCQ: spiritbuun FWHT+Viterbi pipeline; 512-state right-shift trellis for ~3.25 bpv; O(1) sliding-window decoder; context-adaptive norm scaling; integrate with flash-attention for on-the-fly dequant
9. System scale: quantizer + sparse page manager (host RAM/NVMe bulk, Top-K pages streamed to VRAM); measure VRAM residency, host RSS, end-to-end tok/s — not peak theoretical compression
10. Evaluate: K/V reconstruction cosine, PPL, NIAH/RULER, wall-clock decode; compare vs KIVI, KVQuant, scalar TurboQuant, turbo3_tcq at matched bits

**Open questions:** γ_min schedule at 128K (unpublished); multi-depth 1M NIAH grids and full KLD-vs-f16 sweeps for turbo3_tcq listed as future work.

**Recommended ablations:** whitening vs Hadamard alone; Lloyd-Max vs uniform/NF4/trellis codebooks at matched bits; spinor merge + loxodromic operators on larger shard sets (catastrophic forgetting); turbo3_tcq reimplementation verified on available consumer GPUs; geometric merge × trellis KV joint quality/speed.

## 7. tinylab Relevance Assessment

### High practical relevance — this is the user's own model

The TurboKV receipt is on **Qwen4-35B-A3B** — the exact model family tinylab's local llama-server runs (README upgrade 2026-12-27, currently q8_0 KV cache, 128K ctx). Concrete hooks:

1. **Direct KV-cost lever:** turbo3_tcq at ~3.25 bpv vs current q8_0 (8 bpv) ≈ 2.5× further KV reduction; the spiritbuun llama.cpp CUDA fork and community forks are the entry points. The M1 Max / Mac side would need a Metal or CPU path (the CUDA fork is SM-specific).
2. **[[folded-kv-v2]] synergy:** v2 already uses Hadamard rotation + KIVI-style group quantization with verified Chan-Welford algebra; the TCQ trellis layer is a drop-in upgrade path for the same pipeline (FWHT+signs is the shared front-end).
3. **[[flat-inference-monoid-fold]] composition:** fold old context with the monoid (reversible), quantize the hot window with TCQ — the two directions are orthogonal and explicitly composable.
4. **[[mars-v4-spinor-othello-engine]] / Loxo-Rel:** the Cayley–Möbius S² core is already characterized in the wiki; Loxo-Rel adds the loxodromic relative-position reading. If tinylab explores Möbius relative positions, Helion/Solis repos are the reference implementations (γ_min still open).
5. **Validation-first stance:** the Ewald table has an internal inconsistency (baseline MiB values); nothing here should be adopted without local re-measurement on tinylab hardware.

### Validation Recommendations

1. Clone spiritbuun/llama-cpp-turboquant-cuda; verify build on available hardware; reproduce 3.25 bpv + KL numbers on a small model first
2. Re-derive the Ewald baseline MiB values from first principles (D=512, 12L/16L, 16K/128K) to resolve the table inconsistency
3. Measure turbo3_tcq on Qwen4-35B-A3B at 128K vs current q8_0 config: VRAM/RSS, tok/s, NIAH
4. Ablate whitening vs Hadamard-alone on tinylab KV statistics before committing to the two-pass pipeline
5. If adopting TCQ: port or write the O(1) sliding-window decoder for the Metal/CPU path (Mac side)

### Caveats

- All numbers self-reported (X posts); no independent replication in this wiki
- Ewald/SpinorStack/Ewald-v3 terms have no public code or paper — only the table
- γ_min schedule unpublished; Loxo-Rel is a clarification, not a released method
- TurboKV numbers are the most credible sub-claim (public code + dataset + specific hardware receipt) but still single-source
- TCQ decode complexity claims (O(1) sliding window) are checkable from the public repo

## Offline Code Excerpts — Quantization Primitives (verbatim)

### QuaRot: orthogonal rotation for quantization incoherence

Verbatim excerpt from [`spcl/QuaRot`](https://github.com/spcl/QuaRot) — `fake_quant/rotation_utils.py` @ `main`, fetched 2026-12-28.
QR-based random orthogonal matrix (sign-corrected), then `W ← W·Q` folded into embeddings and attention projections — the incoherence preprocessing this page's Hadamard/Lloyd-Max pipeline generalizes.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
def random_orthogonal_matrix(size, device):
    """
    Generate a random orthogonal matrix of the specified size.
    First, we generate a random matrix with entries from a standard distribution.
    Then, we use QR decomposition to obtain an orthogonal matrix.
    Finally, we multiply by a diagonal matrix with diag r to adjust the signs.
    
    Args:
    size (int): The size of the matrix (size x size).
    
    Returns:
    torch.Tensor: An orthogonal matrix of the specified size.
    """
    torch.cuda.empty_cache()
    random_matrix = torch.randn(size, size, dtype=torch.float64).to(device)
    q, r = torch.linalg.qr(random_matrix)
    q *= torch.sign(torch.diag(r)).unsqueeze(0)
    return q

def get_orthogonal_matrix(size, mode, device=utils.DEV):
    if mode == 'random':
        return random_orthogonal_matrix(size, device)
    elif mode == 'hadamard':
        return random_hadamard_matrix(size, device)
    else:
        raise ValueError(f'Unknown mode {mode}')

    

def rotate_embeddings(model, Q: torch.Tensor) -> None:
    # Rotate the embeddings.
    model_type = model_utils.model_type_extractor(model)
    for W in model_utils.get_embeddings(model, model_type):
        dtype = W.weight.data.dtype
        W_ = W.weight.data.to(device=utils.DEV, dtype=torch.float64)
        W.weight.data = torch.matmul(W_, Q).to(device="cpu", dtype=dtype)
```

### KIVI: asymmetric group quantizer with straight-through backward

Verbatim excerpt from [`jy-yuan/KIVI`](https://github.com/jy-yuan/KIVI) — `models/utils_quant.py` @ `main`, fetched 2026-12-28.
Per-group min/max asymmetric quantization; backward passes gradients straight through (STE). This is the KV-cache quantizer referenced in §5 prior work.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
class AsymGroupedQuantizer(torch.autograd.Function):
    @staticmethod
    def forward(ctx, input, clip_val, num_bits, group_size, prec_map_indices=None):
        ctx.save_for_backward(input, clip_val)
        # input = torch.clamp(input, clip_val[0], clip_val[1])
        # input = torch.where(input < clip_val[1], input, clip_val[1])
        # input = torch.where(input > clip_val[0], input, clip_val[0])
        # NOTE: dynamic scaling (max_input).

        bs, seqlen, d = input.shape
        num_groups = d // group_size
        if num_groups * group_size != input.shape[-1]:
            raise ValueError("group_size should be a factor of the last dimension size")


        input_in_groups = input.view(bs, seqlen, num_groups, group_size)

        #####
        # input_in_groups_cpy = input_in_groups.clone().detach()
        #####

        mx, mn = input_in_groups.max(dim=-1)[0], input_in_groups.min(dim=-1)[0]
        mx, mn = mx.unsqueeze(-1), mn.unsqueeze(-1)

        scale = (mx - mn) / (2 ** num_bits - 1)
        input_in_groups = (input_in_groups - mn) / scale
        input_in_groups = F.relu(input_in_groups)
        rounded_input_in_groups = input_in_groups.round_()
        dequantized_input_in_groups = rounded_input_in_groups * scale + mn

        #####
        # if prec_map_indices is not None:
        #     _, num_heads, _ = prec_map_indices.shape
        #     for i in range(bs):
        #         for j in range(num_heads):
        #             for k in prec_map_indices[i, j]:
        #                 dequantized_input_in_groups[i, k, j, :] = input_in_groups_cpy[i, k, j, :]
        #####

        dequantized_input = dequantized_input_in_groups.view(bs, seqlen, -1)
        return dequantized_input
```

### KVQuant: NormalFloat simulated quantization with outlier handling

Verbatim excerpt from [`SqueezeAILab/KVQuant`](https://github.com/SqueezeAILab/KVQuant) — `quant/kvquant/simquant_module_quantizer.py` @ `main`, fetched 2026-12-28.
Dense-and-sparse NormalFloat quantization: outliers recentered to median, range normalized to [-1,1], rounded to nearest NormalFloat pole (`nf_lut`), outliers added back. The reference implementation for the NF4-style codebooks in §1.
Not vendored as a submodule (wiki policy); the excerpt plus the page text is enough to re-derive a fresh implementation offline.
Live status of all referenced repos: [[code-repos]].

```python
def quant_fn_nf(
    inp,
    bits=8,
    qchannel = -1,
    dynamicquantization=False,
    include_sparse=False,
    outlier_mask=None,
    maxval=-1,
    minval=-1,
    nf_lut=None
):
    """
    inp: weight/act values (2d matrix)
    bits: number of bits for quantization
    qchannel: which dimension to share scaling factors along
    dynamicquantization: whether to compute scaling factors / outlier thresholds online
    include_sparse: whether to use dense-and-sparse quantization
    outlier_mask: positions of outlier values
    maxval: upper outlier thresholds (if not dynamically computed)
    minval: lower outlier thresholds (if not dynamically computed)
    nf_lut: NormalFloat signpost values

    Performs simulated NormalFloat quantization
    """

    # set quantization threshold dynamically
    if dynamicquantization:
        if include_sparse:
            outliers = inp * outlier_mask
            median = torch.median(inp, dim=qchannel).values
            median = median.unsqueeze(qchannel)
            median_mask = median * outlier_mask

            # recenter using mean to avoid having outliers skew quant distribution
            tmp_inp = inp - outliers + median_mask
            maxval = torch.max(tmp_inp, dim=qchannel).values
            minval = torch.min(tmp_inp, dim=qchannel).values
        else:
            maxval = torch.max(inp, dim=qchannel).values
            minval = torch.min(inp, dim=qchannel).values

    # compute offset here:
    offset = (maxval + minval) / 2
    rangeval = (maxval - minval) / 2
    offset = offset.unsqueeze(qchannel)
    rangeval = rangeval.unsqueeze(qchannel)

    # subtract offset
    inp = inp - offset

    # need to handle outlier removal here due to issues with zeroing out non-outliers
    if include_sparse:
        outliers = inp * outlier_mask
        inp = inp - outliers

    #dividing by range to normalize to [-1,1]
    inp_scaled = inp / rangeval

    Q = round_to_nearest_pole_sim(inp_scaled.flatten(), nf_lut)
    qinp_out = Q.reshape(inp.shape).half().cuda()
    qinp_out = qinp_out * rangeval

    # add outliers back
    if include_sparse:
        qinp_out = qinp_out + outliers

    #shift by offset
    qinp_out = qinp_out + offset
    qinp_out = torch.nan_to_num(qinp_out, nan=0.0, posinf=0.0, neginf=0.0) #TODO: debug (shouldn't be necessary)

    return qinp_out
```

## Cross-References

- [[horizon-kv-tiered-offloading]] — complementary: tiered NVMe offloading (residency) vs quantization (bits); the two compose — TCQ-quantized cold blocks shrink HKV's O(T) NVMe footprint
- [[folded-kv-v2]] — Hadamard + KIVI-style quantization with verified Chan-Welford algebra (closest tinylab technique)
- [[fold-kv]] — monoid KV folding entity page
- [[flat-inference-monoid-fold]] — complementary lossless-ish folding direction
- [[integer-su2-spinor]] — spinor machinery for the SO(3) merge
- [[llg-and-living-bonds]] — LLG dynamics background
- [[mars-v4-spinor-othello-engine]] — same Cayley–Möbius S² core (Loxo-Rel overlap)
- [[banded-swa]] — tinylab window mechanism (TCQ would quantize its KV)
- [[selective-attention]] — attention-side compression alternative
- [[cirnosad]] — spinor ecosystem entity (Helion/Solis adjacency unverified)

## References

1. Ainslie et al., GQA, EMNLP 2023 — https://arxiv.org/abs/2305.13245
2. Liu et al., KIVI, ICML 2024 — https://arxiv.org/abs/2402.02750 — https://github.com/jy-yuan/KIVI
3. Hooper et al., KVQuant, NeurIPS 2024 — https://arxiv.org/abs/2401.18079 — https://github.com/SqueezeAILab/KVQuant
4. Ashkboos et al., QuaRot, NeurIPS 2024 — https://arxiv.org/abs/2404.00456 — https://github.com/spcl/QuaRot
5. Zandieh et al., TurboQuant, ICLR 2026 — https://arxiv.org/abs/2504.19874
6. Yang et al., Orthogonal Model Merging — https://arxiv.org/abs/2602.05943
7. Ye et al., Greedy Hadamard Alignment — https://arxiv.org/abs/2612.01389
8. Park, Scale-Weighted Lloyd-Max Codebooks — https://arxiv.org/abs/2612.18502
9. Lloyd 1982; Max 1960 (classic quantization)
10. @AIGuyAL KV table — https://x.com/AIGuyAL/status/2136937119268454661
11. @6uplabs Loxo-Rel clarification — https://x.com/6uplabs/status/2136891243288207548
12. Helion — https://github.com/Vibin6up/Helion · Solis — https://github.com/Vibin6up/Solis
13. @Xero_vrc TurboKV 1M results — https://x.com/Xero_vrc/status/2136921988589359253
14. spiritbuun TCQ dataset/paper — https://huggingface.co/datasets/spiritbuun/turboquant-tcq-kv-cache — https://github.com/spiritbuun/llama-cpp-turboquant-cuda