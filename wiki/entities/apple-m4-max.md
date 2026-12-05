---
---
title: Apple M4 Max
created: 2026-11-03
updated: 2026-11-03
type: entity
tags: [cpu, accelerator, cpu-native]
sources: [raw/benchmarks/apple-silicon-llm-bench.md]
confidence: medium
state: draft
---

# Apple M4 Max

## Overview
Apple's top-tier laptop/server SoC (2024–2025). Built on second-gen 3 nm. The primary dev box for on-device LLM inference and prototyping, paired with Intel Xeon/AMX servers for CPU-native training.

## Key Specs (16-core CPU variant)
- **CPU:** 16 cores (12 performance + 4 efficiency)
- **GPU:** 40 cores, hardware-accelerated ray tracing
- **Neural Engine:** 16-core, up to 2x faster than M3 generation
- **Unified Memory:** up to 128 GB, 546 GB/s bandwidth
- **Media Engine:** dual video encode, dual ProRes encode/decode, AV1 decode
- **Thunderbolt:** Thunderbolt 5 (up to 120 Gb/s)
- **Available in:** MacBook Pro 14/16-inch (2024), Mac Studio (2025)

## LLM Inference Performance (M4 Max, 128 GB)
Benchmarks from [apple-silicon-llm-bench](https://github.com/john-rocky/apple-silicon-llm-bench), macOS 27 beta, greedy decode, batch 1:

| Model | Core AI GPU (tok/s) | MLX (tok/s) | llama.cpp Metal (tok/s) |
|---|---|---|---|
| Qwen3-0.6B | ~500 | 455 | — |
| Qwen3-8B | 94 | 90 | — |
| Nemotron-3 Nano 30B-A3B | — | 159.7 | 86.2 |
| Nemotron-3 Nano 4B | — | 176.8 | 88.4 |
| IBM Granite-4.0-H-Tiny | — | 202.2 | 117.3 |
| Granite-4.0-H 350M | — | 521.7 | 282.5 |
| Granite-4.0-H 1B | — | 275.8 | 141.9 |

Core AI (Apple's native runtime) is the fastest for small models (0.6B–8B). MLX leads on energy efficiency and larger models. llama.cpp Metal is a solid fallback but typically 2–3× slower than MLX at same quantization.

## Development Role
- **Prototyping:** Fast iteration loop for model code, tokenizer changes, inference scripts
- **On-device testing:** Validate quantization, speculative decoding, and long-context behavior
- **Complement to AMX servers:** M4 Max handles inference QA and small-model training (under 1B); Emerald Rapids handles full-scale CPU-native training (6M–500M+)

## Related
- [[intel-emerald-rapids]] — training hardware (server)
- [[cpu-native-training]] — the methodology
- [[l2-resident]] — cache residency strategy
- [[roofline]] — performance analysis
