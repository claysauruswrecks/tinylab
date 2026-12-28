---
title: Gated DeltaNet-2
created: 2026-11-10
updated: 2026-11-10
type: concept
tags: [linear-attention, delta-rule, hybrid, swa, long-context, nvidia-2026, recurrent, sparse-access]
sources: [raw/articles/gated-deltanet-2.md]
confidence: medium
state: current
---
---
# Gated DeltaNet-2

A recurrent attention layer that decouples erase and write in the delta rule, using channel-wise erase and write gates instead of a single scalar gate.

## Architecture

**Core innovation:** Separates erase (key-side operation: which old associations to remove) from write (value-side operation: which new values to commit).

$$S_t = [I - k_t(b_t \odot k_t)^\top] D_t S_{t-1} + k_t(w_t \odot v_t)^\top$$

Where $b_t$ is the erase gate and $w_t$ is the write gate — channel-wise, not scalar.

## Hybrid with SWA

The paper explicitly evaluates a recurrent mixer combined with SWA:

```
Gated DeltaNet-2 → MLP → SWA → MLP
```

This is the closest match to M2R's existing SWA+Linear design. The recurrent mixer supplies compressed long-history information; SWA handles precise local interactions.

## Key Properties

- **Linear sequence-length scaling** with bounded local attention cache
- **Chunkwise WY algorithm** preserves efficient parallel training
- **1.3B model** at 100B FineWeb-Edu tokens — strongest long-context retrieval among Mamba-2, Gated DeltaNet, KDA, Mamba-3 variants
- Chunks of 64 carry recurrent state between chunks — 64 is computational chunk size, not context limit

## Caveats

- Memory capacity limited: global influence ≠ lossless recall
- Evidence at 4K context, 8K retrieval — not proven at 65K target
- Single-source page; confidence: medium

## Related

- [[linear-attention]] — the broader category
- [[fast-weight-programmers-and-linear-transformers]] — FWP/delta-rule family overview
- [[sliding-window-attention]] — the SWA component in the hybrid
- [[doc-isolation]] — recurrent state must reset at document boundaries
- [[mini-cpm-sala]] — sparse+linear hybrid at 9B scale
- [[simplified-sparse-attention-gist-tokens]] — gist-token sparse access without recurrent state
- [[kronlstm-kronecker-delta-rule]] — Kronecker Delta Rule: scalar-association correction on vec(k⊗v); reuses GDN-2's chunkwise WY/UT kernels (added 2026-12-28)
