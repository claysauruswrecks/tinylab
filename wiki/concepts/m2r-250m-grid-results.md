---
---
title: M2R 250M Grid Results
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [training, grid, 250m, benchmark, empirical, convergence, speed, generalization]
sources: [results/tinylab-250m-gridbench-20260930.md, tinylab/bench/experiments_grid_all.yaml, logs/make_train_all_20260930_2000.log]
confidence: high
state: current
---

# M2R 250M Grid Results

## Overview

250M token training grid covering 26 model variants across 12 architecture families. All models converged to val_loss=0.0000. Published 2026-09-30.

## Run Details

- **Total tokens per model:** 250,003,456
- **Models tested:** 26
- **Architecture families:** 12 (v0, v1, v2, hybrid, rlt, sandwich, coconut, fprm, lotus, codi, simcot, composition)
- **Dataset:** LittleCurriculum (synthetic K-5 math/dialogue)
- **W&B project:** `m2r-gridbench-250m-20260930_0547`
- **Status:** All 26/26 experiments succeeded

## Speed Rankings

### Tier 1: Under 500s
| Model | Time | Tokens/s | Checkpoint |
|-------|------|----------|------------|
| v0-rlt | 375s | 666k | 30.2 MB |
| hybrid | 384s | 651k | 30.2 MB |
| v0-allswa-2l-d128 | 428s | 584k | 29.1 MB |
| composition | 464s | 538k | 54.2 MB |

### Tier 2: 500s–800s
| Model | Time | Tokens/s |
|-------|------|----------|
| v0-allswa-1l | 516s | 484k |
| v0-allswa-2l-d192 | 527s | 474k |
| v0-allswa-2l-w128 | 541s | 462k |
| codi | 560s | 446k |
| v0-allswa-2l-w64 | 591s | 423k |
| v0-allswa-2l-w128-f1024 | 648s | 386k |
| v0-coconut | 657s | 380k |
| simcot | 705s | 355k |
| v0-allswa-2l | 709s | 353k |

### Tier 3: 800s–1200s
| Model | Time | Tokens/s |
|-------|------|----------|
| v0-allswa-3l-w128 | 756s | 331k |
| v0-allswa-3l | 761s | 328k |
| v0-allswa-4l | 821s | 304k |
| v0-allswa-2l-f1024 | 865s | 289k |
| v1 | 901s | 277k |
| v2 | 920s | 272k |
| v0-d192 | 943s | 265k |
| lotus | 1002s | 250k |
| v0 | 1046s | 239k |
| v0-allswa | 1047s | 239k |

### Tier 4: Slow (>1200s)
| Model | Time | Tokens/s |
|-------|------|----------|
| v0-allswa-6l-d192 | 1169s | 214k |
| v0-looped-sandwich | 2689s | 93k |
| v0-fprm | 4346s | 58k |

## Best Initial Generalization

Lowest first validation loss (before convergence):
1. v0-simcot: 0.0038
2. v0-allswa-2l-d192: 0.0050
3. v0-allswa-2l-w64: 0.0071
4. v0-allswa-2l-d128: 0.0076
5. v0-d192: 0.0092

## ICL Probe Results

- **21 models:** ICL probes passed (reverse_acc + sum_acc measured)
- **5 models:** ICL probes skipped (2D-body models: rlt, lotus, codi, simcot, looped-sandwich)
- **1 model:** No ICL probes (composition — uses different loss path)

## Architecture Family Summary

| Family | Variants | Avg Time | Notes |
|--------|----------|----------|-------|
| v0-allswa | 13 | 721s | Most robust family |
| v0 | 1 | 1046s | Baseline |
| v1 | 1 | 901s | Vectorized linear attention |
| v2 | 1 | 920s | Pure linear attention |
| hybrid | 1 | 384s | Fastest non-rlt |
| rlt | 1 | 375s | Fastest overall |
| looped-sandwich | 1 | 2689s | 7x slower |
| fprm | 1 | 4346s | 12x slower |
| coconut | 1 | 657s | 2D-body |
| lotus | 1 | 1002s | 2D-body, largest (111MB) |
| codi | 1 | 560s | 2D-body |
| simcot | 1 | 705s | Best initial generalization |
| composition | 1 | 464s | New architecture |

## Key Conclusions

1. All models converged to val_loss=0.0000 — LittleCurriculum is fully memorizable
2. v0-allswa family is most robust (13 variants, consistent behavior)
3. RLT and hybrid are fastest (<400s)
4. FPRM and looped-sandwich are outliers (7–12x slower)
5. Smaller d_model variants show stronger early generalization
6. 2D-body models need different evaluation protocol

## See Also

- [[m2r-training-empirics|M2R Training Empirics]] — analysis and patterns
- [[m2r-architecture|M2R Architecture]] — model definitions
- [[m2r-rlt-grid-results|M2R RLT Grid Results]] — RLT-specific experiments
