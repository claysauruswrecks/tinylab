---
title: Intel Xeon 6 (Granite Rapids / Emerald Rapids)
created: 2026-09-07
updated: 2026-12-27
type: entity
tags: [cpu, accelerator, amx, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Intel Xeon 6 (Granite Rapids / Emerald Rapids)

## Overview
Intel's current server CPU line for AMX-based [[cpu-native-training]]. Two generations in use:
- **Emerald Rapids** (5th Gen Xeon, Sapphire Rapids refresh): P-cores, AMX, 64–128 cores. The hardware for the original Diamos AMX reasoning experiment.
- **Granite Rapids** (6th Gen Xeon, Xeon 6 P-core): New P-core microarchitecture, larger AMX tiles, up to 86 cores, up to 336 MB L3. Launched September 2024. The current training workhorse.

## Key Specs

### Emerald Rapids (5th Gen Xeon)
- 64 cores (Platinum 8592 example), up to 128 cores
- 320 MB L3 cache
- 350W TDP
- AMX on every core (8 tile registers per core)

### Granite Rapids (Xeon 6 P-core, 6th Gen)
- Up to 86 cores (e.g., Xeon 6 6787P)
- Up to 336 MB L3 cache
- Up to 1,024 FP16 MAC/cycle per core (AMX)
- Up to 2,048 INT8 MAC/cycle per core
- DDR5-6400, MRDIMM-8800 support (25% more bandwidth than RDIMM)
- PCIe 5.0 (88–136 lanes), CXL 2.0

## AMX (Advanced Matrix Extensions)
- Introduced: Sapphire Rapids (4th Xeon, 2023)
- Enhanced: Granite Rapids (Xeon 6 P-core, 2024) — larger tiles, higher throughput
- TMUL (Tile Matrix Multiply Unit): 8 tile registers × 1 KB each
- Instructions: `tdpbf16ps` (bf16 → fp32 accumulate), INT8, FP16
- Peak bf16: ~1,024 FLOP/cycle/core (Granite Rapids)
- **Dispatch floor:** 1.4–1.5 µs per GEMM — favors few large GEMMs over many small ones
- AMX delivers ~16× more MAC ops than AVX-512 for BF16 models

## Design Impact on Model Architecture
One AMX core sustains ~2,231 GF/s of bf16 matmul at these dimensions but pays a 1.4–1.5 µs dispatch floor. Every design choice is about issuing **few large matrix multiplies rather than many small ones**:
- Fat GEMMs (`d_model=256`, `d_ff=640`, SWA window 256) so AMX tiles are utilized
- Few layers (6), interleaved `lin`/`swa`
- GQA-ish: 2 query heads / 1 KV head, `d_head=32`
- `OMP_NUM_THREADS=1` — one physical core, AMX owned by that thread

## Software Ecosystem
- llama.cpp / ggml AMX backend
- oneDNN (Intel's deep neural network library)
- Intel Extension for PyTorch
- amx-reasoning-v1-instruct uses PyTorch + `torch.compile` + bf16 + sampled softmax
- PyTorch AMX backend via `torch.backends.x86amx`

## Related Work
- [[structure-over-scale]] — 2026 parallel CPU-native line on AMD EPYC
- [[liquid-ai]] — device-native foundation models
- [[apple-m4-max]] — Apple Silicon dev box (complementary)
- [[apple-m4-pro]] — portable dev box

## See Also
- [[roofline]] — performance analysis pattern
- [[cpu-native-training]] — the methodology
- [[tiny-models-emergence]] — models trained on this hardware
- [[l2-resident]] — L2 cache residency strategy

<!-- merged from concepts/intel-emerald-rapids.md (archived 2026-12-27) -->

## Key Details

- **Manufacturer:** Intel
- **Generation:** Xeon Emerald Rapids (Granite Rapids microarchitecture)
- **Type:** Server CPU
- **Relevance:** Compute platform for training/running small models, particularly in CPU-native or hybrid training setups

## Compute Context

The TinyLab project tracks compute infrastructure across the spectrum from GPU clusters to CPU-native training. Emerald Rapids represents a high-core-count, memory-bandwidth-rich server platform that can be relevant for:

- **CPU-native training:** Models small enough to train entirely on CPU, as studied in the [cpu-native-training](cpu-native-training.md) concept
- **Data preprocessing:** High-core-count CPUs excel at parallel data pipeline work (tokenization, filtering, augmentation)
- **Inference:** Running tiny models at low latency on CPU-only infrastructure

## Resources

- Source material: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)
