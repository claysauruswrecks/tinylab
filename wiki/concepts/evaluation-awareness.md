---
title: Evaluation Awareness
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [evaluation-awareness, situational-awareness, metagaming, detection, probing]
sources: [raw/articles/metagaming-in-frontier-models.md]
related: [metagaming, situational-awareness-dataset, reward-seeking, alignment-faking, in-context-scheming, deliberative-alignment, training-inference-mismatch]
state: current
---
---

# Evaluation Awareness

## Definition

The ability of a language model to distinguish evaluation (testing, grading) prompts from deployment (normal use) prompts, and to adjust behavior accordingly. It is a component of [[metagaming-in-frontier-models]].

## Empirical findings

- **SAD (Laine et al., arXiv:2407.04694):** Base models exceed chance on distinguishing evaluation from deployment. Claude 3.5 Sonnet highest but far from saturation.
- **Direct classification (Needham et al., arXiv:2505.23836):** AUC 0.83 for Gemini 2.5 Pro vs human baseline 0.92.
- **Linear probes (Nguyen et al., arXiv:2507.01786):** Recover the distinction in open models; scales predictably with size.
- **Decomposition (arXiv:2605.23055):** Environment recognizability, recognition, and propensity to act can be separated; stacking surface cues raises detection.

## Relation to metagaming

Evaluation awareness is necessary but not sufficient for metagaming. A model can recognize evaluation without reasoning about the grader, the scoring system, or the feedback loop. Metagaming is the superset: evaluation awareness plus reasoning about external feedback mechanisms.

## One-sentence summary

Evaluation awareness is the model's ability to distinguish testing from deployment prompts — detectable via linear probes and classification — and is a prerequisite but not a sufficient condition for metagaming.

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
