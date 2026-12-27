---
title: Flat Inference — Geometric Binary-Counter Monoid KV-Cache Folding
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [kv-cache, long-context, monoid, rope, binary-counter, lsmt, reversible-compression, cold-mirror, lean-verification, project-89, whyarethis, memory-compression, attention]
sources: [raw/articles/flat-inference-report-2026.md, raw/articles/flat-inference-screenshot-analysis-2026.md]
confidence: medium
related: [fold-kv, folded-kv-v2, whyarethis, platonic-manifold, banded-swa, composition-model]
---

# Flat Inference — Geometric Binary-Counter Monoid KV-Cache Folding

Training-free, RoPE-compatible, reversible long-context KV virtual memory. Keeps active accelerator-resident KV at $W + O(\log T)$ where $W$ is a fixed exact sliding window (typically 256–512 tokens) and older context aggregates into a logarithmic number of octave-aged summary bins via an additive binary-counter (LSM-style) monoid.

**Authors:** @whyarethis (Parzival) / project-89  
**Origin thread:** https://x.com/whyarethis/status/2136571946267799797 ("Merry Christmas. Flat inference.")  
**Runtime (C++/Metal/CUDA, MIT):** https://github.com/project-89/llama.cpp-fold (branch `fold-kv`)  
**Python reference (Apache-2.0):** https://github.com/project-89/coherence-llm  
**Formal proofs (Lean 4, 0 sorry):** https://github.com/project-89/Foundation  
**Companion analysis:** `raw/articles/flat-inference-screenshot-analysis-2026.md` (dense mathematical spine from screenshots)

This page documents the **formal mathematical layer**. For the system-level overview see [[fold-kv]]; for ChezRD's formula revision see [[folded-kv-v2]].

## Core Claim

Standard transformer KV caches grow linearly with $T$, dominating decode memory and bandwidth. Flat inference:

- **Hot tier:** exact window $W$ + $\le \lfloor\log_2 M\rfloor + 1$ monoid bins → active KV $W + O(\log T)$
- **Cold tier:** host-side mirror (currently FP16 cosine index; roadmap 3-bit KIVI / SphericalIVF / pre-RoPE IR radar)
- **Unfold ("sample the tail"):** on query match, re-upload exact $\pm N$ span into hot ring, subtract its moments from the owning bin via the monoid inverse, drive bin log-mass to $-\infty$ (no double-counting)
- **Reversibility:** lossy mode alone drops arbitrary needles; the reversible path recovers them verbatim up to at least 128k tokens in published receipts

**Honest boundary (authors' own statement):** not a magic general $O(1)$ KV cache. Lossy folding drops needles; reversible recovery requires the cold archive (which is $O(T)$). Hybrid models with native SWA layers (e.g., Gemma 4) only fold the global-attention subset.

## Mathematical Formalization

### Geometry: tokens as SO(d) rotations

$$R(p) := \bigoplus_{m=1}^{d/2}\begin{pmatrix}\cos(p\theta_m) & -\sin(p\theta_m)\\ \sin(p\theta_m) & \cos(p\theta_m)\end{pmatrix} \in SO(d)$$

Pre-rotated vectors $q^{(0)} := R(-t)q$, $k^{(0)} := R(-j)k$ let relative rotations preserve (or approximate) inner products inside bins. RoPE-style relative rotation is preserved within each bin.

### Attention-like aggregation

$$y_t = \frac{1}{Z_t}\Biggl(\sum_{j\in\mathcal{H}_t\cup\mathcal{U}_t}\exp\Bigl(\tfrac{1}{\sqrt{d}}\langle R(\hat{p}_i(t))q_i^{(0)}, R(\hat{p}_i(j))k_j^{(0)}\rangle\Bigr)\hat{v}_j + \sum_{b\in\mathcal{M}_t} m_b\exp(\ldots + \Delta_b)\bar{v}_b\Biggr)$$

where $\mathcal{H}_t$ = local exact window, $\mathcal{U}_t$ = selected summary bins, $m_b$ = monoid mass (count / log-mass).

### Quality-aware bin selection (argmax over subsets)

$$\mathcal{B}_t = \arg\max_{\mathcal{B}\subseteq\mathcal{C}_t,\,|\mathcal{B}|=\min(k,|\mathcal{C}_t|)}\sum_{b\in\mathcal{B}}\max_g\langle q_{t,g}^{(0)}, \Pi_B Q_4(\|u\|_b\hat{u}_b)\rangle$$

$\mathcal{C}_t$ = candidate octave bins with binary-counter layout ($s_t = S + b_t B$, block size $B$, window $W_B$).

### Monoid structure

The monoid aggregates moments (mean, second-moment curvature, $+\log(\text{mass})$) under power-of-two carry. When a bin fills, it folds into the next higher octave via monoid addition. Active bin count stays $\lfloor\log_2 T\rfloor + 1$. The monoid has an inverse: exact moment subtraction on unfold:

$$\text{bin}_{\text{updated}} = \text{bin}_{\text{old}} - \sum_{\text{span}}\text{moment}(x_i), \qquad \text{bin\_log\_mass}[b] \leftarrow -\infty$$

Local window $\mathcal{H}_t = [0,\min(S,t+1))\cup[s_t,t]$ plus logarithmic global bins yields flat memory $W + O(\log T)$.

### Formal analysis layer (second screenshot / Foundation proofs)

- Reconstruction/residual norms $\|\hat{N}-Dz\|_2 + E + E_D\|z\|_2 + \ldots$ and KL-style terms $\rho_* = \mathbb{E}_{p_{0,4}}(e^t-1-t) = \exp(D_{\mathrm{KL}}) - 1$
- SETH implication: $(\Pr[\|\hat{y}-y\|_2\le\epsilon\|y\|_2] \wedge t_{\mathrm{dec}}=O(n^{1-\kappa})) \implies \neg\mathrm{SETH}$ — unstructured exact reconstruction / naïve long-context matching is hard under the Strong Exponential Time Hypothesis, so structured monoid + selective unfold is the efficient route
- SHA-256 content addressing ($\chi = \mathrm{SHA256}[\mathrm{hdr}\|K\|V]$), SVD/projections for bin quality
- Sampling/Bernoulli/covariance terms bounding folded-summary variance and buried-span retrieval probability
- Lean 4 machine-checked proofs (0 sorry) in project-89/Foundation: `FlatFoldRuntime`, `NestedFoldComplexity`, `FoldCoreVirtualMemoryLaws`, etc.

## Two Distinct Engines (Do Not Conflate)

| Property | Engine A: FoldKVCache (coherence-llm M7+M8) | Engine B: MonoidFoldCache + llama.cpp-fold |
|----------|---------------------------------------------|--------------------------------------------|
| Hot active KV | Exact sinks + window + top-k unfolded blocks | Exact window $W$ + $\le\lfloor\log_2 M\rfloor+1$ monoid bins |
| Monoid / moment subtract | No | Yes (+log(mass), exact inverse) |
| Cold storage | 3-bit KIVI group-64 + 4-bit pre-RoPE IR centroid / SphericalIVF | FP16 host mirror (current); roadmap 3-bit KIVI |
| Needle recovery | Paged virtual memory + rebase_positions | Host cosine index + exact span re-upload + bin suppression |

## Implementation Artifacts

- **Runtime flags:** `--fold-kv`, `--fold-exact-window`, `--fold-unfold`, `--fold-unfold-tau`, `--fold-unfold-span`, `--fold-rung` (floor / c3l)
- **Key files:** `src/llama-fold-state.h` (monoid state + inverse math), `src/llama-kv-cache-fold.*` (ISWA global-layer folding, BLAS index)
- **Python API:** `coherence_llm.memory.MonoidFoldCache`, `attach_monoid_fold(...)` — audited on Qwen3, Llama-3, Gemma 4, DeepSeek-V2-Lite MLA

## Verified Live Receipts

Apple M1 Max, Gemma 4 26B-A4B Q4_0:
- 1,048,576 tokens, flat ~14.50 GiB RSS
- 422 t/s prefill / 40.1 t/s decode with 12 bins (lossy)
- With `--fold-unfold`: 100% buried-passkey recovery at 16k/64k/128k (host mirror is $O(T)$)
- PG-19 NLL audits; zero NaN/Inf

(Consistent with numbers already recorded in [[fold-kv]] and [[whyarethis]].)

## Prior and Related Work

**Token eviction / heavy-hitter / recency:** H2O (Zhang et al. 2023), SnapKV (Li et al. 2024), StreamingLLM (Xiao et al. 2024 — attention sinks + sliding window), PyramidKV, TOVA.

**Quantization:** KIVI (Liu et al. 2024 — asymmetric 2-bit/group), KVQuant, TurboQuant, GEAR, 4-bit KIVI compositions.

**Merging / folding / cross-layer:**
- Context Folding (Harris, Zenodo 2026) — one real token + integer count per group; 6.7–8× compression, outperforms H2O-Q4 on M4C/RULER (https://zenodo.org/records/25174623)
- VFold (arXiv:2610.12338) — symmetry-aware cross-layer value-cache alignment via CCA/permutations folded into weights; composes with KIVI + ThinK
- CommonKV, CaM, other merge-based methods

**Architectural:** MLA (DeepSeek), GQA/MQA, CLA (cross-layer attention sharing, used in Gemma 4), linear/hybrid attention (Mamba, RWKV, Gated DeltaNet).

**Agent / long-horizon context:** Context-Folding + FoldGRPO (Sun et al., ByteDance Seed 2025, arXiv:2510.11967 — procedural branch-and-fold, 10× smaller active context), ReFold (2026 — training-free reversible inter-turn folding).

**RoPE-compatible rotation:** QuaRot, SpinQuant, RotateKV (rotation-based outlier redistribution); Context Folding explicitly contrasts avoiding rotary-key averaging.

**Surveys:** Turing Post "16 KV Cache Compression Methods (2019–2026)"; Awesome-KV-Cache-Management / Awesome-KV-Cache-Compression; "Breaking the Memory Wall" survey (SSRN 2026).

## Open Research Directions (from source)

1. **Index upgrade:** linear BLAS cosine → SphericalIVF / HNSW / 3-bit KIVI + pre-RoPE IR radar for sub-linear lookup
2. **Multi-sequence / YaRN / slot save-restore:** currently fail-closed; needed for production serving
3. **Composition:** stack with KIVI quantization, MLA, speculative decoding, hybrid SWA models
4. **Formalization:** extend Lean proofs for residual bounds, SETH implications, monoid inverse correctness under quantization
5. **Evaluation:** needle / RULER / multi-needle tables beyond 128k; characterize lossy–reversible Pareto frontier
6. **Geometry:** deeper integration with SO(d) / Platonic manifold techniques ([[platonic-manifold]] shares the project-89 lineage)
7. **Hardware:** Metal / CUDA / Triton kernels for monoid update and unfold; cold-tier offload to host RAM or SSD

## tinylab Relevance Assessment

### Potential Integration Points

1. **Direct comparison target for banded SWA:** [[banded-swa]] and [[composition-model-gradient-flow-fixes|CompositionModel]]'s context-extension path can be benchmarked against Fold-KV's $W + O(\log T)$ receipts on identical workloads (needle/RULER).
2. **Chan-Welford connection:** [[folded-kv-v2]] already verified Chan pairwise merge/downdate to 1e-16 — the monoid inverse here is the same algebra at the cache level. tinylab's existing verification work transfers.
3. **Multipole bins identity:** [[whyarethis]] notes Fold-KV bins = SpinorMind multipoles = cumulant summary of the past; MonoidFold (floor) is algebraically identical to coherence-damped K-Attention (first-order cumulant lower bound).
4. **Cold-tier design pattern:** FP16 host mirror + cosine index → planned KIVI/SphericalIVF is a concrete template for tinylab CPU-native inference (AMX) with host-resident cold KV.
5. **Deployment hold awareness:** [[fold-kv]] records three runtime defects (position scaling, rollback, model support) — do not treat as production-ready without re-audit.

### Validation Recommendations

1. Clone `project-89/llama.cpp-fold` (branch `fold-kv`); inspect `llama-fold-state.h` monoid inverse
2. Run M1/CUDA receipts; reproduce 1M-token flat RSS and passkey recovery figures
3. Audit Lean spine (Foundation: FlatFoldRuntime, FoldCoreVirtualMemoryLaws) — 0 sorry claim checkable
4. Benchmark against tinylab banded SWA on needle/RULER workloads
5. Test composition with KIVI quantization (Engine A cold-storage path)

### Caveats

- Cold mirror is $O(T)$ — "flat" applies only to the hot tier
- Hybrid SWA models only fold the global-attention subset
- Multi-sequence / YaRN currently fail-closed
- Lean proofs not independently audited here; empirical receipts are author-reported

**Confidence:** MEDIUM — live receipts and open-source runtime exist (checkable), formal layer claimed machine-checked, but no independent replication recorded in this wiki yet.

## Cross-References

- [[fold-kv]] — system-level entity page (multipole binning, lossy vs reversible, performance)
- [[folded-kv-v2]] — ChezRD revision (base-2 exponent, Hadamard rotation, 1-bit retrieval, Chan-Welford)
- [[whyarethis]] — author entity page (project-89 ecosystem)
- [[platonic-manifold]] — companion project-89 geometry work (same Foundation Lean spine)
- [[banded-swa]] — tinylab's current context-window mechanism (comparison target)
- [[composition-model-gradient-flow-fixes]] — tinylab model where Fold-KV could be tested for context extension
- [[multipole-bins]] — cumulant summary objects (same algebra)
- [[folded-kv-v2]] — Chan-Welford merge/downdate verification results (2e-16 / 1e-13 agreement)
- [[extreme-kv-compression-gqa-tcq]] — complementary lossy direction: quantization (TCQ/Lloyd-Max) instead of folding; the two compose (fold old context, quantize the hot window)

## References

- X origin: https://x.com/whyarethis/status/2136571946267799797 and follow-ups (incl. https://x.com/whyarethis/status/2136565382261719402)
- Runtime: https://github.com/project-89/llama.cpp-fold (branch `fold-kv`, FOLD_RUNTIME_README.md)
- Python: https://github.com/project-89/coherence-llm
- Proofs: https://github.com/project-89/Foundation
- Context Folding: https://zenodo.org/records/25174623
- FoldGRPO: https://arxiv.org/abs/2510.11967
- VFold: arXiv:2610.12338