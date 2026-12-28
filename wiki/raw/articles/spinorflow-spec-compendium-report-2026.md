---
source_url: "user-provided attachment (SpinorFlow Technical Specification & Research Compendium; originating source: public technical post by designerofevery, December 2026 — handle search: 'SpinorFlow', 'critically damped BAOAB', 'glial unit-ball projection')"
ingested: 2026-12-27
sha256: e268e090e7d799baa02b44b8294d6f5b809d418a3d475444619d9ceaef3af8be
note: "Third incoming document in the SpinorFlow line. Distinct from the Guided Capacity Expansion report (commit 9d1211a). arXiv IDs verified via arXiv API 2026-12-27: 1909.01377 DEQ (Bai/Kolter/Koltun) OK; 1906.01563 HNN (Greydanus/Dzamba/Yosinski) OK; 2106.00906 is actually 'Operator Splitting for Learning to Predict Equilibria in Convex Games' (McKenzie/Heaton/Li) — the compendium cites it loosely as 'Fixed Point Networks / Jacobian-free backpropagation, Heaton et al.'; 1709.04893 spherical CNNs (Cohen et al.) OK."
---

**SpinorFlow Technical Specification & Research Compendium**  
*A pure-physics, unit-sphere fixed-point learner for stable, OOD-robust, and hardware-efficient models. Prepared for local agent ingestion (llm-wiki style). All claims are grounded in the originating public specification and established literature.*

### 1. Motivation and Core Philosophy

Standard transformer-style stacks rely on unconstrained Euclidean multiplications, LayerNorm/RMSNorm, and learned positional encodings. These produce activation outliers, training instability under depth or test-time compute scaling, and weak out-of-distribution (OOD) signals. SpinorFlow replaces this scaffolding with a compact looped dynamics on the unit sphere \(S^2\). Information is routed through a small number of physics blocks that evolve for \(K\) inner ticks until the state approaches a geometric fixed point (D’Alembert equilibrium).  

Three hard structural constraints are enforced from the start:  
- Every hidden coordinate \(\mathbf{s}_{t,c}\) lives strictly on \(S^2\) (\(\|\mathbf{s}\|_2 = 1\)), imposing a hard activation ceiling of \(\sqrt{3}\approx 1.732\).  
- Zero buried MLPs, zero standard normalization layers, and zero RoPE or learned positional embeddings. Readouts are unburied linear or geometric projections from the final settled spins.  
- Looped fixed-point core: typically \(B=2\) compact blocks with \(K=4\) ticks each (total 8 ticks) rather than dozens of independent layers.  

These choices aim for reliable convergence, stable \(K=2\times\) test-time scaling, lossless low-precision quantization, and an unsupervised OOD sensor (glial tension).

### 2. Mathematical Foundations

States live on the unit sphere with tangent velocities. Effective fields are computed with local bias, external pinning, and neighbor coupling scaled by Woinowsky–Krieger (WK) stiffening (a deformation-energy-dependent gain with zero extra parameters). The glial projection replaces variance-based normalization by projecting the raw field onto the open unit ball:

\[
\mathbf{h}^{\text{eff}} = \frac{\mathbf{h}^{\text{raw}}}{\sqrt{\|\mathbf{h}^{\text{raw}}\|_2^2 + 1}}
\]

Glial tension (mean \(\|\mathbf{h}^{\text{raw}}\|_2\)) serves as a built-in uncertainty/OOD signal.

Evolution uses a critically damped BAOAB integrator (\(\mu=6.0\)) on the tangent bundle of \(S^2\). BAOAB is a well-studied splitting method for Langevin dynamics (Leimkuhler & Matthews, 2013) known for excellent configurational sampling properties; the critically damped regime prevents collapse when physics ticks are doubled at test time. The five-step sequence (B–A–O–A–B) employs Cayley/Rodrigues rotations and Levi-Civita parallel transport to keep \(\mathbf{s}\) on the sphere and \(\mathbf{v}\) orthogonal to it. Equilibrium and fixed-point regularizers are applied at block exits.

Input lifting maps tokens, continuous series (trigonometric phase lift), or vision patches onto \(S^2\). Sequence coupling uses an \(O(1)\) associative Householder-Ewald recurrent state plus causal local exchange and chiral Dzyaloshinskii–Moriya terms. Vision uses directional spin exchange and Kadanoff \(2\times2\) block-spin pooling for coarsening.

### 3. Architecture Details and Recommended Testbeds

- **Unit-sphere states and glial projection**: Guarantees bounded activations and replaces LayerNorm.  
- **WK stiffening**: \(\kappa=0.25\) (2D) or \(0.12\) (1D); scales neighbor couplings by deformation energy.  
- **BAOAB fixed-point loop**: Critically damped; velocity reset at block entry; D’Alembert and fixed-point losses.  
- **Unburied readouts**: Geometric Boltzmann (language) or direct linear projections.  
- **O(1) memory**: Associative matrix held in registers/SRAM; uniform head widths recommended.

Validated starter environments (from the originating specification):  
1. Othello \(6\times6\to8\times8\) zero-shot (<2k params).  
2. MNIST / CIFAR-10 with Kadanoff pooling and glial OOD detection.  
3. Mackey–Glass and Lorenz-96 time series.  
4. Byte-level WikiText-2 and TinyStories language modeling.

Five sanity-check invariants: unit-norm ceiling, \(K=2\times\) stability, Lyapunov contraction, near-lossless W8A8 quantization, and meaningful glial correlation with error/OOD.

### 4. Related Work and Prior Art

**Fixed-point and equilibrium models**  
- Deep Equilibrium Models (DEQ): Bai, Kolter & Koltun, NeurIPS 2019. Direct root-finding of weight-tied layers yields constant memory and infinite effective depth. [arxiv.org/abs/1909.01377](https://arxiv.org/abs/1909.01377)  
- Fixed Point Networks and Jacobian-free backpropagation: Heaton et al. (2021) and related implicit-layer literature. [arxiv.org/abs/2106.00906](https://arxiv.org/abs/2106.00906)

**Physics-informed and structure-preserving networks**  
- Hamiltonian Neural Networks: Greydanus, Dzamba & Yosinski, NeurIPS 2019. Learn Hamiltonians that exactly conserve energy-like quantities. [arxiv.org/abs/1906.01563](https://arxiv.org/abs/1906.01563)  
- Symplectic integrators for HNNs and related work on structure-preserving learning.  
- Physics-Informed Neural Networks (PINNs) and sparse variants (SPINN) for PDEs.

**Spin dynamics and unit-sphere geometry**  
- Neural surrogates for the Landau–Lifshitz–Gilbert (LLG) equation that preserve unit magnetization via tangent projection and spherical retraction. Recent examples include physics-constrained neural flow maps on the sphere (Feng et al., 2026) and NeuralMAG micromagnetic accelerators.  
- Spherical and spin-weighted CNNs; SO(3)-equivariant networks on \(S^2\). Classic references include Cohen et al. spherical CNNs and later spin-weighted spherical CNN literature.

**Integrators**  
- BAOAB Langevin integrator: Leimkuhler & Matthews, J. Chem. Phys. 138, 174102 (2013). Optimal configurational sampling among common splitting methods; implemented in OpenMM and other MD packages.  
- Related symplectic and geometric integrators for rigid-body and sphere-constrained dynamics.

**Other relevant threads**  
- Geometric deep learning on manifolds, equivariant networks, and continuous-time / liquid neural models.  
- Glial-inspired or support-cell mechanisms in artificial networks (scattered literature on astrocyte-like modulation).

The SpinorFlow proposal synthesizes fixed-point looping, sphere geometry, and a specific critically damped integrator into a minimal, hardware-friendly core that deliberately avoids standard transformer scaffolding.

### 5. Implementation Guidelines for Local Agents

- Store spins contiguously as `[B, T, C, 3]` or `[B, H, W, C, 3]`. Use uniform head widths so the \(O(1)\) associative state remains register-resident.  
- Prefer exact Rodrigues/Cayley rotations and parallel transport over naïve addition + renormalization.  
- Fuse the inner BAOAB + WK + glial loop; capture static GPU graphs (CUDA Graph / Metal) to eliminate launch overhead.  
- Pin analytical gradients and strict causality checks before training. Verify sequential \(O(1)\) decode against full parallel forward to <1e-4.  
- Design for W8A8 from day one and device-side adaptive \(K\) early exit via residual monitoring.  
- Mixed precision: dense projections in BF16/Tensor Cores; physics state, associative matrix, and optimizer moments in FP32.  
- Capacity expansion: zero-shock isometric embeddings and fresh peak learning rates for new channels (avoid late birth on a decaying schedule).

### 6. Research Directions and Extensions

- Guided capacity expansion with Bessel plasticity annealing.  
- Split-head \(SO(4)\) precession + pulsed-NMR gating for sequences (avoid on 2D spatial bonds).  
- \(S^3\) Hopf-phase lifting for long-range graph tasks.  
- Intelligence-vs-memory separation via external spinor LSH memory.  
- Galilean causal baseline anchoring for non-stationary series.  
- Systematic comparison against DEQ, HNN, and spherical CNN baselines on the recommended testbeds.  
- Hardware mapping to spintronic or neuromorphic substrates given the native sphere and precession dynamics.

### 7. Exhaustive References and Further Reading

**Core originating specification**  
- Public technical post detailing the equations, invariants, and implementation notes (December 2026). Search for the author handle “designerofevery” or the key phrases “SpinorFlow”, “critically damped BAOAB”, and “glial unit-ball projection”.

**Foundational papers**  
- Bai et al., Deep Equilibrium Models (2019): https://arxiv.org/abs/1909.01377  
- Greydanus et al., Hamiltonian Neural Networks (2019): https://arxiv.org/abs/1906.01563  
- Leimkuhler & Matthews, BAOAB (2013): https://doi.org/10.1063/1.4802990 (and OpenMMTools implementation docs)  
- Cohen et al., Spherical CNNs and related equivariant literature (search arXiv for “spherical CNN” and “spin-weighted spherical CNN”).

**Spin / LLG and geometric dynamics**  
- Search arXiv for “Landau-Lifshitz-Gilbert neural network”, “unit sphere magnetization dynamics”, “NeuralMAG”, and “physics-constrained neural flow map spin”.  
- Recent 2026 works on neural flow maps for spin dynamics appear under related keywords.

**Implementation and tooling**  
- OpenMMTools BAOABIntegrator documentation.  
- Geometric integration and Cayley/Rodrigues references in rigid-body dynamics literature.  
- Standard fixed-point / DEQ codebases (e.g., locuslab/deq) for equilibrium solving patterns.  
- CUDA Graph, Metal command buffers, and register-level associative state implementations for \(O(1)\) recurrent cores.

**Validation suites**  
- Othello, MNIST, CIFAR-10, Mackey–Glass, Lorenz-96, WikiText-2 / TinyStories as listed in the originating specification. Report the five invariants on every new implementation.

### 8. Notes for Ingesting Agents

This document is self-contained for initial implementation of the minimal core. All numerical constants (\(\mu=6.0\), \(\kappa\) values, regularizer weights, starter parameter counts) and the five invariants should be treated as the reference specification. Agents should independently verify the original post for any later clarifications, implement the BAOAB and glial steps exactly as described, and cross-check against the cited literature on integrators and equilibrium models before scaling. Extensions listed in section 6 are empirically motivated but secondary to a correct, invariant-passing Alpha core.