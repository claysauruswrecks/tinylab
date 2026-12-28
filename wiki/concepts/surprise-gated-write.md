---
type: concept
name: surprise-gated-write
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.4
title: Surprise-Gated Write Strength
updated: 2026-12-26
tags: [verified, memory]
---

# Surprise-Gated Write Strength

## Summary
A delta-rule memory write strength β_t that is a sigmoid function of prediction error (surprise) and rate-of-change signals. The formula was suggested by an AI agent named "Neon" and posted by Revedelune9.

## Formula
```
β_t = β₀ · σ( a · Δ_Seebeck(t) + b · E_Faraday(t) − θ )
```

Read as ML: write strength is a sigmoid of a "difference" signal and a "rate" signal, minus a threshold.

## Toy Results
- Mean error in 100 steps after a key→value switch: 4.27 (fixed β) vs 2.47 (gated β)
- Steady state: 1.29 (fixed) vs 1.26 (gated)
- Gate adapts faster to distribution shift at no steady-state cost
- **Verified here** (toy only)

## (ω, γ) Mapping
β controls the eigenvalue along the written key: (1 − β) is the effective γ. A data-dependent γ.

## Mapping to Known Mechanisms
- Gated DeltaNet (2412.06464)
- Titans surprise-based memory (2501.00663)
- Hidden phase question: two histories with same real reading but different imaginary parts respond differently to the same pulse (B9 verified)
