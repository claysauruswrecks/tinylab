---
title: Platonic Manifold
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [representation-alignment, spherical-geometry, coupled-oscillators, nematic-lohe, coherence-capital, procrustes, nystrom, zero-nn, lean-verification, embedding-geometry, contrastive-learning, causal-steering, prh]
sources: [raw/articles/platonic-manifold-sharpe-2026.md]
confidence: medium
status: preliminary/exploratory (machine-checked math: Lean 4, 209 nodes / 300 theorems-lemmas, 0 sorry; adversarial audits with falsification ledger)
---

# Platonic Manifold

Constructive test of whether shared geometric structure in language model embeddings pre-exists in English co-occurrence statistics — rather than being an artifact of neural architectures and gradient descent. Zero-neural-network, zero-backprop, CPU-only analytical baseline.

**Author:** Michael Sharpe (Project 89 / Green Loom Association), December 2026  
**Paper:** https://coherence.greenloom.org/papers/the-platonic-manifold.pdf  
**Lab exposition:** https://coherence.greenloom.org/labs/the-platonic-manifold/  
**Code + proofs:** https://github.com/project-89/platonic-manifolds (zero_nn library, Lean 4 formalizations, papers 0–11, audits)  
**Source thread:** X status 2133970951713005731

## Core Hypothesis

> **Theorem-side counterpart (added 2026-12-27):** [[jepa-symplectic-efficiency]] covers Balestriero & LeCun's Platonic Representation Theorem ([2610.39302](https://arxiv.org/abs/2610.39302)) — JEPA minimizers on good views coincide up to rotation under idealized conditions; the two pages triangulate PRH from opposite directions (constructive zero-NN baseline vs proven theorem).

Two competing explanations of the Platonic Representation Hypothesis (PRH; Huh et al., arXiv:2405.07987) — independently trained networks converge to shared representations:

- **Hypothesis A (architectural/optimization convergence):** models invent similar geometries from shared inductive biases and training dynamics.
- **Hypothesis B (Platonic Manifold):** a natural relational equilibrium already sits in the co-occurrence structure of language; neural models discover and refine it.

This work tests B constructively: build the geometry purely from English text statistics via physics (coupled unit-norm oscillators on $\mathbb{S}^{D-1}$), then rotate it into frozen neural models via a single closed-form orthogonal Procrustes alignment (Plato's Key style, Cheng et al., arXiv:2612.33762).

## Methodology

### Coupling Matrix
- Train-only corpus → symmetric co-occurrence matrix $W$ (windowed counts, shifted-PPMI $X_{uv} = \log \frac{p(u,v)}{p(u)p(v)} + \epsilon$ or TF-IDF style)
- Degree-normalize: sparse coupling $\tilde{K} = D^{-1} W D^{-1}$
- Bipartite Jordan–Wielandt structure for large vocabularies (e.g., 50,257 tokens)
- **No Wikipedia required** for core map (zero Wikipedia in core ablations)

### Nematic Lohe / Coupled Spherical Oscillators
$N$ unit-norm oscillators $Z = [z_1, \dots, z_N]^\top \in (\mathbb{S}^{D-1})^N$. Free energy combines attractive coupling with nematic (quadrupole) anti-crowding:

$$F(Z) = \frac12 \operatorname{Tr}(Z \tilde{K} Z^\top) + \frac{\gamma_{\rm nem}}{4N} \|Z Z^\top - I_N\|_F^2$$

Projected spherical flow (Lohe-type; related to higher-dimensional Kuramoto/Lohe):

$$\dot{z}_i = \Pi_{T_{z_i}\mathbb{S}^{D-1}}\Bigl(\sum_j \tilde{K}_{ij} z_j - \gamma_{\rm nem} \sum_m (z_i^\top z_m) z_j \Bigr)$$

Equilibria spontaneously form semantic clusters. Spectral/Nyström solver gives scalable coordinates. 512-D map from 300M tokens: minutes on CPU.

### Coherence Capital (Governing Objective)
Scale-invariant objective unifying neighbor agreement with diversity:

$$C_p(Z) = I_\phi(Z) \cdot \mathrm{PR}(Z)^p, \quad I(Z) = \langle \tilde{K}, ZZ^\top \rangle, \quad \mathrm{PR}(Z) = \frac{N^2}{F(Z)}$$

(canonical $p=1$ or $0.5$). Log-gradient ascent → self-tuning $\gamma$, no free knobs, invariant under $K \to cK$ (residual $\le 1.2 \times 10^{-15}$ under million-fold rescaling).

### Algebraic Unification
Five classical recipes collapse algebraically to a single family governed by $C_p$:
1. Spherical InfoNCE contrastive learning (second-order expansion of spherical exponential kernel = constant + mean + nematic terms; quadratic term is exactly the reciprocal of Coherence Capital's diversity measure; numerical residual $\le 2.22 \times 10^{-16}$)
2. Nematic Lohe (coupled spherical) oscillators
3. Higham nearest correlation matrices (Burer–Monteiro formulations)
4. Diffusion Maps / Nyström fixed points
5. Certain graph kernels / Fiedler water-filling equilibria

Lean 4 modules prove the exact identities: `ZeroNNFrontier.infonce_second_order_eq_mean_plus_nematic`, `CoherenceCapitalLohe.*`, `SpectralLoheNystromDuality.lean` — scale invariance, optimal dimension under stylized spectral models, Nyström self-tuning fixed points ($G(\gamma) = K$ at $\gamma = \operatorname{Tr}(K)/N$), optimal dimension $D^\star(T) = |\{k : \lambda_k^2 > \sigma^2 / T\}|$.

### Alignment and Steering
- Center + normalize → orthogonal Procrustes: $R^\star = \arg\min_{R \in O(D)} \sum_i \|R z_i - h_i\|_2^2$ (fit on calibration pairs, test on held-out)
- Steering: replace internal cue (e.g., Kyoto → Venice) at chosen layer (~25% depth), measure answer switch
- Controls: same-domain mismatched donors, Haar-random unit vectors, domain+type priors, k-means quantized versions
- Frozen-key Nyström/Sherman–Morrison updates: zero-drift insertion (recomputing SVD can flip signs and collapse alignment)

## Key Empirical Results (selected exact figures)

| Result | Value |
|--------|-------|
| GPT-2 token matching (300M tokens, 512D, 8000 calib / 2000 test) | **1,791/2,000 rank-1 (89.55%)**, 1,965/2,000 top-10 (98.25%) |
| Scaling (rank-1) | 584 (1M, 256D) → 1,736 (300M, 256D) → 1,791 (512D) |
| OpenAI sentence embeddings | 554/600 rank-1; 600/600 top-10 |
| Entity retrieval (5 frozen 7B–9B models, 900 calib / 388 test) | ~78.5% top-10 unredacted, ~66.4% redacted |
| Causal steering (5 models, greedy generation) | ~26.6% target vs ~1.9% wrong-name (256D); ~45.8% unredacted / 28.3% redacted at 768D |
| Steering controls | Same-domain null ~2.9%; Haar random ~3.7%; self-swap reference ~57% |
| Small-graph blindfolded steering | ~24.6% (ties k-means); with curated graph + clues ~52% |
| Insertion (600 sentences into 1,400 frozen anchors) | **0.17 ms average on CPU** (batch ~0.1s); full rebuild ~2.61s |
| Shuffle control (GPT-2 rank-1) | ~91.6% → 0.25% (global shuffle) |
| Random-vector average control | ~71% OpenAI rank-1 (isolates vocabulary overlap) |

Coherence Capital regimes: excessive attraction → one smeared block (~3.8 effective directions); balanced → clean topic tiles; forced equal directions → degraded matches.

## Mathematical Foundations

- Second-order spherical InfoNCE kernel average = constant + mean + nematic; quadratic matches Coherence Capital diversity reciprocal exactly
- Water-filling thresholds from spectral theory; Nyström self-tuning fixed points; optimal dimension formula above
- Scale invariance of $C_p$ under million-fold rescaling of $K$ (proven)
- **Layer-norm blocks proven incompatible with slices of reversible continuous flows** — transformers are not literally oscillators, yet their equilibria can coincide with the physical ones
- All negative controls and boundary conditions logged in Falsification Ledger

## Prior and Related Work

- **PRH:** Huh et al., arXiv:2405.07987 (ICML 2024) — CKA/mutual k-NN convergence across architectures, objectives, modalities
- **Plato's Key:** Cheng, Liu, Sul, Baig, Yau, Ré, arXiv:2612.33762 — centering + Procrustes + uniform scale transfers hidden states; median ~72.5% self-swap; transitive chaining ~97.9%; code: https://github.com/HazyResearch/platos-key
- **InfoNCE/contrastive:** Oord et al. (CPC, 2018); Wang & Isola (alignment + uniformity on sphere, 2020)
- **Spherical Kuramoto–Lohe:** Lohe, arXiv:2111.10963 (J. Phys. Complex. 2022); Lipton, Mirollo, Strogatz; nematic terms in active-matter literature
- **Spectral/diffusion:** Diffusion Maps (Coifman & Lafon), Nyström, graph Laplacians, Fiedler vectors, Higham nearest correlation matrices, Burg log-det
- **Procrustes:** Classical orthogonal Procrustes (Schönemann); modern representation alignment uses
- **Co-occurrence embeddings:** PMI/shifted-PPMI, word2vec, GloVe, spectral co-occurrence embeddings

## Implementation (zero_nn library)

Pure NumPy/SciPy. Provides: `solve_nematic_lohe`, `solve_coherence_capital_lohe`, `solve_burg_logdet_lohe`, `insert_online_nystrom` / frozen-bath, `fit_procrustes_orthogonal`, gauge transport, fiber-bundle utilities. Reproduction: `python papers/the_platonic_manifold/reproduce.py`. Lean 4 proofs in Foundation sibling repository.

### Local Agent Pipeline
1. Build sparse co-occurrence $\tilde{K}$ from any local corpus (or WikiText-103 style)
2. Run Coherence Capital / Nematic Lohe ascent or spectral solver → $Z$
3. Fit Procrustes $R$ on small calibration set of paired embeddings (any local model)
4. Steering: transform source point, insert at target layer, generate
5. Living insertion: anchors frozen, Nyström/Sherman–Morrison updates, sub-millisecond settle

All zero-NN, CPU-feasible for moderate vocabularies, produces reusable orthogonal key.

## Open Questions / Frontier Directions

- Residual gap decomposition: architecture-dependent vs data-volume vs width?
- Context-dependent geometry: fiber bundle or state-dependent coupling preserving algebraic identities?
- Multimodal Platonic manifolds (vision, audio, molecules, brain recordings) and cross-modal blind matching
- Stronger causal interventions (entity-level steering), dark-memory recovery with pure-physics coordinates
- Formal connection to transformer attention as directed Lohe fields; limits of continuous-flow obstruction
- Scaling laws for Coherence Capital vs neural loss; optimal $D^\star(T)$
- Online lifelong insertion without key drift at frontier vocabularies
- Non-English languages, code, structured domains; adversarial co-occurrence robustness

Negative results (domain hold-out collapse, redaction sensitivity, pooling artifacts, k-means ties on small graphs) are first-class constraints.

## tinylab Relevance Assessment

### Potential Integration Points

1. **Zero-NN embedding baseline:** Provides analytical baseline for tinylab embedding quality work — compare [[composition-model-gradient-flow-fixes]] or trained embeddings against pure-physics coordinates without training.
2. **Coherence Capital as training-free objective:** The $C_p$ objective (scale-invariant, self-tuning $\gamma$, no free knobs) could serve as a diagnostic for whether trained tinylab models have converged to text-statistics equilibrium.
3. **Sub-millisecond frozen-anchor insertion:** Nyström/Sherman–Morrison zero-drift updates connect to [[folded-kv-v2]] and streaming memory work — O(1) concept insertion behind frozen rotation key.
4. **Kuramoto/Lohe connection:** Extends [[kuramoto-hebbian-coupling]] from tinylab's section13/14 corpus into a formally Lean-verified setting; nematic (quadrupole) repulsion is a new mechanism for anti-crowding in embedding spaces.
5. **Procrustes alignment for model transfer:** Plato's Key + Coherence Capital give closed-form cross-model rotation — relevant if tinylab checkpoints need alignment across architectures without retraining.
6. **Lean 4 verification discipline:** 209 nodes / 300 theorems-lemmas / 0 sorry + falsification ledger is a model for [[component-verification]] rigor in tinylab's mathematical claims.

### Validation Recommendations

1. Clone repo; run `reproduce.py` on a small local corpus to verify the pipeline
2. Reproduce GPT-2 rank-1 retrieval figure on a tinylab-local tokenizer/corpus
3. Audit the Lean 4 modules for the InfoNCE↔Lohe identity (highest-leverage claim)
4. Test insertion latency claim (0.17 ms) on tinylab hardware
5. Compare Coherence Capital equilibrium against tinylab model embeddings via CKA/Procrustes
6. Treat negative controls (shuffle collapse 91.6%→0.25%, Haar random ~3.7%) as required reproduction targets

### Caveats

- **Status: preliminary/exploratory** per the source itself
- Lean-verified mathematics but empirical numbers are author-reported (no third-party replication yet)
- Steering rates (~25–46%) are substantially above nulls (~2–3%) but far from reliable control
- Domain hold-out collapse: the manifold does not transfer across domains without re-fitting

**Confidence:** MEDIUM — machine-checked math (Lean 4, 0 sorry) raises confidence in the algebraic unification claims; empirical performance numbers require independent reproduction.

## Cross-References

- [[kuramoto-hebbian-coupling]] — Kuramoto-style oscillator coupling in tinylab corpus (predecessor concept)
- [[integer-online-learning]] — Zero-drift update discipline parallel
- [[folded-kv-v2]] — Streaming/compressed KV memory connection
- [[composition-model-gradient-flow-fixes]] — Embedding quality verification parallel
- [[component-verification]] — Lean 4 formal verification methodology alignment
- [[snapping-activation]] — Discrete/stable state representation parallel
- [[zero-shock-growth]] — Stability-under-update theme
- [[hrm]] — Hierarchical representation comparison point

## References

- Sharpe, M. (2026). The Platonic Manifold. https://coherence.greenloom.org/papers/the-platonic-manifold.pdf
- Code/proofs: https://github.com/project-89/platonic-manifolds
- Huh et al. (2024). The Platonic Representation Hypothesis. arXiv:2405.07987
- Cheng et al. (2026). Plato's Key. arXiv:2612.33762; https://github.com/HazyResearch/platos-key
- Lohe (2022). Higher-order synchronization on the sphere. arXiv:2111.10963
- Oord, Li, Vinyals (2018). CPC (InfoNCE)
- Wang & Isola (2020). Alignment and Uniformity on the Hypersphere