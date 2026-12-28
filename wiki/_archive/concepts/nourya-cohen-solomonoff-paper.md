---
title: Nourya Cohen Solomonoff Paper
ingested: 2026-09-30
source_url: https://arxiv.org/abs/2609.30063
sha256: f47fa3dfe949b3ff97b6f1315cd91e728267dd2a7386b448d6d273d23edd1acb
status: entity
state: current
sources: []
---
---
# Nourya Cohen Solomonoff Paper

The Nourya Cohen Solomonoff Paper refers to "Self-Play Pretraining with Zero Data" by acowsik, nourya-cohen, and colleagues (arXiv:2609.30063, posted 24–25 September 2026). It is named for its connection to Solomonoff induction — the idealized, uncomputable predictor that considers every program weighted by length.

## Core Claim

Two randomly initialized transformers can co-evolve on purely synthetic byte sequences from a universal Turing machine, with no natural data ever used in training, yet still exhibit predictable power-law improvements in zero-shot next-token loss on held-out natural modalities plus the emergence of in-context learning.

## Empirical Findings

Under a fixed 34-billion-token budget:

- Zero-shot validation loss on DCLM text, CIFAR-10 images, Speech Commands audio, Mutopia melodies, GRCh38 DNA, and formal-math statements all fall as power laws in self-play compute
- Observed exponents are comparable to (sometimes steeper than) those from ordinary pretraining on the same modalities
- After enough in-context examples, self-play learners solve reverse-string, stack, associative-recall, sum, and min/max tasks at near-perfect accuracy; baselines do not
- Later generator outputs produce measurably higher "epiplexity" (reusable structure) and yield stronger transfer when used as a static curriculum
- The generator spontaneously discovers arithmetic progressions, Fibonacci sequences, and low-degree polynomials

## Intellectual Lineage

- **Solomonoff (1964):** Idealized, uncomputable predictor considering every program weighted by length
- **Grau-Moya et al. (2024):** "Learning Universal Predictors" — transformers meta-trained on UTM traces can amortize Solomonoff-like induction
- **Bloem (2025):** "Universal pre-training by iterated random computation" — training on traces of random computation yields zero-shot ICL
|- **Finzi et al. (2026):** Introduced epiplexity as a compute-bounded measure of reusable structure
|- **Bennett (2023–2026):** "Bennett Weakness" — argues that generalisation comes from weakness (low overconstraint), not simplicity. The RL reward design in self-play (learning progress) sits at the junction of curriculum learning and weakness maximisation. [[bennett-weakness]]

## Interpretation

Natural data is a mixture of world-specific contingent facts and universal computable regularities. Self-play supplies only the latter; if those regularities are the statistical bottleneck, power-law improvement on natural data follows even though no natural tokens were ever seen.

## Framing

The work is an **existence proof**, not a practical recipe: models remain small (<25M parameters), the UTM is deliberately minimal, and contingent world knowledge is by construction absent. Future systems could initialize from a modest natural-data seed and then continue scaling on self-generated universal structure.

## Resources

- Paper: https://arxiv.org/abs/2609.30063
- Code: https://github.com/acowsik/self_play_pretraining
- Checkpoints: https://huggingface.co/nourya-cohen/solomonoff-paper
- Source: [self-play-pretraining-zero-data.md](../raw/articles/self-play-pretraining-zero-data.md)

## Related Concepts

- [Self-Play Pretraining](self-play-pretraining.md) — the broader concept
- [Acowsik Self-Play Pretraining](acowsik-self-play-pretraining.md) — the implementation
- [In-Context Learning](in-context-learning.md) — emergent capability
- [Epiplexity](https://github.com/shikaiqiu/epiplexity) — measure of reusable structure

## See Also

- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]
