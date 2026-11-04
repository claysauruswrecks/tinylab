---
title: CPU-Native Training
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [cpu-native, training, amx, roofline, throughput]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# CPU-Native Training

## Overview
The methodology of deriving LM architecture from a single-core CPU roofline, then training on that same core. Pioneered by [[greg-diamos]] with [[amx-reasoning-v1-instruct]] on Intel AMX.

## Hardware Platform
- **Training:** Intel Xeon 6 (Granite Rapids / Emerald Rapids) with AMX tensor units
- **Dev / Inference QA:** Apple M4 Max (128 GB unified memory) or M4 Pro for prototyping
- **Workflow:** M4 Max for rapid iteration, Emerald Rapids for full-scale training

## Thesis
Treat per-core AMX as a new accelerator class, not "CPU inference of GPU models." A many-core CPU is a farm of independent trainers/inferencers rather than a weak GPU.

## Why This Frontier Exists
Operational need: ≥10k tok/s single-core CPU model to chew large private corpus without renting a GPU cluster. AMX on Xeons is the unlock — a matrix unit on every core.

## Key Numbers
- Train: **6,616 tok/s** on one Emerald Rapids AMX core
- L2-cache-resident decode: **14,572 tok/s**
- 4.91B tokens ≈ ~8.6 days on one core
- 32-core CPU ≈ multi-trillion-token foundation in a couple months
- Apple M4 Max inference: **500+ tok/s** (Qwen3-0.6B, Core AI GPU)

## Design Constraints (from Roofline)
- One AMX core sustains ~2,231 GF/s bf16 matmul but pays 1.4–1.5 µs dispatch floor
- Every design choice: issue **few large GEMMs** rather than many small ones
- Active params fit in L2 → cache-resident inference at 14.5k tok/s
- `OMP_NUM_THREADS=1` — one physical core, one AMX unit

## Scaling Geometry
- **Weak scaling:** N independent cores = N independent runs (perfect for mixture ablations)
- **Strong scaling:** probably not the point; GEMM is already single-core AMX
- **Expert-parallel MoE:** possible but fights "L2-resident" thesis unless routing is sticky

## Key Papers/Work
- [[amx-reasoning-v1-instruct]] — the canonical experiment
- [[outrageously-small-blog-post]] — blog post with failure diagnostics, limitations, and author self-critique
- [[structure-over-scale]] — parallel 2026 CPU-native work on AMD EPYC
- [[liquid-ai]] — device-native foundation models

## See Also
- [[roofline]] — performance analysis pattern
- [[tiny-models-emergence]] — results from this methodology
- [[l2-resident]] — L2 cache residency strategy
- [[intel-emerald-rapids]] — the server hardware platform
- [[apple-m4-max]] — Apple Silicon dev box
