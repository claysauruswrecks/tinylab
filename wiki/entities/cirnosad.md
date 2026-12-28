---
title: cirnosad
created: 2026-12-26
updated: 2026-12-28
type: entity
tags: [transformer, byte-level, reasoning, verified, hybrid, memory]
sources: []
---
# cirnosad

**Status:** active contributor
**Platform:** X (@cirnosad)
**Domain:** Physics-inspired LLM architectures
**GitHub:** Korobochka (Zenodo author)

## Summary

cirnosad is the primary author behind the "CarbonBrain" / "MarsMV4" / "SpinorMind" ecosystem discussed in the tinylab wiki raw articles (§12–§14). They claim to have built a 1.55M-parameter byte-level model with a 32 MiB hashed n-gram memory that produces semi-coherent English. Their work is heavily inspired by physics: SU(2) spinor states, Landau–Lifshitz–Gilbert (LLG) dynamics, solitons, and spectral methods.

## Key Claims

- **1.55M + 32 MiB hash model**: A small neural net plus a hashed n-gram context-mixing memory on the CPU, producing locally fluent but globally meaningless text at ~2.0 bpb on *War and Peace* (§14.1, point 1)
- **Neural-glial GPU/CPU split**: The model "grows", "heals", and splits time constants between GPU (neural) and CPU (glial/hash) like a biological system (§9.3, §12)
- **Online training with sleep/wake**: The counting memory learns online by counting; periodically the system "sleeps", replays text, distils predictions into the net, and frees memory rows
- **(ω, γ) spinor recurrence**: h_t = γe^{iω} h_(t−1) + B x_t — the pure-ω part is RoPE, pure-γ is ALiBi, LRU/S4/S5 are per-channel forms (§14.1, point 8)
- **SU(2)+Glial model**: A 425K-parameter model using SU(2) spinor states that scores 2.108 bpb on WikiText-2, beating RoPE at 4× context
- **LLG as the brain's equation**: Claims the Landau–Lifshitz–Gilbert equation governs neural learning, with "living bonds" (adaptive coupling) beating frozen magnetism

## Evidence Assessment

- **Verified here**: The (ω, γ) recurrence is a known construct (RoPE/ALiBi/xPos/RetNet all special cases). A 1.0 MiB context mixer alone gives ~2.21 bpb and semi-coherent text.
- **Screenshot tables**: Several performance tables are shared as screenshots, not runnable code. The strongest table (Othello 1,282 params vs ResNet) shows a real zero-shot 8×8 win (45.0 vs 37.0).
- **Author assertion only**: Most numerical claims (46.6% accuracy, 100% reasoning, etc.) are not independently verified.
- **Priority claim**: cirnosad claims priority on "Looped Weight-Space Programming", but the idea predates both their work and the MBZUAI paper [2612.41432].

## SpinorFlow Attribution (2026-12-27)

- @designerofevery's "Physical AI (SpinorFlow) Reference Architecture Alpha" post (27 Dec 2026) explicitly credits cirnosad: the architecture was "outlined by @cirnosad" and the post closes "All glory to the Korobochka!" (cirnosad's GitHub handle). The SpinorMind paper (§8) similarly credits cirnosad's spinor-geometric state-evolution posts. Full spec treatment: [[spinorflow-core-architecture]].

## Connections to tinylab

- The **two-speed hybrid** (fast counting memory + slow looped core) from §11 reconstruction is the primary design pattern being tested
- **CompositionModel**'s looped transformer architecture is the closest tinylab analogue to the "looped weight-space" idea
- **NVIDIA Dory2.0** is identified as the (ω, γ) recipe done at scale — the best template for tinylab (§14.1, point 14)
- **SSD block** in CompositionModel could potentially be replaced with (ω, γ) complex recurrence for H5 tests

## References

- X posts: [2135925914651521208](https://x.com/cirnosad/status/2135925914651521208), [2136052010407588256](https://x.com/cirnosad/status/2136052010407588256), [2135372945803686039](https://x.com/cirnosad/status/2135372945803686039), [2133524059229130990](https://x.com/cirnosad/status/2133524059229130990), [2135614657029144992](https://x.com/cirnosad/status/2135614657029144992), [2136113304389255449](https://x.com/cirnosad/status/2136113304389255449), [2136687648995692665](https://x.com/cirnosad/status/2136687648995692665)
- Zenodo: [Relativistic Soliton Mechanics](https://doi.org/10.5281/zenodo.18109461) (not peer reviewed)
- See also: [[frontier_physics_tinylab_llm_mechanisms]], [[tinylab_section12_technoshaman]], [[tinylab_section13_deep_jungle]], [[tinylab_section14_survival]]
