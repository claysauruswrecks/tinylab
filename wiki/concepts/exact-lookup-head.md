---
type: concept
name: exact-lookup-head
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §7.1
title: Exact Lookup Head
updated: 2026-12-26
tags: [transformer, vocabulary, attention, protocol, model, token]
---

# Exact Lookup Head

## Summary
A attention head that gives its target token score 0 and every other token −100 or lower, so the target gets weight ≥ 1 − n·e^{-100}. Used in looped weight-space programming for exact token retrieval.

## Mechanism
- Target token: score = 0 → weight ≈ 1.0
- All other tokens: score ≤ −100 → weight ≤ n·e^{-100} ≈ 0
- For n = 32K tokens: error per lookup ≤ 32K × e^{-100} ≈ 10^{-133}

## Use Case
Part of the looped weight-space programming protocol where an LLM writes algorithm steps into transformer weights. The exact lookup ensures the model can retrieve specific tokens from its vocabulary during algorithm execution.

## Prior Art
- Related to hard attention and sparse attention mechanisms
- Used in RASP (2106.06981) and Tracr (2301.05062) for exact program execution
