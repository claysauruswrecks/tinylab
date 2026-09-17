---
title: Intel Emerald Rapids (5th Gen Xeon)
created: 2026-09-07
updated: 2026-09-07
type: entity
tags: [cpu, accelerator, amx, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
---

# Intel Emerald Rapids (5th Gen Xeon)

## Overview
Intel's 5th generation Xeon Platinum server CPU. Platform for AMX (Advanced Matrix Extensions) — the hardware accelerator that enables [[cpu-native-training]] of small language models.

## Key Specs
- 64 cores (Platinum 8592 example)
- 320 MB L3 cache
- 350W TDP
- AMX tensor units on every core

## AMX (Advanced Matrix Extensions)
- Introduced: Sapphire Rapids (4th Xeon)
- Present on: Emerald Rapids (5th Xeon)
- TMUL (Tile Matrix Multiply Unit): 8 tile registers
- Instruction: `tdpbf16ps` (bf16 → fp32 accumulate)
- Peak bf16 GFLOP/s: thousands per core (~16x AVX-512 on paper)
- Real performance: depends on tile config + dispatch overhead
- **Dispatch floor:** 1.4–1.5 µs per GEMM — favors few large GEMMs over many small ones

## Design Impact on Model Architecture
One AMX core sustains ~2,231 GF/s of bf16 matmul at these dimensions but pays a 1.4–1.5 µs dispatch floor. This means every design choice is about issuing **few large matrix multiplies rather than many small ones**:
- Fat GEMMs (`d_model=256`, `d_ff=640`, SWA window 256) so AMX tiles are utilized
- Few layers (6), interleaved `lin`/`swa`
- GQA-ish: 2 query heads / 1 KV head, `d_head=32`
- `OMP_NUM_THREADS=1` — one physical core, AMX owned by that thread

## Software Ecosystem
- llama.cpp / ggml AMX backend
- oneDNN
- Intel Extension for PyTorch
- [[amx-reasoning-v1-instruct]] uses PyTorch + `torch.compile` + bf16 + sampled softmax

## Related Work
- [[structure-over-scale]] — 2026 parallel CPU-native line on AMD EPYC
- [[liquid-ai]] — device-native foundation models

## See Also
- [[cpu-native-training]] — methodology using this hardware
- [[roofline]] — performance analysis pattern
- [[tiny-models-emergence]] — models trained on this hardware
- [[l2-resident]] — L2 cache residency strategy
