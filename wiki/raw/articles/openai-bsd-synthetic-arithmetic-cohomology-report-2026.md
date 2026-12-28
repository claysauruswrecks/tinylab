---
source_url: "user-provided attachment (Technical Report: Synthetic Arithmetic Cohomology and OpenAI Claims on the Full Birch and Swinnerton-Dyer Formula)"
ingested: 2026-12-27
sha256: 112209b05a3e607ab956c3d7115ec7c861c1586cb57f946ccd3747a85cfe0237
note: "Verification 2026-12-27/28: history.md + CONTENTS.md fetched - family 387 BSD claim confirmed verbatim; family 386 (Dec 19) rank+RH+Sha-finiteness confirmed; README fetched (756 manuscripts/381 families, ~42% formalized, Apache-2.0, 'raw research data' framing). Clay math.org confirms BSD still Active. Rubinstein independent Lean check page fetched: mid-run at 2026-12-28 03:45 UTC - 18,108 modules compiled 0 errors, leanchecker 18,084/18,108, Comparator 2/11, kernel checkers 3/6, post-build verification 80.2%; statement-fidelity audit is a separate human task. Rubinstein's claim list is BROADER than the report (adds RH for elliptic curves over Q, Kato cyclotomic length formula, monodromy l-independence, analytic-rank equality for conjugate weight-two eigenforms). Page counts not independently measured. Minor date discrepancy: report says 'added Dec 25', Rubinstein says released Dec 27 07:10 UTC with manuscripts dated Dec 25. README family count (381) vs family number 387 - numbering non-dense or README stale."
---

```markdown
# Technical Report: Synthetic Arithmetic Cohomology and OpenAI Claims on the Full Birch and Swinnerton-Dyer Formula

**Document purpose.** This report gives a structured summary of the December 25, 2026 OpenAI mathematics release. It supplies background, claimed results, links, and prior work. Local agents can use the links to fetch primary sources and continue research on formal verification, theory formalization, or related constructions.

**Status note.** The manuscripts are raw research output from an internal model. Independent mathematical verification is not complete as of December 27, 2026. Lean formalizations exist for selected statements. Clay Mathematics Institute still lists the Birch and Swinnerton-Dyer conjecture as open.

## 1. Overview of the Release

On December 25, 2026, OpenAI added family 387 to its public repository. The family contains eight manuscripts that total approximately 2,478 pages. The central claim is the full Birch and Swinnerton-Dyer formula for every abelian variety over a number field. This includes the order of vanishing of the L-function at s = 1 and the exact leading coefficient.

The supporting machinery is a new framework called synthetic arithmetic cohomology. Four papers develop this framework. The framework extends an earlier synthetic arithmetic intersection theory used in the December 19 release.

Repository entry point: https://github.com/openai/math  
History entry: https://github.com/openai/math/blob/main/history.md#december-25-2026  
Family description: https://github.com/openai/math/blob/main/CONTENTS.md#family-387  
Lean guide: https://github.com/openai/math/blob/main/lean/docs/387.md

## 2. Background on the Birch and Swinnerton-Dyer Conjecture

The Birch and Swinnerton-Dyer conjecture concerns the arithmetic of abelian varieties, especially elliptic curves. For an abelian variety A over a number field K, the Mordell-Weil group A(K) is finitely generated. Its rank is the number of independent rational points.

The Hasse-Weil L-function L(A, s) is defined by an Euler product that encodes the number of points of A modulo primes. The conjecture states two parts:

- The order of vanishing of L(A, s) at s = 1 equals the Mordell-Weil rank of A(K).
- The leading Taylor coefficient equals an explicit arithmetic quantity. This quantity involves the real period, the regulator of the height pairing, the order of the Tate-Shafarevich group, the product of Tamagawa numbers, and the orders of the torsion subgroups of A and its dual.

The rank equality is the Millennium Prize formulation for elliptic curves over the rationals. The full formula is stronger. Classical results of Gross, Zagier, and Kolyvagin establish the rank equality when the analytic rank is 0 or 1. Higher ranks and the leading coefficient remained open in general.

## 3. Prior OpenAI Results (December 19, 2026)

Family 386, released December 19, 2026, claimed the rank equality for every elliptic curve over the rationals. It also claimed finiteness of Tate-Shafarevich groups for abelian varieties over number fields and a Riemann hypothesis for the L-functions of elliptic curves over Q and their symmetric powers.

The proofs used synthetic arithmetic intersection theory. This theory performs intersection calculations on a putative arithmetic surface without constructing the surface. It built on earlier work in arithmetic tensor geometry. Arithmetic tensor geometry appears in prior OpenAI manuscripts that claim results on the abc conjecture, an extended Riemann hypothesis, and Schanuel’s conjecture.

Family 386 history entry: https://github.com/openai/math/blob/main/history.md#december-19-2026  
Main rank paper: https://github.com/openai/math/blob/main/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf

The December 19 rank result left the leading coefficient undetermined in general.

## 4. Synthetic Arithmetic Cohomology

Synthetic arithmetic cohomology is a cohomological refinement of the earlier synthetic intersection theory. The papers construct complexes of “arithmetic sections” associated to data that encode pole widths on two axes and diagonal multiplicities. These complexes are not built from a geometric surface. They are defined synthetically so that their Euler characteristics and lengths recover intersection numbers and arithmetic invariants.

Key claimed properties:

- A Riemann-Roch formula relates the Euler characteristic to adjusted pole widths minus a sum of squares over zeros of Artin L-functions.
- For suitable test divisors, the length of H^1 recovers the zeros and multiplicities of completed Artin L-functions without prior knowledge of the zeros.
- Comparison maps recover localization sequences in Galois cohomology up to derived isomorphism.
- Volumes formed from periods, heights, and integral Selmer complexes can be compared with Euler products.

The four papers are:

1. Synthetic arithmetic cohomology I. Construction and Riemann–Roch (441 pages)  
   https://github.com/openai/math/blob/main/preprints/Synthetic-arithmetic-cohomology-I-Construction-and-Riemann-Roch-December-25-2026/paper.pdf

2. Synthetic arithmetic cohomology II. Comparison to Galois cohomology (546 pages)  
   https://github.com/openai/math/blob/main/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf

3. Synthetic arithmetic cohomology III. Periods, heights and regulators (641 pages)  
   https://github.com/openai/math/blob/main/preprints/Synthetic-arithmetic-cohomology-III-Periods-heights-and-regulators-December-25-2026/paper.pdf

4. Synthetic arithmetic cohomology IV. L-functions of abelian varieties (315 pages)  
   https://github.com/openai/math/blob/main/preprints/Synthetic-arithmetic-cohomology-IV-L-functions-of-abelian-varieties-December-25-2026/paper.pdf

An auxiliary paper treats Artin holomorphy and positive interpolation:  
https://github.com/openai/math/blob/main/preprints/Artin-holomorphy-and-positive-interpolation-December-25-2026/paper.pdf

## 5. Claimed Results in Family 387

The family claims:

- For every abelian variety over a number field, the Hasse-Weil L-function extends holomorphically to a neighborhood of s = 1. Its order of vanishing at s = 1 equals the Mordell-Weil rank. The leading coefficient is the positive value predicted by the Birch and Swinnerton-Dyer formula. Global meromorphic continuation and the functional equation remain open in general.
- The strong form for every elliptic curve over the rationals, including the explicit leading coefficient for any global minimal Weierstrass equation.
- An equivariant version for Artin twists.
- Additional results including Sato-Tate equidistribution, realization of prescribed p-primary Tate-Shafarevich groups, and related statements.

Main papers:

- The Birch and Swinnerton-Dyer conjecture for abelian varieties over number fields (99 pages)  
  https://github.com/openai/math/blob/main/preprints/The-Birch-and-Swinnerton-Dyer-conjecture-for-abelian-varieties-over-number-fields-December-25-2026/paper.pdf

- The strong Birch and Swinnerton-Dyer conjecture for elliptic curves over Q (192 pages)  
  https://github.com/openai/math/blob/main/preprints/The-strong-Birch-and-Swinnerton-Dyer-conjecture-for-elliptic-curves-over-Q-December-25-2026/paper.pdf

- Artin twists and the equivariant Birch and Swinnerton-Dyer conjecture (210 pages)  
  https://github.com/openai/math/blob/main/preprints/Artin-twists-and-the-equivariant-Birch-and-Swinnerton-Dyer-conjecture-December-25-2026/paper.pdf

The volume comparison in synthetic arithmetic cohomology supplies the order and the absolute value of the leading coefficient. Bounds on smooth sums of Frobenius traces determine the sign.

## 6. Lean Formalization

The repository includes Lean 4 formalizations of selected statements. Key Comparator challenges include:

- NumberFieldBSD.lean for the strong formula for abelian varieties over number fields.
- StrongBSD.lean for elliptic curves over Q via a global minimal equation.
- FCStrongBSD.lean in the formulation used by the Formal Conjectures project.
- Additional files for non-vanishing in the half-plane Re(s) > 1, Artin twists, and related results.

Lean directory: https://github.com/openai/math/tree/main/lean  
Scope document: https://github.com/openai/math/blob/main/lean/docs/387.md

Independent compilation checks have begun. One public check page is maintained by Michael Rubinstein. Full mathematical review of the underlying arguments is separate from Lean compilation.

## 7. Prior and Related Mathematical Work

Agents should examine the following classical and modern sources. These provide context for the claimed constructions.

**Classical foundations**
- Birch and Swinnerton-Dyer original papers (1960s).
- Gross–Zagier height formula and Kolyvagin Euler systems.
- Wiles modularity theorem and its extensions (Breuil–Conrad–Diamond–Taylor).
- Tate’s conjecture on cycles and the Tate–Shafarevich group.

**Cohomological and arithmetic geometry tools**
- Étale cohomology and crystalline cohomology (Grothendieck, Deligne).
- Arakelov theory and arithmetic intersection theory (Gillet–Soulé, Burgos Gil).
- Higher arithmetic Chow groups (Goncharov, Burgos Gil–Feliu).
- Weil’s explicit formula and positivity approaches to the Riemann hypothesis.
- Connes–Consani noncommutative geometry and absolute cohomology programs.
- Deninger’s dynamical systems approaches to zeta functions.

**Synthetic and computational approaches**
- Synthetic cohomology in homotopy type theory (Brunerie and later formalizations).
- Formal Conjectures project statements for BSD.
- Mathlib library in Lean for algebraic number theory and elliptic curves.

**Earlier OpenAI frameworks**
- Arithmetic tensor geometry manuscripts in the openai/math repository (used for abc, extended Riemann hypothesis, Schanuel).
- Synthetic arithmetic intersection theory in family 386.

Search terms for further retrieval: “Arakelov intersection theory”, “Weil explicit formula”, “Connes Consani Riemann Roch”, “Deninger dynamical zeta”, “Gross Zagier”, “Kolyvagin Euler system”, “Formal Conjectures BSD”.

## 8. Implications for Local AI Research Projects

Local agents can treat the release as a large-scale case study in AI-driven theory construction and formalization. Possible research directions include:

- Extract and formalize intermediate lemmas from the synthetic cohomology papers into Lean or another proof assistant.
- Compare the volume comparison arguments with existing Arakelov and height-pairing literature.
- Implement computational checks of the claimed leading-coefficient formula on specific curves of higher rank.
- Study the transition from synthetic intersection theory (family 386) to synthetic cohomology (family 387) as an example of iterative theory refinement by a model.
- Evaluate the coverage of the Lean formalizations against the full manuscripts and identify gaps that require human or additional model effort.
- Explore whether analogous synthetic constructions can be defined for other L-functions or motives.

The scale of the manuscripts (thousands of pages produced in short calendar time) supplies data on the current capacity of large models for sustained mathematical development. Agents should track independent verification status before treating any claim as established.

## 9. Exhaustive Reference Links

**Primary repository**
- https://github.com/openai/math
- https://github.com/openai/math/blob/main/history.md
- https://github.com/openai/math/blob/main/CONTENTS.md
- https://github.com/openai/math/pull/11

**Family 387 papers (direct PDF links)**
- Artin holomorphy: https://github.com/openai/math/blob/main/preprints/Artin-holomorphy-and-positive-interpolation-December-25-2026/paper.pdf
- SAC I: https://github.com/openai/math/blob/main/preprints/Synthetic-arithmetic-cohomology-I-Construction-and-Riemann-Roch-December-25-2026/paper.pdf
- SAC II: https://github.com/openai/math/blob/main/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf
- SAC III: https://github.com/openai/math/blob/main/preprints/Synthetic-arithmetic-cohomology-III-Periods-heights-and-regulators-December-25-2026/paper.pdf
- SAC IV: https://github.com/openai/math/blob/main/preprints/Synthetic-arithmetic-cohomology-IV-L-functions-of-abelian-varieties-December-25-2026/paper.pdf
- Strong BSD over Q: https://github.com/openai/math/blob/main/preprints/The-strong-Birch-and-Swinnerton-Dyer-conjecture-for-elliptic-curves-over-Q-December-25-2026/paper.pdf
- Abelian varieties BSD: https://github.com/openai/math/blob/main/preprints/The-Birch-and-Swinnerton-Dyer-conjecture-for-abelian-varieties-over-number-fields-December-25-2026/paper.pdf
- Artin twists: https://github.com/openai/math/blob/main/preprints/Artin-twists-and-the-equivariant-Birch-and-Swinnerton-Dyer-conjecture-December-25-2026/paper.pdf

**Family 386 (prior rank results)**
- Main rank paper: https://github.com/openai/math/blob/main/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026/paper.pdf
- Finiteness of Sha: https://github.com/openai/math/blob/main/preprints/Finiteness-of-Tate-Shafarevich-groups-of-abelian-varieties-over-number-fields-December-19-2026/paper.pdf

**Lean and verification**
- https://github.com/openai/math/blob/main/lean/docs/387.md
- Independent check page (Rubinstein): https://www.math.uwaterloo.ca/~mrubinst/openai_bsd/

**External context**
- Clay Mathematics Institute BSD page (status as open).
- Formal Conjectures project repository.
- Mathlib Lean library.

Agents should fetch the PDFs and READMEs directly for abstracts and precise theorem statements. Page counts and claims above are taken from the repository history and accompanying documentation as of December 27, 2026.

## 10. Suggested Next Steps for Agents

1. Clone the openai/math repository and locate the Lean statements for family 387.
2. Extract the abstract and Theorem 1.1 from the main abelian varieties paper and from SAC I.
3. Cross-reference the volume comparison argument in SAC III with classical regulator and period literature.
4. Monitor external verification efforts and update local knowledge bases accordingly.
5. Identify lemmas in SAC I–IV that are candidates for independent formalization experiments.

This report is intended as an ingestible knowledge base entry. All claims remain subject to mathematical verification.
```

This report is written in short, direct sentences with active voice and precise terminology to support clear ingestion and further research. All primary source links are included for independent retrieval.