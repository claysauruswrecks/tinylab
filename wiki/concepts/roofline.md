---
---
title: Roofline Analysis
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [roofline, cpu-native, amx, throughput]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Roofline Analysis

## Overview
The practice of deriving LM architecture from a single-core hardware roofline before designing the model. This is the core methodology of [[cpu-native-training]].

## AMX Roofline (One Emerald Rapids Core)
- Sustains: ~2,231 GF/s bf16 matrix multiply
- Dispatch floor: 1.4–1.5 µs per GEMM
- Design rule: issue **few large GEMMs** rather than many small ones

## Apple Silicon Roofline (M4 Max, Core AI GPU)
- Qwen3-0.6B: ~500 tok/s decode (Core AI), ~455 tok/s (MLX)
- Qwen3-8B: ~94 tok/s (Core AI), ~90 tok/s (MLX)
- Granite-4.0-H 350M: ~522 tok/s (MLX)
- Energy-efficient but lower absolute throughput than AMX for training-scale workloads

## Architecture Choices from Roofline
1. Fat-enough GEMMs (`d_model=256`, `d_ff=640`, SWA window 256)
2. Few layers (6), interleaved lin/swa
3. GQA-ish: 2 query heads / 1 KV head, `d_head=32`
4. Tied embeddings
5. `OMP_NUM_THREADS=1` — one physical core, AMX owned by that thread

## L2-Resident Inference
When active params fit in L2: 14,572 tok/s inference. Cache geometry is a first-class hyperparameter in .

## Scaling
- Per-core AMX ≈ new accelerator class, not "CPU inference of GPU models"
- Many-core CPU = farm of independent trainers/inferencers
- Weak scaling: N cores = N independent runs (perfect for mixture ablations)

## Related
-  — the methodology
- [[intel-emerald-rapids]] — the hardware platform
- [[amx-reasoning-v1-instruct]] — the trained model
- [[l2-resident]] — L2 cache residency strategy
