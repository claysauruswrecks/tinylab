---
title: Gated DeltaNet-2 — Decoupling Erase and Write in Linear Attention
created: 2026-11-10
ingested: 2026-11-10
sha256: 91f57510c0658115aefd50f45d193c11f08935cfe1d9c1a71915b2677e744047
---
# Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention

**arXiv: 2605.22791v2** [cs.AI], 6 Nov 2026
**Authors:** Ali Hatamizadeh, Yejin Choi, Jan Kautz (NVIDIA)
**Code:** https://github.com/NVlabs/GatedDeltaNet-2

## Abstract

Linear attention replaces the unbounded KV cache of softmax attention with a fixed-size recurrent state, reducing sequence mixing to linear time. The bottleneck is editing this compressed memory without scrambling existing associations. Gated DeltaNet-2 replaces the single scalar gate (which controls both erasing old content and writing new content) with a **channel-wise erase gate** $b_t$ on the key axis and a **channel-wise write gate** $w_t$ on the value axis. This decouples erase and write decisions.

## Key Equations

### Basic linear attention recurrence:
$$S_t = S_{t-1} + k_t v_t^\top, \quad o_t = S_t^\top q_t$$

### Gated DeltaNet-2 update:
$$S_t = [I - k_t(b_t \odot k_t)^\top] D_t S_{t-1} + k_t(w_t \odot v_t)^\top$$

Where:
- $D_t$ — channel-wise forgetting (decay)
- $b_t$ — channel-wise erase gate (which old associations to remove)
- $w_t$ — channel-wise write gate (which new value channels to commit)

### WY chunkwise form:
The recurrence admits a compact WY form with channel-wise decay absorbed into asymmetric erase factors. Preserves efficient parallel training.

## Empirical Results

- **1.3B model** trained on 100B FineWeb-Edu tokens
- Best overall results among Mamba-2, Gated DeltaNet, KDA, and Mamba-3 variants
- Strongest gains on **long-context RULER needle-in-a-haystack** benchmarks
- Effective on multi-key retrieval (fixed-state state must separate competing associations)
- Evaluated in both recurrent and hybrid settings

## Hybrid Architecture

The paper explicitly evaluates a recurrent mixer combined with SWA:
```
Gated DeltaNet-2 → MLP → SWA → MLP
```

The recurrent mixer supplies compressed long-history information; SWA handles precise local interactions. Fixed SWA window + linear sequence-length scaling + bounded local attention cache.

## Chunk Size Note

The paper uses chunks of 64, but carries a recurrent state **between chunks**. Therefore 64 is a computational chunk size, not a 64-token context limit. Earlier chunks influence much later ones through the state.

## Caveats

- Memory capacity limited: global influence ≠ lossless recall
- Paper's reported comparisons use 1.3B models at 4K length, synthetic retrieval extending to 8K
- Not proof of reliable retrieval at 65K context target

## Related

- Gated DeltaNet (predecessor)
- Kimi Delta Attention (KDA) — channel-wise decay on key dimension
- Mamba-2 — data-dependent scalar decay
- Mamba-3 — exponential-trapezoidal discretization, complex-valued state transitions

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
