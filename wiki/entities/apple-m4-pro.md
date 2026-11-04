---
title: Apple M4 Pro
created: 2026-11-03
updated: 2026-11-03
type: entity
tags: [cpu, accelerator, cpu-native]
sources: []
confidence: medium
state: draft
sources: [raw/benchmarks/apple-silicon-llm-bench.md]---

# Apple M4 Pro

## Overview
Apple's mid-tier SoC (2024). Built on second-gen 3 nm. Used as a portable dev box for LLM prototyping and inference testing.

## Key Specs (14-core CPU variant)
- **CPU:** 14 cores (10 performance + 4 efficiency)
- **GPU:** 20 cores, hardware-accelerated ray tracing
- **Neural Engine:** 16-core
- **Unified Memory:** up to 64 GB, 273 GB/s bandwidth
- **Media Engine:** hardware-accelerated H.264, HEVC, ProRes, AV1 decode
- **Thunderbolt:** Thunderbolt 5 (up to 120 Gb/s)
- **Available in:** MacBook Pro 14/16-inch (2024), Mac mini (2024)

## LLM Inference Performance (M4 Pro, 48 GB)
From [aphrodite-engine PR #1415](https://github.com/dphnAI/aphrodite-engine/pull/1415), Qwen3-0.6B BF16, batch 1:
- CPU backend: 110 tok/s prefill, 22.1 tok/s decode
- MPS backend: 2,415 tok/s prefill, 14.8 tok/s decode
- MLX (LMStudio): 1,318 tok/s prefill, 138.5 tok/s decode

MLX dominates decode throughput on M4 Pro. MPS prefill is fast but decode is limited by kernel overhead.

## Development Role
- **Portable dev box:** Code review, small-model training, inference prototyping
- **Inference QA:** Validate quantization and long-context on Apple Silicon before deploying to AMX servers
- **Complement to AMX:** M4 Pro handles inference testing; Emerald Rapids handles training

## Related
- [[apple-m4-max]] — top-tier Apple dev box
- [[intel-emerald-rapids]] — training hardware (server)
- [[cpu-native-training]] — the methodology
