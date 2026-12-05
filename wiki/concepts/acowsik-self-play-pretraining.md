---
title: Acowsik Self-Play Pretraining
ingested: 2026-09-30
source_url: https://arxiv.org/abs/2609.30063
sha256: f47fa3dfe949b3ff97b6f1315cd91e728267dd2a7386b448d6d273d23edd1acb
status: entity
state: current
sources: []
---
---
# Acowsik Self-Play Pretraining

Acowsik Self-Play Pretraining refers to the work by acowsik and colleagues on "Self-Play Pretraining with Zero Data" (arXiv:2609.30063), a 2026 proof-of-concept showing that two randomly initialized transformers can co-evolve on purely synthetic byte sequences produced by programs running on a universal Turing machine, with no natural data ever used in training.

## What It Is

Two randomly initialized transformers (generator + learner) co-evolve through an iterative loop:

1. **Generator** proposes short programs in a Brainfuck-like language
2. **Learner** trains by standard next-token prediction on the resulting byte strings
3. **Generator** is updated with RL using a "gradient-overlap" reward that prefers programs pushing the learner along its current learning trajectory
4. Training proceeds in interleaved rounds: sample → execute → update learner → compute rewards → update generator

## Key Innovation

The generator is **adaptive and learner-aware**, unlike prior work that used fixed random programs. The reward function is the absolute value of the AdamW-preconditioned inner product between the gradient of the learner's loss and the learner's recent parameter movement. A KL penalty toward a uniform (Solomonoff-like) prior keeps the generator from collapsing.

## Resources

- Paper: https://arxiv.org/abs/2609.30063
- Code: https://github.com/acowsik/self_play_pretraining
- Checkpoints: https://huggingface.co/nourya-cohen/solomonoff-paper

## Related Concepts

- [Self-Play Pretraining](self-play-pretraining.md) — the broader concept
- [Nourya Cohen Solomonoff Paper](nourya-cohen-solomonoff-paper.md) — the paper entity
- [In-Context Learning](in-context-learning.md) — emergent capability

## See Also

- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]
