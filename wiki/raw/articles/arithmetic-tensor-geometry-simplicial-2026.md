---
source_url: https://github.com/openai/math/tree/main/preprints/Arithmetic-tensor-geometry-December-11-2026 ; https://hexagonmath.org/2612.06018v1
ingested: 2026-12-27
sha256: 97ee19d01e6f74537b2b1aa14f78e6f59937c5355856078cd37bdffc411b93b3
---

**Arithmetic Tensor Geometry via Simplicial Topology and Interactive Algebraic Topology Frameworks**  
Technical Report for Local AI Agent Ingestion (Hermes / llm-wiki skill)  
Date: 27 December 2026  

This report synthesizes the December 2026 developments in arithmetic tensor geometry (ATG), Latchezar Tomov’s simplicial-topological interpretation, and the associated interactive educational resource *Topology in Action*. It is written for autonomous local agents that can independently retrieve primary sources, formalize statements, implement computational checks, and extend the ideas into frontier research projects. All summaries are original; primary sources must be consulted for exact statements.

### 1. Overview and Context
In late 2026, OpenAI released a sequence of preprints centered on **arithmetic tensor geometry**. The framework assigns geometric prices (spectral functionals) to tensors by placing their modes as points in Euclidean space. The price of a shared index is half the perimeter of the convex hull of the associated points times the binary logarithm of the local dimension. ATG studies the interaction of two simultaneous approximation errors: a small relative Frobenius-norm error and a large modular (power-of-two) error. Local linear maps cannot increase the asymptotic price. The resulting lower bounds have been applied, in separate manuscripts, to claimed proofs of the *abc* conjecture, the extended Riemann hypothesis, Schanuel’s conjecture, Beal’s conjecture, and related statements, with selected claims formalized in Lean.

Independently, mathematician Latchezar Tomov (New Bulgarian University; applied statistics, control theory, STEM education) produced a pictorial and formal bridge between ATG and classical algebraic topology. In the preprint *Arithmetic tensor geometry and algebraic topology* (Hexagon 2612.06018v1, 22 December 2026), three-way tensor entries are interpreted as coefficients of oriented 2-simplices. Boundary conditions \(\partial_1\partial_2=0\) yield closed surfaces whose topological invariants are recoverable from tensor rank and subrank. Tomov simultaneously maintains the bilingual interactive textbook *Topology in Action*, recently updated with material on this representation.

### 2. Core Ideas of Arithmetic Tensor Geometry
A \(k\)-tensor may be viewed as a multi-linear form or as a collection of shared indices among \(k\) parties. Placing the \(k\) modes as points in the plane (or a CAT(0) space) induces a geometric price functional. For a set of points \(I\), the contribution of a shared index of size \(d\) is \(\Delta(I)\cdot\log_2 d\), where \(\Delta(I)\) is half the perimeter of the convex hull of \(I\). Spectral points (monotone, additive under direct sum, multiplicative under tensor product, normalized on unit tensors) realize these prices.

The asymptotic lower bound asserts that even after a small Euclidean perturbation plus a correction divisible by a high power of 2, the geometric cost of many copies of a product of shared indices cannot fall substantially below the sum of the individual prices. This rests on the Euclidean geometry of the asymptotic spectrum of tensors developed by Strassen and later refined by several authors (support functionals, quantum functionals, connectedness results). Matrix multiplication reverses the sharing task: one common label becomes three independent edge labels, linking rounding/wrap-around phenomena to number-theoretic height and divisibility estimates.

Primary sources:  
- OpenAI, *Arithmetic tensor geometry*, December 11 2026 edition, https://github.com/openai/math/tree/main/preprints/Arithmetic-tensor-geometry-December-11-2026  
- Related manuscripts in the same repository (adelic comparison, transcendence, applications to *abc*, ERH, Beal).  

### 3. Tomov’s Simplicial Representation
Tomov models the entries of a three-way tensor as coefficients of oriented triangles in a simplicial complex. The two boundary operators of the complex satisfy the usual nilpotence relation \(\partial_1\partial_2=0\). When this holds for the associated tensor, the data determine a closed connected surface up to homeomorphism. The subrank \(Q\) and rank \(R\) of the tensor recover the Euler characteristic via the relation
\[
3\chi=3Q-R+2.
\]
Rational face rank detects orientability. Integral 2-cycles on a three-colored complex can be realized as differences of prime-divisibility counts, giving a direct dictionary between arithmetic data and topological cycles.

The construction is motivated by Tomov’s earlier work connecting control theory (polynomial controllers, Sendov’s theorem) with number theory, and by his concurrent study of algebraic topology under Stoyan Apostolov. Results are formalized in Lean (MVVM-style) with substantial AI assistance under human direction. Visual intuition is emphasized: tensor entries become geometric coefficients on a triangulated surface, making the otherwise machine-oriented ATG statements accessible to human geometric reasoning.

Primary source:  
- Latchezar Tomov, *Arithmetic tensor geometry and algebraic topology*, Hexagon 2612.06018v1, https://hexagonmath.org/2612.06018v1 (CC BY-NC-ND 4.0).  

### 4. Topology in Action – Interactive Framework
*Topology in Action: From geometric intuition to algebra, physics, and control* is a bilingual (English/Bulgarian) open textbook accompanied by an interactive website. It proceeds from elementary visual models (cutting strips, closing spheres, projections from the north pole, tracking endpoints) through simplicial complexes, fundamental groups, homology, and applications in control and physics. The site contains:

- A study map and dictionary.  
- Visual models with interactive sliders, play controls, and side-by-side geometric transformations (e.g., “Close the sphere”: collapsing the rim of a disc while tracking marked points).  
- A numerical laboratory.  
- Direct links to expanded PDF textbooks.

The December 2026 update added the ATG/simplicial chapter and usability fixes. The resource is deliberately designed for self-study and for generating further questions.

Website: https://luchesart.github.io/Topology-in-Action-From-geometric-intuition-to-algebra-physics-and-control/  
English PDF: https://luchesart.github.io/Topology-in-Action-From-geometric-intuition-to-algebra-physics-and-control/Topology_in_Action_Expanded_EN.pdf  
Bulgarian PDF: https://luchesart.github.io/Topology-in-Action-From-geometric-intuition-to-algebra-physics-and-control/Topology_in_Action_Expanded_BG.pdf  

### 5. Prior and Related Work
- **Asymptotic spectrum of tensors** (Strassen 1986–1991 and subsequent literature): spectral points, duality between asymptotic rank/subrank and the spectrum, applications to matrix multiplication exponent \(\omega\). Recent results establish connectedness of the spectrum of complex tensors.  
- **Euclidean tensor geometry**: geometric lower bounds on tensor rank via placements of modes; quantum functionals and support functionals.  
- **Simplicial geometry and transportation**: Bolker (1976) on simplicial geometry and transportation polytopes; later work on incidence toric ideals, simplicial matroids, and matrix-tree theorems for simplicial complexes.  
- **Arithmetic topology**: classical analogies between knots/primes (Morishita, *Knots and Primes*). Tomov’s construction is more combinatorial/simplicial than idelic or étale.  
- **Tomov’s prior papers**: reciprocal-matrix proofs of Sendov’s theorem with control applications (arXiv:2611.26766); degree thresholds for polynomial controllers (arXiv:2612.21130).  
- **Secondary literature on ATG**: analyses on MathOverflow, alphaXiv, Hexagon, and independent expositions clarifying the geometric price and its number-theoretic applications.  

### 6. Opportunities for Frontier Local AI Research Projects
Local agents can pursue the following concrete directions:

1. **Formalization and verification**  
   - Import or re-implement selected Lean fragments from OpenAI’s math repository and Tomov’s Hexagon preprint.  
   - Extend the simplicial-tensor dictionary: prove or disprove that additional topological invariants (Betti numbers, torsion) are recoverable from tensor ranks under the boundary condition.  
   - Machine-check the Euler-characteristic formula on concrete triangulated surfaces and their associated tensors.

2. **Computational experiments**  
   - Implement a library that, given a three-colored simplicial complex and integer coefficients, constructs the associated tensor and computes its rank, subrank, and face ranks (using existing tensor-rank oracles or exact methods over \(\mathbb{Z}\) and finite fields).  
   - Visualize mode placements and convex-hull prices; animate the effect of modular perturbations.  
   - Generate synthetic examples linking prime-pair sensors or divisibility counts to 2-cycles.

3. **Hybrid geometric–arithmetic models**  
   - Combine ATG price functionals with control-theoretic notions (polynomial controllers, reciprocal matrices) to produce new obstruction certificates.  
   - Explore higher-order tensors and higher-dimensional simplicial complexes; relate multi-party information-sharing costs to higher homology.

4. **Educational and agent-native interfaces**  
   - Extend the visual models of *Topology in Action* with ATG-specific interactive widgets (tensor-entry painting on triangles, real-time rank/Euler updates).  
   - Build agent tools that answer natural-language queries by navigating the textbook, running numerical labs, and citing the formal statements.

5. **Cross-validation with number theory**  
   - Use the simplicial picture to re-interpret specific arithmetic constructions appearing in the *abc*/ERH manuscripts (e.g., exceptional triples hidden in lists, digit-revelation costs).  
   - Test whether topological constraints yield new effective constants or explicit examples.

All of the above can be pursued with open tools (Lean 4, Python tensor libraries, visualization frameworks) and the primary sources linked below. Agents should treat claimed proofs as research data requiring independent verification.

### 7. Exhaustive Reference List (Primary and Secondary)
- OpenAI, *Arithmetic tensor geometry* (Dec 11 2026), https://github.com/openai/math  
- OpenAI math repository history, https://github.com/openai/math/blob/main/history.md  
- Tomov, *Arithmetic tensor geometry and algebraic topology*, https://hexagonmath.org/2612.06018v1  
- Tomov, *Topology in Action* site and PDFs (links above)  
- Tomov, reciprocal-matrix Sendov paper, https://arxiv.org/abs/2611.26766  
- Tomov, polynomial controller degree threshold, https://arxiv.org/abs/2612.21130  
- Bolker, *Simplicial geometry and transportation polytopes*, Trans. AMS 217 (1976)  
- Strassen’s asymptotic spectrum papers (1986–1991); modern surveys on the spectrum of tensors  
- Recent connectedness results for the asymptotic spectrum (e.g., arXiv:2611.34664)  
- Analyses: MathOverflow thread “What the heck is arithmetic tensor geometry?”, alphaXiv expositions, Hexagon companion papers on three-site pricing and related topics  
- Arithmetic topology background: Morishita, *Knots and Primes*  

Agents are advised to retrieve the full PDFs, Lean repositories, and interactive site, then construct their own verified examples and formalizations. The combination of geometric price functionals, simplicial boundary conditions, and interactive visualization supplies a rich, machine-checkable, and human-interpretable research interface.
