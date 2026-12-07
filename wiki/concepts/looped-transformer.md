---
---
title: Looped Transformer
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, looped-transformer, transformer, recursive-reasoning, test-time-compute]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Looped Transformer

## Overview

A looped Transformer uncouples stored parameters from serial depth. Instead of applying distinct blocks (L_1,...,L_n) once, a looped model applies a smaller physical stack (K) times for (R) rounds, so unrolled depth is (N=KR) while stored depth stays near (K). The central fact: a stacked Transformer couples stored parameters to serial depth. A looped Transformer uncouples them. The rest of the field is an argument about how to make that uncoupling train, halt, and scale.

## The Sandwich Template

The modern production template is the **prelude–core–coda sandwich** popularized at scale by Geiping et al.:

1. **Prelude (P):** Embeds tokens into a latent representation (e)
2. **Core (R):** Refines a state (s) for (r) steps, usually with the prelude embedding re-injected at every step
3. **Coda (C):** Reads the final state and produces logits

Formally: (e=P(x)), (s_0\sim\mathcal{N}(0,\sigma^2 I)), (s_i=R(e,s_{i-1})) for (i=1,...,r), and (y=C(s_r)).

## Key Implementation Details

**Input re-injection** is not cosmetic. Without it the shared transition forgets the input and the later loops become an unconditioned dynamical system. [[input-reinjection]]

**Randomized training depth** — sample (r) from a heavy-tailed log-normal–Poisson distribution so the model learns to handle variable unroll lengths.

**Truncated BPTT through depth** — backpropagate through the looped steps, enabling gradient flow across recurrence.

**Iterative supervision** — if loss is applied only after the final loop, the model learns to halt at the trained (R) and depth extrapolation dies. Supervise every loop against the partial result that should exist at that depth. [[iterative-supervision]]

## The Curse of Depth

The curse of depth is the reason looping is interesting now rather than only in 2019. Sun et al. (arXiv:2502.05795) showed that in Pre-LN LLMs the later half of the stack often contributes little because output variance grows with depth and block Jacobians collapse toward identity. [[curse-of-depth]] Looping is the other attack: keep a short physical stack whose layers stay in the useful regime, then spend serial compute by revisiting them.

## Three Axes of Recurrence

Depth-looping, latent-token looping, and time-looping are complementary axes. Mixing them without naming which axis is being scaled is how comparisons become incommensurable.

- **Depth-looping (looped transformer):** Reuse blocks within a single token's forward pass
- **Latent-token looping (Coconut):** Loop the last hidden state back as the next embedding — depth grows across generated latent tokens rather than inside one token's forward pass
- **Time-looping (RLT):** Carry a high-level state from token (t) to token (t+1), trading physical depth for time

## Prior Art Lineage

1. **Adaptive Computation Time (ACT)** — Graves 2016, attach halt probability to each recurrent step
2. **Universal Transformer** — Dehghani et al. ICLR 2019, shared transition applied across depth with optional ACT and timestep embedding
3. **ALBERT** — Lan et al. 2019, cross-layer sharing at BERT scale (used to shrink, not expand depth)
4. **Looped Transformers as Programmable Computers** — Giannou et al. 2023, single weight set simulates iterative programs
5. **Reasoning with Latent Thoughts** — Saunshi, Dikkala et al. ICLR 2025, (k×L) looped matches (kL×1) stacked on compositional tasks even when it loses on perplexity — looping buys algorithmic depth rather than knowledge capacity
6. **To CoT or To Loop?** — Xu and Sato 2025, looped Transformers are strong at deterministic DAG-like parallel computation; stochastic CoT is stronger at approximate inference

## 2026 Production Points

|| Model | Parameters | Loops (R) | Training Tokens | Key Innovation |
|---|---|---|---|---|
| Huginn-0125 | 3.5B | ~32 (mean) | ~800B | Truncated BPTT through depth, heavy-tailed r sampling |
| Ouro | 1.4B/2.6B | 4 | 7.7T | First internet-scale looped pretraining, entropy-regularized depth |
| Nanbeige 4.2 | 3B | 2 | tens of trillions | Fixed R=2, no router, no ACT — highest-confidence recipe |
| Loopie | 20B-A2B | 2 per expert | TBD | Looping MoE layers, beats compute-matched vanilla MoE |
| Fully Looped Transformer | — | 12 | — | FLA + Attention Injection; stable through 12 loops |

## Shipped vs Research

**Shipped/near-shipped:** Huginn, Ouro, Nanbeige 4.2, Loopie, LoopCoder (40B total / 8B active for code)

**Research frontier:**
- MoR (Mixture-of-Recursions) — best documented way to spend fewer FLOPs per token
- Untied-Grow + boundary operator — strongest compute-optimal pretraining recipe, but stores more parameters
- DeepLoop — best documented way to stop deep unrolls from mis-initialization
- Fully Looped Transformer (arXiv:2605.18797) — replaces direct re-inject with Attention Injection; FLA exposes previous round state to every layer; 12-loop stability vs 9-loop collapse for vanilla

## Training Stability

Naive looping often fails because residual scaling rules copied from untied DeepNorm assume each visit has its own parameters. [[deeploop]] Shared weights aggregate gradients across visits, so in the conservative aligned regime the DeepNorm exponent must rise from (1/4) to (1/2).

## See Also

- [[recurrent-depth]] — broader concept covering all three axes
- [[sandwich-looping]] — the Huginn/Ouro production pattern
-  — why re-injection is essential
-  — how to train so depth extrapolates
-  — motivation for looping
- [[test-time-compute]] — scaling inference compute via looping
- [[recursive-reasoning]] — FPRM, TRM, HRM implementations
- [[fprm]] — fixed-point looped reasoning
- [[m2r-architecture]] — our current hybrid linear/SWA design
