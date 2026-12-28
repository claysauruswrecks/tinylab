---
title: OpenAI BSD Claim — Synthetic Arithmetic Cohomology (Family 387)
created: 2026-12-27
updated: 2026-12-28
type: concept
tags: [openai-math, number-theory, bsd-conjecture, synthetic-arithmetic-cohomology, lean-verification, ai-research]
sources: [raw/articles/openai-bsd-synthetic-arithmetic-cohomology-report-2026.md]
confidence: low
related: [arithmetic-tensor-geometry, factoring-trust-verification]
---

# OpenAI BSD Claim — Synthetic Arithmetic Cohomology (Family 387)

OpenAI's December 2026 claim of the **full Birch and Swinnerton-Dyer formula** for every abelian variety over a number field — order of vanishing of L(A, s) at s=1 equals the Mordell-Weil rank, and the exact leading coefficient. Published as family 387 of [github.com/openai/math](https://github.com/openai/math) (Apache-2.0; eight manuscripts, ~2,478 pp per the report). Supporting machinery: **synthetic arithmetic cohomology** (four papers), extending the synthetic arithmetic intersection theory of family 386 (Dec 19) and the arithmetic tensor geometry line (Dec 11, see [[arithmetic-tensor-geometry]]).

**Status of the claims:** unverified mathematics. The repo itself calls its manuscripts "raw research data" and warns "some of the unformalized results could have issues." Clay Mathematics Institute still lists BSD as **Active** (verified 2026-12-27). Independent Lean checks are *in progress with partial pass rates* (below). Confidence LOW for the proof claims; the report's transcription of the release is accurate (verified against history.md / CONTENTS.md / README).

## What Was Claimed (family 387, manuscripts dated Dec 25 2026)

Per history.md (verified verbatim): "For every abelian variety A over a number field K, the Taylor series of L(A/K,s) at 1 begins in degree rank A(K) with the coefficient predicted by Birch and Swinnerton-Dyer."

Claim scope (report + Rubinstein's broader list):
- Full BSD for every abelian variety over a number field (holomorphic extension near s=1; order of vanishing = rank; leading coefficient = BSD prediction; sign from bounds on smooth sums of Frobenius traces). Global meromorphic continuation and the functional equation remain open in general.
- Strong BSD for every elliptic curve over ℚ, explicit leading coefficient for any global minimal Weierstrass equation.
- Equivariant BSD for Artin twists.
- **Additional claims the report omits** (per Rubinstein's page): Riemann hypothesis for elliptic curves over ℚ; equality of analytic ranks for conjugate weight-two eigenforms; ℓ-independence of connected monodromy groups; realization of prescribed p-primary Tate–Shafarevich groups; Sato–Tate equidistribution; **Kato's cyclotomic length formula**.

**Paper structure** (page counts from report, not independently measured): SAC I Construction and Riemann–Roch (441 pp), SAC II Comparison to Galois cohomology (546 pp), SAC III Periods, heights and regulators (641 pp), SAC IV L-functions of abelian varieties (315 pp), auxiliary Artin holomorphy; main papers: abelian varieties BSD (99 pp), strong BSD over ℚ (192 pp), Artin twists (210 pp).

**Synthetic arithmetic cohomology** — key claimed properties: complexes of "arithmetic sections" from data encoding pole widths on two axes + diagonal multiplicities, not built from a geometric surface; Riemann–Roch relates Euler characteristic to adjusted pole widths minus a sum of squares over Artin L-function zeros; H¹ length recovers zeros/multiplicities of completed Artin L-functions for suitable test divisors; comparison maps recover Galois cohomology localization sequences up to derived isomorphism; volumes from periods/heights/integral Selmer complexes compared with Euler products.

## Prior Lineage (verified in history.md)

- **Family 386 (Dec 19, 2026):** BSD *rank* conjecture for every elliptic curve over ℚ; RH for these curves and their symmetric powers; finiteness of Tate–Shafarevich groups. Via synthetic arithmetic intersection theory. Left the leading coefficient undetermined.
- **Arithmetic tensor geometry (Dec 11, 2026):** spectral geometric prices on tensors; claimed abc/ERH/Schanuel/Beal applications — see [[arithmetic-tensor-geometry]].
- Repo stats (README, verified): created 2026-10-06; 756 manuscripts / 381 families; ~42% of top-line results formalized; avg ~3 h of ChatGPT Pro thinking compute per result; ~4,000 problems posed; Apache-2.0.

## Independent Lean Verification (Rubinstein, moving target)

Michael Rubinstein (Waterloo) maintains [mrubinst.github.io/openai-bsd-lean-check](https://mrubinst.github.io/openai-bsd-lean-check/) (source + logs: github.com/mrubinst/openai-bsd-lean-check). Run from repo commit `0364b3e0` on Waterloo Math Faculty servers. **Status at 2026-12-28 03:45 UTC: compiled; post-build verification 80.2% complete:**

| Check | Result at fetch time |
|---|---|
| Module compile | 18,108/18,108 modules, **0 errors** (repo rests only on Mathlib + Lean) |
| `leanchecker` kernel replay | 18,084/18,108 |
| Comparator (11 challenge statements) | **2/11 passed** |
| Kernel checkers (nanoda, con-ron, con-leche, lean4lean, Lean kernel + paranoid build) | **3/6 passed** |
| Axiom audit | running |

Interpretation (Rubinstein's own framing): these checks test whether the Lean statements follow from Lean's three standard axioms. Whether the challenge-file definitions match the intended mathematical objects is a **separate human task**; preliminary AI statement audits and caveats are on the verification page. The low Comparator/kernel-checker pass rates mid-run mean the formalization is not yet independently confirmed.

## Verification Status (2026-12-27/28)

| Claim | Status |
|---|---|
| Family 387 exists; BSD claim wording; Dec 25 manuscript date; Dec 19 family 386 | ✓ history.md + CONTENTS.md fetched |
| Repo stats, Apache-2.0, "raw research data" framing, ~42% formalized | ✓ README fetched |
| Clay lists BSD as Active/open | ✓ claymath.org fetched |
| Rubinstein independent check page exists; 11 Comparator challenges; 18,108 modules | ✓ fetched; results mid-run (see table) |
| Page counts (2,478 pp total; per-paper) | from report; PDFs not measured |
| Lean files NumberFieldBSD.lean / StrongBSD.lean / FCStrongBSD.lean | from report; not individually inspected |
| The mathematics itself | **unverified** — extraordinary claim (Millennium problem); checks partial; repo self-caveats |
| "Released Dec 25" vs Rubinstein "released 27 Dec 07:10 UTC (manuscripts dated 25 Dec)" | minor date discrepancy; history.md heading is Dec 25 |
| README "381 families" vs family *number* 387 | family numbering evidently non-dense or README count stale — flagged, not resolved |

## Relevance to tinylab

1. **AI-driven theory construction at scale:** ~2,478 pp in short calendar time, built iteratively (ATG → synthetic intersection theory → synthetic cohomology) — a case study in model-driven research-program refinement, directly relevant to agent-automated mathematics.
2. **Verification discipline:** the two-layer check pattern (Lean kernel compilation vs statement-fidelity audit) mirrors [[factoring-trust-verification]]'s build-enforced trust base; both treat "machine-checked" ≠ "mathematically correct."
3. **Research directions (from report, sound):** extract intermediate lemmas into Lean; compare volume-comparison arguments with Arakelov/height-pairing literature; computational checks of the leading-coefficient formula on higher-rank curves; track Rubinstein's page for status changes; port fragments to Rocq/Isabelle.

## See Also

[[arithmetic-tensor-geometry]] · [[factoring-trust-verification]]