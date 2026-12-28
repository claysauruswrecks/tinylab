---
title: Disentangling Memorization from Reasoning in LLMs
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [memorization, reasoning, moe, kf-ac, curvature, engram, unlearning, influence-tracing, moe-sparsity, ai-research]
sources: [raw/articles/memorization-reasoning-synthesis-report-2026.md]
confidence: medium
related: [two-speed-hybrid, counting-memory, exact-lookup-head, block-routed-moe, cosmos-moe, greg-tiny-moe-reasoning]
---

# Disentangling Memorization from Reasoning in LLMs

Synthesis of six papers separating parametric memorization (factual recall, recitation, instance storage) from procedural/algorithmic reasoning in transformers. Core question: how much benchmark performance is genuine procedural competence vs retrieval/interpolation of memorized patterns, and can the two be architecturally or interventionally separated? Source: user-provided technical report (2026-12-27); all six arXiv IDs verified via API, titles and author lists match, Engram headline numbers match the abstract verbatim.

## The Six Papers

### 1. Procedural Knowledge in Pretraining Drives Reasoning ([2411.12580](https://arxiv.org/abs/2411.12580), Ruis et al., ICLR 2025 claimed)

Influence tracing (Kronecker-factored) over 2.5B pretraining tokens of 7B/35B models; three simple math tasks vs factual QA. **Finding:** factual questions draw on disjoint document sets with the answer string among highest-influence docs; reasoning questions *share* high-influence documents containing procedural material (worked examples, formulae, code, derivations) — intermediate steps and final answers rarely appear. Models synthesize a generalizable procedural strategy rather than retrieve instances. Consistent across scales. Replication needs corpus access or proxy; kronfluence exists; LLM-judge can automate "procedural" classification.

### 2. Mixture of Parrots: Experts Improve Memorization More Than Reasoning ([2410.19034](https://arxiv.org/abs/2410.19034), Jelassi et al., ICLR 2025 claimed)

**Theory:** graph problems exist that no number of experts of a given width can solve, while a dense model with modestly larger width solves them; conversely pure memorization (random input-label pairs) is solvable by MoE with Õ(n) total parameters at small constant active count. **Empirics:** increasing experts (active params fixed) → memorization keeps improving, reasoning (MATH etc.) saturates; ~42M-active MoE reportedly outperforms a 10× denser model on closed-book retrieval (number from paper, not abstract). **Interpretation:** conditional computation stores facts efficiently; reasoning needs dense width that experts cannot substitute.

### 3. From Memorization to Reasoning in the Spectrum of Loss Curvature ([2510.24256](https://arxiv.org/abs/2510.24256), Merullo et al.)

K-FAC Fisher approximation on MLP weights; eigenbasis orders components from high curvature (shared structure) to low curvature (individual memorized examples); ablate low-curvature components (≈60% energy retained, later layers). **Reported spectrum** (approximate ranges, from paper/secondary summaries — not independently verified): pure memorization/recitation → 3–16% of original accuracy; closed-book facts → 74–86%; arithmetic-heavy math (GSM8K-style) → 66–74%; open-book retrieval + general logic → ≥95%, sometimes improved. Removes far more untargeted memorized data than BalancedSubnet at lower held-out perplexity. **Interpretation:** math looks more memory-like than pure logic under this intervention; label-free one-shot weight edit, no training data needed.

### 4. Pretraining with Hierarchical Memories ([2510.02375](https://arxiv.org/abs/2510.02375), Pouransari et al., Apple, ICLR 2026 claimed)

Small always-resident anchor transformer + large hierarchical parametric memory bank; context-dependent memory block fetched and added at train and inference; hierarchical clustering puts long-tail knowledge in memory params, common knowledge/reasoning in the anchor. **Reported headline** (from paper): 160M anchor + 18M memory slice from a 4.6B bank matches a >2× larger conventional model; scales past 21B banks; works pretraining-time and post-hoc. Architecture confirmed by abstract; specific numbers not verified against abstract.

### 5. Engram — Conditional Memory via Scalable Lookup ([2601.07372](https://arxiv.org/abs/2601.07372), Cheng et al., DeepSeek-AI + PKU)

Modernized n-gram embeddings: recent tokens hashed into large tables, retrieved vectors gated by hidden state, added to residual stream at selected layers; deterministic O(1) addressing → tables can live in host memory. **Verified verbatim from abstract (Engram-27B vs iso-parameter/iso-FLOP MoE):** MMLU +3.4, CMMLU +4.0, BBH +5.0, ARC-Challenge +3.7, HumanEval +3.0, MATH +2.4; U-shaped sparsity-allocation law governs MoE-vs-Engram split; Engram relieves early layers from static reconstruction, preserving effective depth. Official repo [deepseek-ai/Engram](https://github.com/deepseek-ai/Engram) verified: Apache-2.0, created 2026-01-12, demo script `engram_demo_v1.py`. Report's claim "incorporated into DeepSeek-V4.1" NOT confirmed in repo README — flagged. Multi-Query NIAH 84.2→97.0 from paper (not in abstract excerpt). Already cited on [[two-speed-hybrid]] and [[counting-memory]].

### 6. On Memorization of LLMs in Logical Reasoning ([2410.23123](https://arxiv.org/abs/2410.23123), Xie et al.)

Dynamically generated Knights-and-Knaves benchmark with automatic perturbation; fine-tune Llama-3-8B / GPT-4o-mini. **Findings:** near-perfect training accuracy (interpolation/memorization) but sharp drops under slight perturbation; yet generalization *also* improves with more fine-tuning — genuine reasoning develops alongside memorization. Per-sample memorization score shows strategy switching between reasoning and recall; QA-only fine-tuning (no reasoning traces) still yields reasoning gains. **Interpretation:** the memorization–reasoning boundary is not clean; "ablate memory, keep reasoning" narratives are complicated.

## Cross-Cutting Themes

1. **Spectrum, not dichotomy** — Paper 3 gives the clearest ordering: pure memorization → arithmetic/facts → open-book/pure logic.
2. **Architectural separation helps** — hierarchical parametric memory (P4) and hashed n-gram tables (P5) improve efficiency; Engram even improves reasoning by off-loading memory.
3. **Width vs expert count** — algorithmic capacity is sensitive to dense width, not expert count (P2); memory capacity scales with experts.
4. **Training dynamics couple the two** — fine-tuning on logic problems increases both memorization and reasoning (P6).
5. **Unlearning/editing** — curvature ablation suppresses recitation label-free, beating BalancedSubnet (P3).

## Verification Status (2026-12-27)

| Claim | Status |
|---|---|
| All 6 arXiv IDs, titles, author lists | ✓ verified via arXiv API (all v2/v3 entries) |
| Engram headline numbers (MMLU +3.4 … MATH +2.4), U-shaped law, early-layer relief | ✓ abstract verbatim |
| Engram repo (Apache-2.0, demo script, DeepSeek official) | ✓ GitHub fetched |
| P1 setup (2.5B tokens, 7B/35B, 3 tasks), P2 theorem + saturation, P4 architecture, P6 K&K findings | ✓ abstracts support |
| P3 spectrum percentages, P4 160M/18M/4.6B/21B numbers, P2 42M-active number, NIAH 84.2→97.0 | from paper bodies / secondary summaries — report itself flags as approximate; not independently verified |
| Venue claims (ICLR 2025 ×2, ICLR 2026, ACL 2026) | not API-verifiable; recorded as reported |
| "Incorporated into DeepSeek-V4.1" | ✗ not confirmed in repo README |
| Engram author list | report + old index entry listed 14 authors; actual v2 has 21 (Tian, Deng, Zhou, Wei, Xu, Zhang, Zhao missing) — index entry corrected |

**Confidence: MEDIUM** — papers real, abstracts support the core claims, Engram numbers verbatim; detailed per-paper numbers unverified (report flags them as approximate ranges).

## Relevance to tinylab

1. **P3 curvature edit × weight-space programming:** tinylab's looped transformers write algorithm steps into weights; a K-FAC low-curvature ablation could strip instance memorization while preserving procedural loops — a candidate cleanup step for looped weight-space programming.
2. **P2 width-vs-experts:** directly informs block-routed-moe / cosmos-moe design — expect experts to buy knowledge, not algorithmic capacity.
3. **P5 Engram:** the lookup axis is already mapped on [[two-speed-hybrid]] (lookup_ffn.py extension path) and [[counting-memory]] (CPU-side memory role); the U-shaped allocation law is a design tool for the memory/compute split.
4. **P1 influence tracing:** data attribution for curriculum design ([[littlecurriculum]], [[verifiable-reasoning-curriculum]]) — identify which pretraining docs actually drive reasoning vs recall.
5. **P6 perturbation protocol:** robustness-under-perturbation should join the verifiable-reasoning evaluation suite; saturation on static benchmarks may be interpolation.

## Implementation Roadmap (from report, condensed)

1. Reproduce the curvature spectrum (P3) on an open model — highest priority; one-shot weight edit, no training data.
2. Influence tracing on a small corpus (P1) with kronfluence.
3. Mini-Engram prototype (P5) on a 1–7B model; measure early-layer compute reduction.
4. Hierarchical memory toy (P4): cluster corpus, train anchor, learn cluster-associated blocks.
5. K&K fine-tuning study (P6) with per-sample memorization scores under perturbation.
6. MoE width-vs-experts sweep (P2) on synthetic algorithmic tasks.

**Evaluation protocol:** always report closed-book AND open-book numbers; include perturbation robustness; measure held-out perplexity after weight edits; prefer open models + synthetic/permissive data.

## Open Questions (from report)

Can the curvature edit be continuous/layer-adaptive (spare arithmetic, suppress recitation)? Does Engram help by freeing depth or by changing optimization trajectories? Can hierarchical-memory anchors shrink further if banks store limited procedural patterns? How stable is the memorization–reasoning switch under distribution shift? Can new sparsity-allocation laws combine K-FAC editing, Engram tables, and hierarchical banks?

## See Also

[[two-speed-hybrid]] · [[counting-memory]] · [[exact-lookup-head]] · [[block-routed-moe]] · [[cosmos-moe]] · [[greg-tiny-moe-reasoning]] · [[inkling-2-small-psgd-kfac]] (same Kronecker machinery as an optimizer hypothesis)