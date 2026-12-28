---
title: Coherence Lattice
created: 2026-12-26
updated: 2026-12-28
type: entity
tags: [verified, hybrid, memory, model]
sources: []
---
# Coherence Lattice

**Status:** research project (Lean theorem proving)
**Author:** whyarethis / project-89
**GitHub:** [project-89/coherence-lattice](https://github.com/project-89/coherence-lattice) (Apache-2.0)
**Related:** SpinorMind, Fold-KV, coherence-llm

## Summary

Coherence Lattice is a formal mathematics project that uses Lean 4 to prove theorems about oscillator physics, intelligence, transformers, and self-organization. It claims 3,637 proven theorems across 3,096 nodes in the project-89/Foundation repository.

## Key Hypotheses

- **"Intelligence is a scale-independent physical process"**
- **"Coherence Ascent"**: A Lyapunov argument for joint state-and-bond dynamics (the model and its memory improve together)
- **"No Neural Networks in the Substrate"**: The project explores non-neural architectures for intelligence

## Structure

- **15 modules** listing 300 theorems and 209 registered nodes
- **3,637 proven theorems** in project-89/Foundation (could not independently verify — GitHub API returned 403)
- Experimental performance is measured separately from the formal proofs

## tinylab Relevance

- **LLG dynamics**: The Lean proofs certify algebraic identities about Landau–Lifshitz–Gilbert dynamics
- **"Living bonds"**: Adaptive (plastic) coupling in oscillator networks — verified that bonds learning the drive converge faster (26 steps) than bonds learning the network's own state (still stuck at +0.25 overlap) or frozen bonds (+0.25 overlap)
- **Lyapunov convergence**: The "Coherence Ascent" is a formal version of the two-speed hybrid idea — both state and bonds improve together
- **Not relevant for**: Text prediction performance — the README explicitly states theorems certify algebraic identities, not text prediction

## References

- README: [coherence-lattice README](https://raw.githubusercontent.com/project-89/coherence-lattice/main/README.md)
- coherence-llm: [project-89/coherence-llm](https://github.com/project-89/coherence-llm)
- Foundation: [project-89/Foundation](https://github.com/project-89/Foundation)
- See also: [[spinor-mind]], [[fold-kv]], [[whyarethis]], [[tinylab_section14_survival]]
