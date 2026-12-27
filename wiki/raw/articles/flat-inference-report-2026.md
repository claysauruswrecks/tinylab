---
source_url: https://x.com/whyarethis/status/2136571946267799797 ; https://github.com/project-89/llama.cpp-fold ; https://github.com/project-89/coherence-llm ; https://github.com/project-89/Foundation
ingested: 2026-12-27
sha256: 0496176c72efeec730d26940470cee51967b0e457f9cc34809885158fa1e2bc2
---

# Flat Inference: Geometric Binary-Counter Monoid KV-Cache Folding for Constant-Memory Long-Context LLM Inference

**Report generated for Hermes agent llm-wiki ingestion.**  
**Primary sources:** @whyarethis (Parzival / project-89), screenshots of formal mathematics, project-89 repositories (llama.cpp-fold, coherence-llm, Foundation), and the December 2025–2026 X thread starting from “Merry Christmas. Flat inference.”  
**Goal:** Enable independent local research and implementation of training-free, RoPE-compatible, reversible long-context KV virtual memory for frontier local AI systems.

## 1. Overview and Core Claim

Standard transformer KV caches grow linearly with sequence length \(T\), dominating memory and bandwidth during decode. Flat inference (also called Fold-KV / MonoidFoldCache) keeps the *active* accelerator-resident KV at size \(W + O(\log T)\), where \(W\) is a fixed exact sliding window (typically 256–512 tokens). Older context is aggregated into a logarithmic number of octave-aged summary bins via an additive binary-counter (log-structured merge) monoid. 

When a query requires buried detail, a host-side cold mirror is indexed (currently cosine / planned SphericalIVF or 3-bit KIVI + pre-RoPE IR radar); matching spans are unfolded back into the hot ring and their exact moments are subtracted from the owning bin via the monoid inverse. Lossy mode alone drops arbitrary needles; the reversible path recovers them verbatim up to at least 128k tokens in published receipts.

Verified live (Apple M1 Max, Gemma 4 26B-A4B Q4_0): 1 048 576 tokens, flat ~14.50 GiB RSS, 422 t/s prefill / 40.1 t/s decode with 12 bins (lossy). With `--fold-unfold`, 100 % buried-passkey recovery at 16k/64k/128k (host mirror is \(O(T)\)).

**Honest boundary (authors’ own statement):** This is *not* a magic general \(O(1)\) KV cache. Lossy folding drops needles; reversible recovery requires the cold archive. Hybrid models (e.g., Gemma 4 with native SWA layers) only fold the global-attention subset.

## 2. Mathematical Formalization

Tokens are treated as rotational directions in \(SO(d)\). The core rotation operator is the standard RoPE block-diagonal form:

\[
R(p) := \bigoplus_{m=1}^{d/2}
\begin{pmatrix}
\cos(p\theta_m) & -\sin(p\theta_m)\\
\sin(p\theta_m) & \cos(p\theta_m)
\end{pmatrix}
\in SO(d).
\]

Pre-rotated vectors \(q^{(0)} := R(-t)q\), \(k^{(0)} := R(-j)k\) allow relative rotations to preserve (or approximate) inner products inside bins.

The attention-like output aggregates a local exact window \(\mathcal{H}_t\) plus selected summary bins \(\mathcal{U}_t = \bigcup b\):

\[
y_t = \frac{1}{Z_t}\Biggl(
\sum_{j\in\mathcal{H}_t\cup\mathcal{U}_t}
\exp\Bigl(\tfrac{1}{\sqrt{d}}\langle R(\hat{p}_i(t))q_i^{(0)}, R(\hat{p}_i(j))k_j^{(0)}\rangle\Bigr)\hat{v}_j
+
\sum_{b\in\mathcal{M}_t}
m_b\exp(\ldots + \Delta_b)\bar{v}_b
\Biggr).
\]

Bin selection is a quality-aware argmax over candidate octave sets \(\mathcal{C}_t\) (block size \(B\), window \(W_B\)):

\[
\mathcal{B}_t = \arg\max_{\mathcal{B}\subseteq\mathcal{C}_t,\,|\mathcal{B}|=\min(k,|\mathcal{C}_t|)}
\sum_{b\in\mathcal{B}}\max_g\langle q_{t,g}^{(0)}, \Pi_B Q_4(\|u\|_b\hat{u}_b)\rangle.
\]

The monoid aggregates moments (mean, second-moment curvature, \(+\log(\text{mass})\)) under power-of-two carry. Unfold performs exact moment subtraction:

\[
\text{bin}_{\text{updated}} = \text{bin}_{\text{old}} - \sum_{\text{span}} \text{moment}(x_i),
\quad
\text{bin_log_mass}[b] \leftarrow -\infty.
\]

The denser second screenshot contains residual/norm bounds, KL-style terms, SETH implications for unstructured exact reconstruction, SHA-256 content addressing, and SVD/projections—serving as the formal spine for approximation quality and hardness of naïve alternatives.

Lean 4 machine-checked proofs (0 sorry) live in project-89/Foundation (FlatFoldRuntime, NestedFoldComplexity, FoldCoreVirtualMemoryLaws, etc.).

## 3. Two Distinct Engines (Do Not Conflate)

| Property                  | Engine A: FoldKVCache (coherence-llm M7+M8)                  | Engine B: MonoidFoldCache + llama.cpp-fold                  |
|---------------------------|-------------------------------------------------------------|-------------------------------------------------------------|
| Hot active KV             | Exact sinks + window + top-k unfolded blocks               | Exact window \(W\) + \(\le\lfloor\log_2 M\rfloor+1\) monoid bins |
| Monoid / moment subtract  | No                                                          | Yes (+log(mass), exact inverse)                             |
| Cold storage              | 3-bit KIVI group-64 + 4-bit pre-RoPE IR centroid / SphericalIVF | FP16 host mirror (current); roadmap 3-bit KIVI             |
| Needle recovery           | Paged virtual memory + rebase_positions                    | Host cosine index + exact span re-upload + bin suppression |

## 4. Implementation Artifacts

- **C++/Metal/CUDA runtime (MIT):** https://github.com/project-89/llama.cpp-fold (branch `fold-kv`).  
  Key files: `src/llama-fold-state.h` (monoid state + inverse math), `src/llama-kv-cache-fold.*` (ISWA global-layer folding, BLAS index).  
  Flags: `--fold-kv`, `--fold-exact-window`, `--fold-unfold`, `--fold-unfold-tau`, `--fold-unfold-span`, `--fold-rung` (floor / c3l).

- **Python reference (Apache-2.0):** https://github.com/project-89/coherence-llm  
  `coherence_llm.memory.MonoidFoldCache`, `attach_monoid_fold(...)`. Audited on Qwen3, Llama-3, Gemma 4, DeepSeek-V2-Lite MLA.

- **Formal spine:** https://github.com/project-89/Foundation (Lean 4, 0 sorry). Related geometry in platonic-manifolds.

Live receipts: 1 M tokens on M1 Max (14.50 GiB flat, 12 bins); 100 % passkey at 128k with unfold; PG-19 NLL audits; zero NaN/Inf.

## 5. Prior and Related Work

**Token eviction / heavy-hitter / recency**  
- H2O (Zhang et al., 2023) — Heavy-Hitter Oracle.  
- SnapKV (Li et al., 2024) — Observe end-of-prompt attention to select salient tokens.  
- StreamingLLM (Xiao et al., 2024) — Attention sinks + sliding window.  
- PyramidKV, TOVA, etc.

**Quantization**  
- KIVI (Liu et al., 2024) — Asymmetric 2-bit / group quantization for KV.  
- KVQuant, TurboQuant, GEAR, 4-bit KIVI compositions.

**Merging / folding / cross-layer**  
- Context Folding (Harris, Zenodo 2026) — Keep one real token + integer count per group; document-calibrated scalar; 6.7–8× compression, outperforms H2O-Q4 on M4C/RULER. https://zenodo.org/records/25174623  
- VFold (2026) — Symmetry-aware cross-layer value-cache alignment via CCA / permutations folded into weights; composes with KIVI + ThinK.  
- CommonKV, CaM, and other merge-based methods.

**Architectural**  
- Multi-head Latent Attention (MLA, DeepSeek) — Compact latent + separate positional key.  
- GQA / MQA, CLA (cross-layer attention sharing, used in Gemma 4).  
- Linear / hybrid attention (Mamba, RWKV, Gated DeltaNet, etc.) — Fixed-size recurrent state.

**Agent / long-horizon context management**  
- Context-Folding + FoldGRPO (Sun et al., ByteDance Seed, 2025) — Procedural branch-and-fold for agents; 10× smaller active context. arXiv:2510.11967  
- ReFold (2026) — Training-free reversible inter-turn rendering-layer folding.

**Surveys & Awesome lists**  
- Turing Post “16 KV Cache Compression Methods (2019–2026)”.  
- Awesome-KV-Cache-Management / Awesome-KV-Cache-Compression (multiple GitHub repos).  
- “Breaking the Memory Wall” survey (SSRN 2026).  
- Chinese Journal of Computer Research and Development survey (2026).

**RoPE-compatible rotation / phase preservation**  
Related to work on avoiding averaging of rotary keys (explicitly contrasted in Context Folding) and rotation-based outlier redistribution (QuaRot, SpinQuant, RotateKV).

## 6. Open Research Directions for Local Agents

1. **Index upgrade** — Replace linear BLAS cosine with SphericalIVF, HNSW, or 3-bit KIVI + clean pre-RoPE IR radar for sub-linear lookup.  
2. **Multi-sequence / YaRN / slot save-restore** — Currently fail-closed; needed for production serving.  
3. **Composition** — Stack with KIVI quantization, MLA, speculative decoding, or hybrid SWA models.  
4. **Formalization** — Extend Lean proofs for residual bounds, SETH implications, and monoid inverse correctness under quantization.  
5. **Needle / RULER / multi-needle scaling** — Publish full tables beyond 128k; characterize the lossy–reversible Pareto frontier.  
6. **Geometry** — Deeper integration with SO(d) / Platonic manifold techniques from project-89/platonic-manifolds.  
7. **Hardware** — Metal / CUDA / Triton kernels for monoid update and unfold; cold-tier offload to host RAM or SSD.

## 7. Primary Reflinks

- X origin: https://x.com/whyarethis/status/2136571946267799797 (“Merry Christmas. Flat inference.”) and follow-up posts.  
- Runtime: https://github.com/project-89/llama.cpp-fold  
- Python library: https://github.com/project-89/coherence-llm  
- Formal proofs: https://github.com/project-89/Foundation  
- Context Folding PDF: https://zenodo.org/records/25174623  
- Context-Folding agent paper: https://arxiv.org/abs/2510.11967  
- VFold: arXiv:2610.12338  
- KIVI, SnapKV, H2O, StreamingLLM, MLA — standard citations in the Awesome lists above.

Local agents can clone the repositories, run the M1/M-series or CUDA receipts, inspect the monoid inverse in `llama-fold-state.h`, and extend the Lean spine. The mathematics and code are open; the remaining work is engineering composition, indexing, and rigorous long-context evaluation.
