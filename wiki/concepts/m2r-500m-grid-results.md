---
---
title: M2R 500M Grid Results
created: 2026-10-16
updated: 2026-10-16
type: concept
tags: [training, grid, 500m, benchmark, empirical, convergence, speed, generalization, simcot, codi, coconut, bug, 2d-body, generation]
sources: [bench/output/grid_metrics.jsonl, logs/train-fast-10-500M-v3.log, bench/output/fastest10.yaml]
confidence: high
state: current
---

# M2R 500M Grid Results

## Overview

Expanded grid analysis beyond the initial 250M sweep. Full grid sweep completed 242 experiments (232 successes, 10 duplicates flagged as "failed"). Top-10 selected for 500M training run. All 10 completed.

## Full Grid Sweep Results (232 successful experiments)

### Architecture Family Summary

| Family | Variants | Avg Loss | Avg Train TPS | Avg Infer TPS | Avg Efficiency |
|--------|----------|----------|---------------|---------------|----------------|
| codi | 15 | 10.43 | 153,384 | 122 | 14,921 |
| composition | 11 | 13.31 | 125,971 | 43 | 9,467 |
| hybrid | 17 | 10.11 | 14,025 | 28 | 1,384 |
| lotus | 11 | 10.81 | 135,423 | 84 | 12,642 |
| simcot | 15 | 10.14 | 144,885 | 120 | 14,350 |
| v0 | 18 | 9.61 | 14,816 | 34 | 1,341 |
| v0-coconut | 18 | 10.79 | 155,483 | 90 | 14,357 |
| v0-looped-sandwich | 24 | 10.08 | 34,564 | 9 | 3,425 |
| v0-rlt | 7 | 9.93 | 9,011 | 1 | 916 |
| v1 | 18 | 9.66 | 20,350 | 64 | 1,784 |
| v2 | 17 | 10.17 | 19,765 | 46 | 1,942 |

Plus 14 sub-family variants (v0-allswa-*, v0-d192, v0-fprm).

### Top 20 by Efficiency Ratio (throughput × inference)

1. **v0-coconut** — loss=10.71, train=265k, infer=174, eff=24,754
2. **v0-coconut** — loss=11.10, train=252k, infer=158, eff=22,682
3. **codi** — loss=10.02, train=226k, infer=167, eff=22,508
4. **codi** — loss=10.03, train=225k, infer=168, eff=22,424
5. **codi** — loss=10.03, train=223k, infer=166, eff=22,220
6. **codi** — loss=10.03, train=221k, infer=166, eff=22,000
7. **simcot** — loss=9.98, train=212k, infer=156, eff=21,218
8. **simcot** — loss=9.98, train=211k, infer=162, eff=21,170
9. **codi** — loss=10.30, train=217k, infer=152, eff=21,082
10. **simcot** — loss=9.98, train=208k, infer=164, eff=20,814
11. **simcot** — loss=10.06, train=207k, infer=148, eff=20,631
12. **simcot** — loss=9.98, train=205k, infer=161, eff=20,561
13. **codi** — loss=10.45, train=214k, infer=127, eff=20,469
14. **simcot** — loss=9.90, train=195k, infer=125, eff=19,702
15. **v0-coconut** — loss=10.79, train=198k, infer=97, eff=18,332
16. **v0-coconut** — loss=10.79, train=196k, infer=95, eff=18,202
17. **v0-coconut** — loss=10.79, train=196k, infer=97, eff=18,161
18. **v0-coconut** — loss=10.79, train=196k, infer=96, eff=18,137
19. **v0-coconut** — loss=10.79, train=195k, infer=96, eff=18,082
20. **lotus** — loss=10.47, train=189k, infer=139, eff=18,037

### Key Patterns

**Pattern 1: Window size — smaller is faster, bigger is more accurate**

- `window=64` consistently beats `window=128` and `window=256` on throughput.
- `window=256` sometimes gets slightly lower loss (simcot: 9.90 vs 10.06 at window=64).
- Trade-off: smaller window = faster inference but narrower context.

**Pattern 2: LR sensitivity is low at 250M tokens**

- simcot LR range [0.0001–0.001]: loss delta = 1.06
- codi LR range [0.0001–0.001]: loss delta = 1.94 (more sensitive)
- lotus LR range [0.0001–0.001]: loss delta = 0.96
- All variants produce similar loss within each family.

**Pattern 3: The "two-speed" phenomenon — every model has fast and slow variants**

- 10 model names have duplicate entries with identical loss but 1.7x–283x throughput difference.
- Same model, same architecture, same loss — but one runs many times faster.
- Likely threading or caching effect: fast runs hit CPU caches or run with different OMP thread counts.
- Inference speed tracks with throughput: fast runs also have better inference.

**Pattern 4: d_model scaling shows diminishing returns**

- v0 d=128: avg_loss=9.51, train_tps=15,093, params=2.4M
- v0 d=192: avg_loss=10.19, train_tps=15,436, params=3.6M
- v0 d=256: avg_loss=10.10, train_tps=15,550, params=4.8M
- v0 d=512: avg_loss=10.09, train_tps=9,304, params=9.5M
- Bigger d_model does not help — d=128 is the sweet spot for v0.

**Pattern 5: Layer count creates a U-curve for loss**

- 1-layer v0: avg_loss=9.39 (best)
- 2-layer v0: avg_loss=10.21
- 3-layer v0: avg_loss=10.11
- 4-layer v0: avg_loss=10.12
- 6-layer v0: avg_loss=10.24
- 12-layer v0: avg_loss=10.15
- 1-layer is actually best for v0. Deeper models do not help at 250M tokens.

**Pattern 6: The "composition" model is broken**

- All 11 composition variants have loss=13.26 — 3x worse than any other model.
- Same params (~4.7M), same throughput (~126k tok/s), identical loss across all n_layers variants.
- This is a systematic bug — likely a data loading issue or loss computation error.

**Pattern 7: RLT models are "loss-first" — terrible speed, good compression**

- v0-rlt: loss=9.93, train_tps=9,011, infer_tps=1
- Designed for loss compression, not deployment speed.
- 10x slower than simcot/codi but lower loss.

**Pattern 8: Looped-sandwich is the "flat line" model**

- All 24 variants produce nearly identical loss (~10.08).
- Changing depth (n_layers 2–12, loop_r) does not affect loss.
- Architecture seems stuck at a local minimum — changing parameters does not help.
- Throughput range: 366–103,712 tok/s (283x range) — extreme two-speed behavior.

**Pattern 9: Efficiency ratio encodes model-family-specific constants**

- v0-coconut: ~14,357 avg efficiency
- codi: ~14,921 avg efficiency
- simcot: ~14,350 avg efficiency
- lotus: ~12,642 avg efficiency
- These suggest model-family-specific constants (likely related to FLOPs-per-token or memory access patterns).

**Pattern 10: Loss per million params — best efficiency**

- v0 1-layer d=128: ~0 loss/param(M) (loss near 0 for converged runs)
- simcot: 0.57 loss/param(M) (best among high-throughput models)
- codi: 0.53 loss/param(M) (slightly better but higher loss)
- v0-coconut: 4.08 loss/param(M) (worst efficiency but fastest)

## 500M Token Training Run (train-fast-10)

### Status

All 10 experiments completed.

### Results

| # | Model | Time | Key Observation |
|---|-------|------|-----------------|
| 1 | v0-coconut seq_len=512 | 601s | Overfitting at 500M (val loss 0.0129) |
| 2 | v0-coconut seq_len=1024 | 588s | Similar overfitting pattern |
| 3 | codi lr=0.0005 | 917s | Completed |
| 4 | codi lr=0.001 | 930s | Completed |
| 5 | codi base | 904s | Completed |
| 6 | codi lr=0.0001 | 966s | Completed |
| 7 | simcot lr=0.001 | 1,144s | Completed |
| 8 | simcot base | 1,096s | Completed |
| 9 | simcot lr=0.0005 | 1,050s | Completed |
| 10 | simcot lr=0.0001 | 1,056s | Completed |

### Loss Spike Bug in simcot 500M Runs

**The simcot-lr-0p0001 run (the one you spotted in the log) shows a dramatic collapse-recovery cycle:**

- First loss < 1.0 at **step 2100** (loss=0.0068)
- 78 total steps with loss < 1.0 (out of 305 total)
- 12 steps with loss > 8.0
- Min loss: **0.0001** at step ~12,500
- Max loss: **11.08** at step ~17,800
- Final checkpoint: loss=0.0010, val_loss=0.0006

The model collapses to near-zero loss (learning to predict its own degenerate output) then recovers to oscillating between 0.18 and 11.08. This is the classic signature of a **degenerate local minimum**.

### The 2D-Body Generation Bug

**Root cause of the garbage I/O snapshots: the `full_io_snapshot` function generates only 4 tokens for 2D-body models (simcot, codi, lotus, coconut, RLT).**

At `train.py:2524`:
```python
_is_slow = any(_k in _name for _k in [
    "RLTModel", "CoconutModel", "FPRMModel", "LotusModel",
    "CodiModel", "SimCoTModel", "CompositionModel", "SandwichModel",
])
_snap_tokens = 4 if _is_slow else 64
```

All 2D-body models get `max_new_tokens=4`. The generation loop at `train.py:973-1070` works like this:

1. `body()` takes `[B, T]` input and returns `[B, d_model]` — a single vector aggregating the entire sequence
2. `tied_logits()` maps that vector to vocabulary logits
3. `argmax()` picks the next token
4. The token is appended and `body()` is called again on the extended sequence

**The bug:** The model has collapsed to a degenerate state where `argmax` always picks the same token. With `max_new_tokens=4`, it generates 4 copies of that token. This produces the garbage we see:

- `"vasvasvas"` — repeating the same token
- `"ributionributionribution"` — repeating a subword
- `"...."` — repeating a punctuation token
- `",,,,"` — repeating a punctuation token
- `"is is is is"` — repeating a word token
- `"�..."` — corrupted byte token
- `""` — empty (just pad tokens)

**The loss values (0.01 to 12.6) confirm this:** The model is not learning meaningful patterns. It's stuck in a local minimum where it outputs 4 tokens of the same repeated token.

**Why the loss is erratic:** The loss computation uses `model.loss()` which calls `align_next_token()` with `last_position_only=True` for 2D-body models. This means the loss is computed on only the **last position** of the sequence. When the model is in a collapsed state (outputting the same token repeatedly), the loss at the last position can be very low (0.0001) or very high (11.08) depending on what the target token happens to be at that position.

**Fix:** Increase `max_new_tokens` for 2D-body models from 4 to 64 (or remove the `_is_slow` distinction entirely). This will show the full generation trajectory and make debugging easier. The current 4-token limit masks the problem.

### Overfitting Observation

v0-coconut variants show **heavy overfitting** at 500M tokens:
- Val loss drops to 0.0129 (from ~10.7 at 250M)
- Loss trajectory is volatile
- This confirms LittleCurriculum is fully memorizable at this token budget

## See Also

- [[m2r-250m-grid-results|M2R 250M Grid Results]] — initial grid sweep
- [[m2r-training-empirics|M2R Training Empirics]] — analysis and patterns
- [[m2r-architecture|M2R Architecture]] — model definitions
- [[m2r-simcot-loss-spike-bug|Bug — simcot 500M Loss Spikes]] — investigation todo
