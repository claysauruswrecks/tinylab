---
source_url: https://coherence.greenloom.org/papers/the-platonic-manifold/ ; https://github.com/project-89/platonic-manifolds
ingested: 2026-12-27
sha256: 1d42599ddb08240a941f2a9d92d32e41a85f89f9a733f8326bb8b793b908a46b
---

**The Platonic Manifold: Physics-Derived Semantic Geometry, Algebraic Unification of Relational Equilibria, and Zero-Neural-Network Alignment with Language Models**

**Metadata**  
- Primary source: Michael Sharpe (Project 89 / Green Loom Association), December 2026.  
- Companion materials: Lab exposition at https://coherence.greenloom.org/labs/the-platonic-manifold/; paper overview at https://coherence.greenloom.org/papers/the-platonic-manifold/; full PDF at https://coherence.greenloom.org/papers/the-platonic-manifold.pdf.  
- Code, proofs, and reproducible experiments: https://github.com/project-89/platonic-manifolds (zero_nn library, Lean 4 formalizations, papers 0–11, audits).  
- Related foundational works: Platonic Representation Hypothesis (Huh et al., arXiv:2405.07987); Plato’s Key (Cheng et al., arXiv:2612.33762 / Hazy Research).  
- Status: Preliminary/exploratory with machine-checked mathematics (Lean 4, 209 nodes / 300 theorems-lemmas, 0 sorry) and adversarial audits; results include negative controls and falsification ledger.

**1. Executive Summary**

The Platonic Manifold is a constructive test of whether a substantial portion of the shared geometric structure recovered by language models (up to orthogonal rotation) already exists as a pre-existing relational equilibrium in English co-occurrence statistics, rather than being solely an artifact of neural architectures and gradient descent. Using only a sparse, degree-normalized coupling matrix derived from plain-text co-occurrences (shifted-PPMI or TF-IDF style, zero Wikipedia in core ablations) and a system of coupled unit-norm oscillators on the hypersphere \(\mathbb{S}^{D-1}\), the method recovers maps that, after a single closed-form orthogonal Procrustes alignment (Plato’s Key style), match GPT-2 word embeddings at 1,791/2,000 held-out tokens rank-1 (89.55%; 98.25% top-10) on 300 million tokens in 512 dimensions, achieve near-perfect top-10 retrieval on held-out OpenAI sentence embeddings, and causally steer factual answers in five frozen 7B–9B models at rates substantially above matched nulls (roughly 25–46% target vs. ~2–3% wrong-domain or random controls, scaling with dimension and text volume). New points settle into a frozen-anchor bath in ~0.17 ms average on CPU via Nyström/frozen-key updates with zero drift.

Five classical recipes—spherical InfoNCE contrastive learning, Nematic Lohe (coupled spherical) oscillators, Higham nearest correlation matrices, Diffusion Maps / Nyström, and certain graph kernels—collapse algebraically to a single family governed by the scale-invariant Coherence Capital objective \(C_p(Z) = I_\phi(Z) \cdot \mathrm{PR}(Z)^p\). The mathematics is formalized in Lean 4. The work supplies a zero-neural-network, zero-backprop, CPU-only analytical baseline against which neural scaling, architecture effects, and multimodal extensions can be measured, while enabling practical sub-millisecond insertion of new concepts behind a frozen rotation key.

**2. Core Hypothesis**

The Platonic Representation Hypothesis (PRH; Huh, Cheung, Wang, Isola 2024, arXiv:2405.07987) observes that independently trained networks converge toward shared representations of data (measured by mutual k-NN, CKA, etc.), especially as scale increases across modalities. Plato’s Key (Cheng, Liu, Sul, Baig, Yau, Ré; arXiv:2612.33762) provides functional evidence: a closed-form map consisting of centering + orthogonal Procrustes rotation + uniform scale transfers factual hidden states between frozen LLMs, retaining a median ~72.5% of within-model self-swap accuracy and chaining transitively at ~97.9%.

This raises the decisive distinction:  
- Hypothesis A (architectural/optimization convergence): models invent similar geometries because of shared inductive biases and training dynamics.  
- Hypothesis B (Platonic Manifold / pre-existing geometry): a natural relational equilibrium already sits in the co-occurrence structure of language; neural models discover and refine it.

The Platonic Manifold tests B constructively by building the geometry purely from English text statistics via physics (coupled oscillators) and rotating the result into frozen neural models.

**3. Technical Methodology**

**Coupling matrix.** From a train-only corpus, construct a symmetric relational matrix \(W\) of co-occurrences (windowed counts, optionally shifted-PPMI \(X_{uv} = \log \frac{p(u,v)}{p(u)p(v)} + \epsilon\) or TF-IDF style). Degree-normalize to obtain the sparse coupling \(\tilde{K} = D^{-1} W D^{-1}\) (or analogous Laplacian-style forms). For large vocabularies (e.g., 50,257 tokens) a bipartite Jordan–Wielandt structure is used. No Wikipedia is required for the core map.

**Nematic Lohe / coupled spherical oscillators.** Place \(N\) unit-norm oscillators \(Z = [z_1, \dots, z_N]^\top \in (\mathbb{S}^{D-1})^N\). The free energy combines an attractive term from the coupling with a nematic (quadrupole) repulsion that resists crowding:

\[
F(Z) = \frac12 \operatorname{Tr}(Z \tilde{K} Z^\top) + \frac{\gamma_{\rm nem}}{4N} \|Z Z^\top - I_N\|_F^2
\]

Dynamics follow the projected spherical flow (Lohe-type on the sphere; related to higher-dimensional Kuramoto/Lohe models):

\[
\dot{z}_i = \Pi_{T_{z_i}\mathbb{S}^{D-1}}\Bigl(\sum_j \tilde{K}_{ij} z_j - \gamma_{\rm nem} \sum_m (z_i^\top z_m) z_j \Bigr)
\]

Equilibria spontaneously form semantic clusters (stars/galaxies, cells/genes, etc.). A spectral / Nyström solver provides scalable coordinates. Settling of a 512-dimensional map from 300 M tokens takes minutes on CPU; incremental insertion of new sentences into a frozen bath of 1,400 anchors averages 0.17 ms each.

**Coherence Capital.** The governing objective is the scale-invariant quantity

\[
C_p(Z) = I_\phi(Z) \cdot \mathrm{PR}(Z)^p, \qquad I(Z) = \langle \tilde{K}, ZZ^\top \rangle, \quad \mathrm{PR}(Z) = \frac{N^2}{F(Z)}
\]

(with canonical \(p=1\) or \(0.5\)). Log-gradient ascent yields a self-tuning \(\gamma\) with no free knobs and invariance under \(K \to cK\) (residual \(\le 1.2 \times 10^{-15}\) under million-fold rescaling). This unifies neighbor agreement with diversity (anti-crowding).

**Algebraic unification.** Second-order expansion of the spherical exponential kernel in InfoNCE equals a constant plus mean and nematic terms; the quadratic term is precisely the reciprocal of the diversity measure appearing in Coherence Capital (numerical residual \(\le 2.22 \times 10^{-16}\)). Theorems establish exact algebraic identity (up to the logarithmic loss exterior) among: second-order InfoNCE, Nematic Lohe, Burer–Monteiro nearest-correlation-matrix formulations, Diffusion Maps / Nyström fixed points, and certain graph-kernel / Fiedler water-filling equilibria. Lean 4 modules (e.g., `ZeroNNFrontier.infonce_second_order_eq_mean_plus_nematic`, `CoherenceCapitalLohe.*`, `SpectralLoheNystromDuality.lean`) prove scale invariance, optimal dimension under stylized spectral models, Nystrom self-tuning fixed points, and related results (209 nodes total).

**Alignment and steering.** Center and normalize, then solve the orthogonal Procrustes problem

\[
R^\star = \arg\min_{R \in O(D)} \sum_i \|R z_i - h_i\|_2^2
\]

(fit on a calibration set of pairs; test pairs held out). The resulting rotation (Plato’s Key) maps pure-physics coordinates into a model’s hidden states. Steering replaces an internal cue (e.g., Kyoto \(\to\) Venice) at a chosen layer (often ~25% depth) and measures whether the generated answer switches to the target entity while the original disappears. Controls include same-domain mismatched donors, Haar-random unit vectors, domain+type priors, and k-means quantized versions.

**Controls and scaling.** Shuffling co-occurrence partners (while preserving marginal counts) collapses GPT-2 rank-1 retrieval from ~91.6% to 0.25% (global shuffle). Averaging random word vectors still retrieves ~71% of OpenAI sentences at rank 1, isolating vocabulary overlap. Text volume (1 M \(\to\) 300 M tokens) and dimension (32 \(\to\) 768) produce front-loaded gains in both retrieval and steering. Larger neural models (Pythia 70 M–6.9 B, Qwen2.5) move closer to a fixed zero-NN map.

**4. Key Empirical Results (selected exact figures)**

- GPT-2 token matching (300 M tokens, 512 D, 8 000 calibration pairs, 2 000 test): 1 791/2 000 rank-1 (89.55%), 1 965/2 000 top-10 (98.25%). Scaling: 584 (1 M, 256 D) \(\to\) 1 736 (300 M, 256 D) \(\to\) 1 791 (512 D).  
- OpenAI sentence embeddings: 554/600 rank-1; 600/600 top-10.  
- Entity retrieval across five frozen 7 B–9 B models (Wikipedia profiles, 900 calibration, 388 test): ~78.5% top-10 unredacted, ~66.4% redacted; rank-1 ~39%, top-10 ~83% in wider maps.  
- Causal steering (five models, open-ended greedy generation): ~26.6% target vs. ~1.9% wrong-name (256 D); rises to ~45.8% unredacted / 28.3% redacted at 768 D. Small-graph blindfolded ~24.6% (ties k-means); with curated graph + clues ~52%. Same-domain null ~2.9%; Haar random ~3.7%. Self-swap reference ~57%. Held-out domains collapse performance.  
- Insertion: 600 new sentences into 1 400 frozen anchors average 0.17 ms each on CPU (batch ~0.1 s total); full rebuild alternative ~2.61 s.  
- Coherence Capital regimes: excessive attraction yields one smeared block (~3.8 effective directions); balanced yields clean topic tiles; forced equal directions degrade matches.  
- Algebraic residual and Lean verification as above. All negative controls and boundary conditions are logged in the Falsification Ledger.

**5. Mathematical Foundations and Formalization**

The core identity is that the second-order spherical InfoNCE kernel average equals constant + mean + nematic terms, with the quadratic precisely matching the Coherence Capital diversity reciprocal. Spectral theory supplies water-filling thresholds, Nyström self-tuning fixed points (\(G(\gamma) = K\) at \(\gamma = \operatorname{Tr}(K)/N\)), and optimal dimension \(D^\star(T) = |\{k : \lambda_k^2 > \sigma^2 / T\}|\). Scale invariance of \(C_p\) under million-fold rescaling of \(K\) is proven. Frozen-key Nyström / Sherman–Morrison updates enable zero-drift insertion while preserving the Procrustes key (recomputing SVD can flip signs and collapse alignment). Layer-norm blocks are proven incompatible with slices of reversible continuous flows, so transformers are not literally oscillators, yet their equilibria can still coincide with the physical ones.

**6. Prior and Related Work (exhaustive for independent research)**

- **Platonic Representation Hypothesis.** Huh et al., “The Platonic Representation Hypothesis,” arXiv:2405.07987 (ICML 2024). Convergence of representations across architectures, objectives, and modalities toward a shared statistical model of reality; measured by CKA, mutual k-NN. Project page and code linked in the paper. Subsequent proofs for linear networks, JEPA extensions, Jacobian-space variants.  
- **Plato’s Key.** Cheng, Liu, Sul, Baig, Yau, Ré, “Plato’s Key: The Shared Geometry of Language Models,” arXiv:2612.33762. Closed-form centering + orthogonal Procrustes + uniform scale transfers factual hidden states; median ~72.5% of self-swap; transitive chaining ~97.9%; dark-memory recovery. Code: https://github.com/HazyResearch/platos-key. Direct functional test that the shared geometry is interchangeable.  
- **Contrastive learning / InfoNCE.** Oord et al. (CPC, 2018); Wang & Isola (uniformity + alignment on the sphere, 2020); subsequent geometric analyses showing InfoNCE induces spherical uniformity and Gaussian projections (Maxwell–Poincaré). Second-order expansions and kernel averages are the precise bridge used here.  
- **Spherical / higher-dimensional Kuramoto–Lohe oscillators.** Lohe, “Higher-order synchronization on the sphere,” J. Phys. Complex. 2022 (arXiv:2111.10963) and earlier works; Lipton, Mirollo, Strogatz (Kuramoto on sphere, group theory, hyperbolic geometry); extensions with higher-order interactions and external forces. Nematic (quadrupole) terms appear in active-matter literature on spheres.  
- **Spectral / diffusion methods.** Diffusion Maps (Coifman & Lafon), Nyström approximation, graph Laplacians, Fiedler vectors, nearest correlation matrices (Higham), Burg log-det / resolvent regularizations. These are shown to be algebraically the same resting constellation under the Coherence Capital law.  
- **Orthogonal alignment and Procrustes.** Classical orthogonal Procrustes (Schönemann); modern uses in representation alignment, CKA, model stitching, and cross-model transfer.  
- **Embeddings from co-occurrence.** PMI / shifted-PPMI, word2vec, GloVe, spectral embeddings of co-occurrence graphs; the present work isolates the pure physical equilibrium without neural training.  
- **Additional Project 89 materials.** Companion papers in the same repository on Platonic Rotation (embedder-to-embedder), 50 k-token Coherence Capital Atlas, fiber-bundle language models, molecular E(3) manifolds, EEG reconstruction, living-mind dynamics, etc. Lean spine in project-89/Foundation.  
- **Broader PRH extensions.** Jacobian-space PRH, multimodal (vision–language) alignments, Aristotelian manifolds, navigation with Platonic topological maps, policy manifolds, MLIP chemical representations.

These sources collectively supply the geometric, dynamical, contrastive, and transfer machinery needed for independent reimplementation and extension.

**7. Implementation Notes for Local Frontier Research**

The zero_nn library (pure NumPy/SciPy) provides `solve_nematic_lohe`, `solve_coherence_capital_lohe`, `solve_burg_logdet_lohe`, `insert_online_nystrom` / frozen-bath, `fit_procrustes_orthogonal`, gauge transport, and fiber-bundle utilities. Reproduction script: `python papers/the_platonic_manifold/reproduce.py`. Lean 4 proofs live in the Foundation sibling repository.  

Practical pipeline for local agents:  
1. Build sparse co-occurrence \(\tilde{K}\) from any local corpus (or WikiText-103 style).  
2. Run Coherence Capital / Nematic Lohe ascent or spectral solver to obtain \(Z\).  
3. Fit Procrustes \(R\) on a small calibration set of paired embeddings (GPT-2, OpenAI, or any local model’s hidden states).  
4. For steering: transform a source point, insert at target layer, generate.  
5. For living insertion: keep anchors frozen, update via Nyström / Sherman–Morrison, settle new points in sub-millisecond time.  

All steps are zero-NN, CPU-feasible for moderate vocabularies, and produce a reusable orthogonal key. Extensions include non-Abelian / fiber-bundle geometries, molecular or EEG domains, causal prefix variants, and continuous online updates.

**8. Open Questions and Frontier Directions**

- How much of the residual gap to neural models is architecture-dependent versus data-volume or width?  
- Context-dependent geometry: can a single fixed manifold be replaced by a fiber bundle or state-dependent coupling while preserving the algebraic identities?  
- Multimodal Platonic manifolds (vision, audio, molecules, brain recordings) and cross-modal blind matching.  
- Stronger causal interventions (entity-level rather than class-level steering) and dark-memory recovery with pure-physics coordinates.  
- Formal connections to transformer attention as directed Lohe fields and the precise limits of the continuous-flow obstruction.  
- Scaling laws for Coherence Capital versus neural loss; optimal \(D^\star(T)\).  
- Online, lifelong insertion without key drift at frontier vocabularies and model sizes.  
- Non-English languages, code, and structured domains; robustness to adversarial co-occurrence.  

Negative results (domain hold-out collapse, redaction sensitivity, pooling artifacts, ties with k-means on small graphs) are documented and should be treated as first-class constraints.

**9. Exhaustive Primary References and Links**

- Sharpe, M. (2026). The Platonic Manifold. https://coherence.greenloom.org/papers/the-platonic-manifold.pdf ; lab: https://coherence.greenloom.org/labs/the-platonic-manifold/  
- GitHub: https://github.com/project-89/platonic-manifolds (code, papers, Lean, results, audits)  
- Huh et al. (2024). The Platonic Representation Hypothesis. arXiv:2405.07987  
- Cheng et al. (2026). Plato’s Key. arXiv:2612.33762 ; https://github.com/HazyResearch/platos-key ; Hazy Research blog  
- Lohe (2022). Higher-order synchronization on the sphere. arXiv:2111.10963  
- Oord, Li, Vinyals (2018). Representation Learning with Contrastive Predictive Coding (InfoNCE).  
- Wang & Isola (2020). Understanding Contrastive Representation Learning through Alignment and Uniformity on the Hypersphere.  
- Additional Project 89 papers (0, 1, 4, etc.) and Foundation Lean repository listed in the platonic-manifolds README.  

All numerical claims above are drawn from the primary paper, lab page, thread (status 2133970951713005731 and replies), and repository summaries; exact tables, JSON receipts, and Lean modules should be consulted for reproduction. The work is explicitly labeled preliminary/exploratory where appropriate, with full disclosure of controls and failure modes.

This document is structured for direct ingestion by an llm-wiki skill: each section is self-contained, equations are explicit, numbers are precise, and every major claim points to a primary link or repository path so that local agents can independently verify, reimplement, and extend the geometry into new research projects.
