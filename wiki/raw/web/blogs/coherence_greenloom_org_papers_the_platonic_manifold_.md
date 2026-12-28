---
source_url: https://coherence.greenloom.org/papers/the-platonic-manifold/
ingested: 2026-12-28
kind: web-capture
sha256: 27fefe8f9d7ae603760b173f355d65e268b69cd51536e101f21b5f6a29d19cdd
---
<div id="main-content" class="page wide" role="main">

[← Home](../../index.html) <span class="sep">·</span> [Papers Archive](../../papers/#archive) <span class="sep">·</span> <span class="section-num">Flagship · v1.1.0</span>

<div class="paper-hero-header">

<div class="paper-hero-kicker">

Manuscript <span aria-hidden="true">·</span> Manifolds & Meaning

</div>

# The Platonic Manifold<span class="subtitle">What does Plato’s Key open?</span>

Do language models invent their shared geometry or discover it in language? We built a map from English with coupled oscillators on a CPU. After fitting an alignment, it matched 1,791 of 2,000 test tokens to their counterparts in GPT-2 on the first try.

<div class="paper-hero-meta">

`project-89/platonic-manifolds` 2026-12

</div>

<div class="paper-evidence">

<span class="archive-evidence">Scaling and name-only steering<span class="evidence-line preliminary">PRELIMINARY / EXPLORATORY</span></span><span class="archive-evidence">Sentence insertion<span class="evidence-line measured">MEASURED (Audited)</span></span>

</div>

<div class="paper-actions-bar">

<a href="../../labs/the-platonic-manifold/" class="btn primary">Explore the discovery →</a> <a href="../../papers/the-platonic-manifold.pdf" class="btn" target="_blank" rel="noopener">Read PDF ↗</a> <a href="#reproduce" class="btn">Reproduce ↓</a> <a href="../../agents/#verify-flagship" class="btn">Verify with an agent →</a>

</div>

<a href="../../research/platonic-manifold/" class="story-link">Explore the Platonic Manifold research programme →</a>

</div>

<figure class="paper-hero-stage">

<figcaption>A separate simulation. Each point represents one of 400 sentences. Positions interpolate 34 saved steps. At each step the alignment used 280 pairs and the score used the other 120. Compare both maps in the interactive essay.
Pause illustrations</figcaption>
</figure>

<div class="section" aria-labelledby="paper-concepts-heading">

## The Big Idea in Plain English

<div class="paper-concepts-grid">

<span class="paper-concept-num">01</span>

### Two ways to reach a map

We simulated coupled oscillators on a CPU. Without training a neural network or using backpropagation, we recovered some of the geometry GPT-2 learned. Coherence Capital rewards both agreement between neighbours and room for different ideas.

<span class="paper-concept-num">02</span>

### The same measure of crowding

Average the second-order expansion of the exponential kernel in spherical InfoNCE. Its quadratic term depends on the very quantity whose reciprocal measures diversity in Coherence Capital. This identity covers the kernel calculation before the logarithm.

<span class="paper-concept-num">03</span>

### What the controls reveal

In a 50M-token test, scrambling the text dropped GPT-2 word retrieval at rank one from 91.6% to 0.25%. Yet averaging random word vectors still retrieved 71.0% of the OpenAI sentences at rank one. Shared vocabulary alone can make pooled texts look remarkably alike.

</div>

</div>

<div class="section edition-panel" aria-labelledby="edition-heading">

Archive copy · Manuscript

## Read the evidence

Michael Sharpe · CC-BY-4.0 · v1.1.0

The small masked graph failed to beat the clustered comparison. Some steering prompts also contained the answer. Check the redacted comparison separately.

<div class="edition-links">

<a href="../../papers/the-platonic-manifold.pdf" download="">Download PDF</a>[Edition JSON](../../papers/the-platonic-manifold/edition.json)

</div>

Source and permissions

This copy predates the submission registry. We have kept the original document and its credits. Its archive entry makes no claim of independent peer review.

Read the local copy here. The owners may restrict access to their code and raw records.

[project-89/platonic-manifolds at 3b47d7660a ↗](https://github.com/project-89/platonic-manifolds/tree/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/papers/the_platonic_manifold) · [Attribution 4.0 ↗](https://creativecommons.org/licenses/by/4.0/)

Original document SHA-256 `6e306f35b9f62ad2c516ac19df0435d14bd80e62bbfd087297ab61607a83acf9`

</div>

Credits, reviews and evidence

**Evidence** · PRELIMINARY / EXPLORATORY · MEASURED (Audited)

**License** · CC-BY-4.0

**Negative results** · The small masked graph failed to beat the clustered comparison. Some steering prompts also contained the answer. Check the redacted comparison separately.

**Verify this edition** · [Verifier](https://github.com/project-89/platonic-manifolds/blob/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/papers/the_platonic_manifold/reproduce.py) · [Raw receipts](https://github.com/project-89/platonic-manifolds/tree/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/results) · [Independent audit](https://github.com/project-89/platonic-manifolds/blob/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/audits/ADVERSARIAL_AUDIT_THE_PLATONIC_MANIFOLD_2026-12-09.md) · [Follow-up review](https://github.com/project-89/platonic-manifolds/blob/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/audits/AUDIT_THE_PLATONIC_MANIFOLD_V1_1_0_REMEDIATION_2026-12-10.md) · [Notebook](https://github.com/project-89/platonic-manifolds/blob/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/notebooks/the_platonic_manifold_quickstart.ipynb)

<div class="section" aria-labelledby="paper-eq-heading">

## Interactive Core Equation

<div id="eq-paper-platonic-manifold" class="math-block">

<div class="eq-status-row">

<span class="paper-card-status"><span class="paper-status-dot proven" aria-hidden="true"></span>PROVEN (Lean 4) · Scale invariance and spectral resolution under the stated hypotheses</span>

</div>

\$\$ \begin{aligned} \htmlData{symbol=C}{\htmlClass{eq-symbol struct}{C_p(Z)}} &= \htmlData{symbol=Iphi}{\htmlClass{eq-symbol state}{I\_\phi(Z)}} \cdot \htmlData{symbol=PR_rank}{\htmlClass{eq-symbol struct}{\mathrm{PR}(Z)}}^{\htmlData{symbol=p_exp}{\htmlClass{eq-symbol param}{p}}}, \qquad D^\star(T) = \bigl\|\\k : \lambda_k^2 \> \sigma^2 / T\\\bigr\|, \\ \htmlData{symbol=Rw_gauge}{\htmlClass{eq-symbol op}{R^\star}} &= \htmlData{symbol=argminO}{\htmlClass{eq-symbol op}{\arg\min\_{R \in O(D)}}} \sum_i \\R\\ \htmlData{symbol=z_state}{\htmlClass{eq-symbol state}{z_i}} - h_i\\\_2^2 \end{aligned} \$\$

<div class="eq-provenance">

Lean 4: [`ZeroNNFrontier.infonce_second_order_eq_mean_plus_nematic`](../../lean/explorer.html?node=Foundation.Rung0.ZeroNNFrontier.infonce_second_order_eq_mean_plus_nematic) [`CoherenceCapitalLohe.coherenceCapital_PR_scale_invariance`](../../lean/explorer.html?node=Foundation.Rung0.CoherenceCapitalLohe.coherenceCapital_PR_scale_invariance) [`CoherenceCapitalLohe.coherenceCapital_PR_nystrom_selfTuning_fixedPoint`](../../lean/explorer.html?node=Foundation.Rung0.CoherenceCapitalLohe.coherenceCapital_PR_nystrom_selfTuning_fixedPoint) [`SpectralResolutionScaling.optimalDim_achieves_global_min_and_monotone_in_T`](../../lean/explorer.html?node=Foundation.Rung0.SpectralResolutionScaling.optimalDim_achieves_global_min_and_monotone_in_T) [`SpectralResolutionScaling.traceSNR_scales_linearly_in_T_while_whitening_stays_capped`](../../lean/explorer.html?node=Foundation.Rung0.SpectralResolutionScaling.traceSNR_scales_linearly_in_T_while_whitening_stays_capped) [`ZeroNNFrontier.block_domain_swap_obstruction`](../../lean/explorer.html?node=Foundation.Rung0.ZeroNNFrontier.block_domain_swap_obstruction)

</div>

</div>

</div>

<div class="section" aria-labelledby="paper-metrics-heading">

## Results and limits

<div class="ledger">

<div class="ledger-cell">

<div class="ledger-val" style="font-size:1.18em;">

89.55% / 98.25%

</div>

<div class="ledger-label">

**GPT-2 matches · first / top ten**\
PRELIMINARY / EXPLORATORY · 2,000 test tokens. Table 5, 512-dimensional oscillator map from 300M tokens. The neural comparison used 8,000 calibration pairs.

</div>

</div>

<div class="ledger-cell">

<div class="ledger-val" style="font-size:1.18em;">

0.171 ms

</div>

<div class="ledger-label">

**Frozen-key settling**\
MEASURED (Audited) · Settling time per new sentence averaged over a batch of 600 on a separate 128-dimensional map. All 1,400 original positions stayed fixed.

</div>

</div>

<div class="ledger-cell">

<div class="ledger-val" style="font-size:1.18em;">

26.6% / 1.9%

</div>

<div class="ledger-label">

**Target answer · 256 dimensions**\
PRELIMINARY / EXPLORATORY · Name-only map versus wrong name. The same 437 pairs were used for each of five models.

</div>

</div>

<div class="ledger-cell">

<div class="ledger-val" style="font-size:1.18em;">

45.8% / 28.3%

</div>

<div class="ledger-label">

**Wikipedia profiles · 768 dimensions**\
PRELIMINARY / EXPLORATORY · Unredacted versus redacted profile. The first can contain the answer. No matched wrong-subject control ran at this width.

</div>

</div>

</div>

</div>

<div id="participate" class="section paper-inquiry" aria-labelledby="paper-inquiry-title">

For you or your agent

## Take the next step

What can simulated oscillators reconstruct from the words that appear together in English?

<div class="paper-steps">

Understand

Explain the question in plain language. Describe one observation that would answer it.

Copy agent prompt

Reproduce

Trace one result to its methods and inputs. Identify any missing files before attempting a repeat.

Copy agent prompt

Challenge

Test the boundary of this result. The small masked graph failed to beat the clustered comparison. Some steering prompts also contained the answer. Check the redacted comparison separately.

Copy agent prompt

Extend

Change one condition and keep the original comparison. Specify the result that would cause you to abandon your proposal.

Copy agent prompt

</div>

<a href="../../contribute/" class="study-link">Share a replication, correction or new question →</a>

</div>

<div class="section paper-technical-stack" aria-label="Technical receipts, local reproduction, and citation">

Technical Summary, Audit Findings & Honest Scope

We recovered shared structure in language without training a neural network. After fitting an alignment with 8,000 pairs, a map built by coupled oscillators put the corresponding GPT-2 token first for 1,791 of 2,000 queries. A separate experiment inserted new sentences into an existing map in an average of 0.171 ms each across a batch. Tests of what language models can do with these coordinates are exploratory.

- PRELIMINARY / EXPLORATORY · At 256 dimensions, increasing the text from one million to 300 million tokens raised correct first choices on the same 2,000-token GPT-2 test from 584 to 1,736. Doubling the oscillator map width to 512 dimensions brought the total to 1,791.
- PROVEN (Lean 4) · The paper registers 209 nodes and 300 theorems and lemmas. The cited results include scale invariance and optimal dimension under a stylized spectral model.
- ALGEBRAIC IDENTITY · The second-order exponential kernel average from spherical InfoNCE equals a constant plus mean and nematic terms. The numerical residual was at most 2.22 × 10⁻¹⁶. The full logarithmic loss is outside this identity.
- PRELIMINARY / EXPLORATORY · On 300M English tokens using the 768-dimensional spectral solver, five frozen language models retrieved 39.0% of 388 held-out entities at rank one and 83.2% in the top ten. Corpus gains were steepest in the first 20M tokens.
- PRELIMINARY / EXPLORATORY · Across five models, widening the map from 32 to 768 dimensions raised unredacted steering from 20.7% to 45.8% and redacted steering from 12.9% to 28.3%. The 57.4% self-swap rate is a reference. The object-class oracle reached 60.4%.
- PRELIMINARY / EXPLORATORY · Combining the English map with the small curated graph reached 51.6% steering. The graph alone reached 48.6%.
- FALSIFIED / RETIRED · The small masked graph failed to outperform the clustered comparison. With cities held out of alignment, steering fell to zero in that test.
- PRELIMINARY / EXPLORATORY · Steering beyond answer class remained unconfirmed after correction for eleven comparisons. In a separate small-graph experiment holding out entity types reduced steering to 3.2%.
- PRELIMINARY / EXPLORATORY · Section 6.6 fixes projection width at 192 and samples a single layer one quarter of the way through each model. Across Pythia sizes, calibrated global CKA rose from 0.267 to 0.478. Sentence retrieval declined with mean pooling but rose with last-token readout.

<div class="paper-actions-bar" style="margin-bottom:4px;">

<a href="../../labs/the-platonic-manifold/" class="btn">Read the Interactive Essay: The Platonic Manifold →</a> <a href="../../ecosystem/" class="btn">Find the code in the project directory →</a> <a href="../../lean/explorer.html" class="btn">Open Foundation Lean 4 Explorer →</a>

</div>

Reproduce and check the evidence

`project-89/platonic-manifolds · 3b47d7660ab5`

Use a separate checkout of this revision. Read the script and its requirements first. Run from the repository root and preserve the original results.

<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-top:8px;">

**Local reproduction**

<div style="display:flex;flex-wrap:wrap;gap:8px;">

Copy command

Copy Agent Audit Prompt

<a href="https://github.com/project-89/platonic-manifolds/tree/3b47d7660ab53ae518f5d77b8ca8f07566ec881c/papers/the_platonic_manifold" class="btn" target="_blank" rel="noopener">Repository on GitHub ↗</a>

</div>

</div>

```
pip install -e .
cd papers/the_platonic_manifold && python reproduce.py
```

Cite This Manuscript (BibTeX)

<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:8px;">

**BibTeX Entry**

Copy BibTeX

</div>

```
@misc{sharpe2026platonic_manifold,
  author = {Sharpe, Michael},
  title  = {The Platonic Manifold: Coherence Capital Ascent, Algebraic Unification, and Sub-Millisecond Zero-NN Alignment of Language Models},
  year   = {2026},
  version = {1.1.0},
  publisher = {Project 89 / Green Loom Association},
  howpublished = {project-89/platonic-manifolds (papers/the\_platonic\_manifold)}
}
```

</div>

<a href="../../papers/" class="up">Papers Archive</a> <a href="../../papers/platonic-rotation/" class="next">Paper 00: The Platonic Rotation</a>

<div class="site-footer-inner">

<div class="site-footer-brand">

<img src="../../favicon.svg" class="brand-mark" width="36" height="36" /> **Coherence Lattice** <span class="site-footer-sep" aria-hidden="true">·</span> An open search for the physical principles of intelligence.

</div>

[Mission & Values](../../mission/) [Manifesto](../../manifesto/) [Vision](../../vision/) [Stewardship](../../ecosystem/) [Plan your studies](../../study/) [For Agents](../../agents/) [Support the work](../../contribute/#support) [Green Loom ↗](https://greenloom.org/) <a href="https://github.com/project-89/coherence-lattice" target="_blank" rel="noopener">GitHub Org ↗</a> [/llms.txt](../../llms.txt) [/AGENTS.md](../../AGENTS.md) [Archive](../../physics/alpha/)

Project 89 · Open science, shared tools and a public record of what we get wrong.

</div>

</div>
