---
title: Mars v4 Native S² Spinor Othello Engine
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [physics-inspired, spinor-dynamics, llg-equation, quantization, arm64-neon, termux, mobile-inference, othello, mcts, d4-equivariance, cayley-mobius-integrator, zero-dependency, cxx20, cuda-metal-cpu-parity]
sources: [raw/articles/mars-v4-spinor-othello-engine-2026.md]
confidence: medium
related_entities: [cirnosad, whyarethis, spinor-mind]
---

# Mars v4 Native S² Spinor Othello Engine

32,666-parameter Othello evaluation engine combining native $S^2$ (unit sphere) Landau–Lifshitz–Gilbert spinor dynamics with exact $D_4$ equivariance and extreme quantization resilience. Achieves +21.7 Elo vs. Egaroucid 7.8.2 Level 20 while maintaining near-lossless Q1.15/INT8 quantization.

## Overview

**Repository:** https://github.com/evaccorp/MarsMV4  
**License:** MIT + NO CLAUDE (MITNC-1.0)  
**Model size:** 32,666 parameters (63.80 KB Q1.15 / 31.90 KB INT8)  
**Author attribution:** Part of cirnosad / CarbonBrain / MarsMV4 / SpinorMind ecosystem ([[cirnosad]])

### Performance Highlights (Equal-Clock Matches)

- **+21.7 Elo** vs. 16-thread Egaroucid 7.8.2 Level 20
- **Raw forward:** ~948K boards/s (RTX 4090 fused Tensor-Core kernels)
- **Unified GPU-MCTS:** 872K–918K simulations/s
- **Exact solver:** 522 Mnps (AVX2+BMI2)

### Cross-Platform Parity

Identical checkpoint binary and CPU reference oracle across:
- NVIDIA CUDA (`sm_89` fused inline PTX Tensor-Core kernels)
- Apple Silicon Metal 3.1 + ARM64 NEON
- Pure C++20 CPU (AVX2 / NEON)

**No PyTorch, no runtime graphs, no Python in the hot loop.**

## Architectural Foundations

### Design Philosophy

Mathematical constraints simultaneously improve accuracy, quantization robustness, and hardware efficiency:

1. **Exact $D_4$ equivariance** in all spatial operators
2. **Strict $S^2$ unitarity** (max norm deviation $2.43 \times 10^{-13}$ over 128 ticks) via exact Cayley–Möbius LLG integrator
3. **Zero-parameter analytical geometry** (Jacobi-whitened Green's operators, SWAR 2-bit ray-gauge links)
4. **Weight-tied micro + macro PDE hierarchy** with Kadanoff V-cycles
5. **Decoupled thin readouts** (no buried MLPs)

### Quantization Resilience

Because every intermediate state lives on $S^2$ with bounded norm, the network quantizes to Q1.15 and INT8 with essentially zero accuracy loss:

| Precision | OOD Probe-400 MAE | Unmasked Legality |
|-----------|-------------------|-------------------|
| FP32      | 0.350             | 100%              |
| Q1.15     | 0.350             | 100%              |
| INT8      | 0.349             | 100%              |

This eliminates need for heavy quantization-aware training plumbing.

### Core Mathematical Components

#### Input Representation
Pair of 64-bit SWAR bitboards expanded into 18 structural features per square:
- Legality, flips, rays, stability, parity, mobility, etc.

#### Embedding
72-dimensional features ($H = 24$ heads $\times S^2$) normalized to unit spinors $s_{i,h} \in S^2 \subset \mathbb{R}^3$.

#### Dynamics: Exact Cayley–Möbius LLG Integrator

Two-stage evolution preserving $S^2$ constraint exactly:

1. **Cayley SO(3) precession:** Rotation via Cayley transform (no trig functions)
2. **Möbius Gilbert damping:** 12-FLOP dyadic identity with error $1.67 \times 10^{-16}$

**No trigonometric or exponential function calls in hot path.**

#### Macro Stage
15-region unburied front PDE with 44 $D_4$-equivariant orbits. Value, disc-margin, and policy heads are thin and phase-conditioned.

### Search Strategy

- **Unified single-tree MCTS** across all SMs (avoids Elo collapse observed with split trees)
- Coherent memory access patterns + eval cache
- **Exact endgame solver** with Kogge-Stone bitboard primitives (portable NEON version exists)

## ARM64 / NEON Implementation

The Apple Silicon backend (`mac/`) demonstrates production-quality ARM64 support without source changes to core:

### Key Techniques

1. **Drop-in `immintrin.h` NEON shim** for AVX2/BMI2 intrinsics
2. **Portable 4-lane NEON Kogge-Stone** legal-move / flip kernels
3. **Metal 3.1 fused shaders** for forward + unified-memory MCTS
4. **Verified GPU-vs-CPU parity**

### Termux / Android Practical Techniques

From the 2026-12-27 X thread and accompanying technical note:

#### Zero-Dependency Compilation
```bash
clang++ -O3 -std=c++20 -march=armv8.2-a+dotprod+fp16 -flto ...
```
No PyTorch, no Python, no runtime graph engine in evaluation loop.

#### Hand-Rolled NEON Primitives
ARMv8.2-A NEON primitives (`vfmaq_f32`, `vaddq_f32`, etc.) for inner products and residual updates, with scalar and FP64 gradcheck parity verification to prevent silent physics drift.

#### Core Pinning to Performance Cluster
```bash
taskset -c 4-7 ./marsv4_cpu ...
```
Prevents Android scheduler migration onto efficiency cores, which destroys throughput and timing predictability for MCTS and training loops.

#### Quantization-Friendly State Representation
Keeping spinors on $S^2$ and pruning dead weights allows Q1.15 and INT8 to remain near-lossless without heavy QAT plumbing. Backward/streaming buffers moved to heap to avoid Android thread-stack overflows as models grow.

#### Streaming / Constant-Memory KV-Style Updates
$O(1)$ per-step state updates replace growing attention caches, keeping wider "byte" runs feasible on phone memory. (Related to DeimosStream-style low-VRAM MoE engines.)

These techniques are directly transferable to other local inference engines.

## Related Prior Work

### Strong Othello Engines
- **Egaroucid** (Nyanyan / Takuto Yamana): https://github.com/Nyanyan/Egaroucid — pattern-based evaluation + Negascout; primary comparison baseline
- **Edax / Zebra lineage:** Classical strong engines still used for endgame and FFO benchmarks
- **Logistello** (Buro): Foundational pattern evaluation work

### Physics-Inspired and Manifold Neural Dynamics
- Landau–Lifshitz–Gilbert equation applications in ML and spintronics (2024–2026 papers on Neural ODEs, NeuralMAG, spin-bath views of attention)
- Spherical / SO(3) equivariant architectures and spin spherical Fourier Neural Operators
- Exact integrators preserving geometric constraints (Cayley, Möbius, retraction methods)

### Mobile / ARM64 Local Inference Ecosystem
- **llama.cpp on Termux:** Extensive community practice for NEON, i8mm, KleidiAI, SME2, core pinning via `taskset`, big.LITTLE awareness
  - Relevant repos: sanatani-hackers/Llama.cpp-termux, hardwiredagent/silicon-forge-arm-neon-study (tiled K-quant NEON kernels)
  - Arm Learning Paths on SME2
- **Android-native agent harnesses:** https://github.com/anoscranel/Android-Native-Termux-Agents
- General Termux developer environments and NDK toolchains

### Quantization and Tiny Models
- Extreme low-parameter models with geometric inductive bias surviving aggressive quantization (Q1.15 / INT8 near-lossless)
- Streaming / paged expert and KV-cache techniques (DeimosStream-style low-VRAM MoE engines)

## tinylab Relevance Assessment

### Potential Integration Points

1. **Physics-constrained architecture design:** The exact $S^2$ unitarity enforcement and Cayley–Möbius integrator provide template for constraining tinylab's looped transformer dynamics. Could inform better gradient flow through constrained manifolds.

2. **Extreme quantization methodology:** Near-lossless Q1.15/INT8 results demonstrate that geometric constraints enable aggressive quantization without QAT overhead. Directly applicable to [[integer-online-learning]] approaches.

3. **ARM64/NEON optimization patterns:** Core pinning, drop-in intrinsic shims, and portable bitboard primitives transfer directly to tinylab's CPU-native training direction on Apple Silicon and potential Android deployment.

4. **Unified-tree MCTS strategy:** Avoiding split-tree Elo collapse relevant if tinylab ever incorporates search-based inference augmentation.

5. **Streaming constant-memory updates:** $O(1)$ per-step state updates connect to SSD/Mamba hybrid architectures where recurrent state replaces growing KV caches.

6. **Formal verification of geometric constraints:** Unitarity and $D_4$ equivariance checks provide starting point for rigorous verification of integrator correctness. Aligns with [[component-verification]] methodology.

### Validation Recommendations

Given MEDIUM confidence rating (claims from primary sources but not independently reproduced):

1. **Clone repository** and verify build process works as documented
2. **Run equal-clock matches** against Egaroucid baseline to confirm +21.7 Elo claim
3. **Measure actual quantization fidelity** on OOD Probe-400 benchmark
4. **Profile ARM64 NEON path** on Apple Silicon / Android devices under `taskset` pinning
5. **Extract Cayley–Möbius LLG integrator** as reusable primitive for other constrained models
6. **Test cross-platform parity** (CUDA vs Metal vs CPU) on identical checkpoints

### Research Directions Suggested by Document

1. Port pure C++20 NEON CPU path to Termux; measure boards/s and sims/s on real Snapdragon/Exynos/Tensor devices
2. Extract exact Cayley–Möbius LLG integrator and $S^2$ residual design as reusable primitive
3. Quantization ablation: reproduce Q1.15/INT8 parity, test further bit-widths preserving unit-norm invariant
4. MCTS + tiny evaluator co-design study: how 32k-param evaluator achieves competitive Elo with high-throughput search
5. Zero-dependency mobile training loops: adapt MP-2S/AdamW trainer for Termux with core pinning
6. Cross-pollination with LLM inference: apply NEON primitive style, core-affinity discipline, streaming state updates to custom attention kernels
7. Formal verification of geometric constraints using existing unitarity/$D_4$ checks

## Limitations & Caveats

⚠️ **Claims drawn from cited primary sources; independent verification required**

⚠️ **Performance numbers may vary on different hardware configurations**

⚠️ **License restriction:** MITNC-1.0 prohibits certain commercial/restricted uses — review before adoption

⚠️ **Domain-specific:** Optimized for Othello evaluation; generalization to broader tasks requires adaptation

**Confidence assessment:** MEDIUM — detailed technical specifications provided, but performance claims require reproduction on target hardware before integration into tinylab workflow.

## Cross-References

- [[phobos-compact-othello-engine]] — **NEW 2026-12-27** — Phobos (~20.7 KB INT8) reported 55–5–40 (+53 Elo) vs MarsV4 on 4 ARM64 phone cores; MCTS policy–value dissociation + NEON tanh-hoisting analysis; confidence LOW (self-reported notes)
- [[cirnosad]] — Primary author behind CarbonBrain/MarsMV4/SpinorMind ecosystem
- [[spinor-mind]] — Related physics-inspired LLM by whyarethis/SachekDenis using SU(2) spinor states
- [[whyarethis]] — Primary author of SpinorMind/Fold-KV; ridge maps for molecular steering
- [[integer-online-learning]] — Alternative extreme compression approach (int4/int8 without float master)
- [[composition-model-gradient-flow-fixes]] — Gradient flow verification parallel
- [[component-verification]] — Formal verification framework alignment
- [[cpu-native-training]] — Different hardware paradigm (AMX CPU vs GPU/mobile)
- [[roofline]] — Performance analysis framework application
- [[l3-cache-optimization]] — Memory hierarchy optimization parallels
- [[llg-and-living-bonds]] — Landau–Lifshitz–Gilbert dynamics foundation
- [[snapping-activation]] — Stability without LayerNorm parallel

## References

Primary sources:
- Repository: https://github.com/evaccorp/MarsMV4
- Architecture spec: https://github.com/evaccorp/MarsMV4/blob/master/ARCHITECTURE.md
- README: https://github.com/evaccorp/MarsMV4/blob/master/README.md
- Originating discussion: https://x.com/marshallbanang/status/2137036337760895027
- Related announcement: https://x.com/cirnosad/status/2136615345804939739

Othello engines:
- Egaroucid: https://github.com/Nyanyan/Egaroucid
- Technical write-up: https://www.egaroucid.nyanyan.dev/en/technology/explanation/

Mobile / Termux / NEON inference:
- llama.cpp: https://github.com/ggml-org/llama.cpp
- silicon-forge-arm-neon-study: https://github.com/hardwiredagent/silicon-forge-arm-neon-study
- Llama.cpp-termux: https://github.com/sanatani-hackers/Llama.cpp-termux
- Android-Native-Termux-Agents: https://github.com/anoscranel/Android-Native-Termux-Agents
- Arm SME2 learning path: https://learn.arm.com/learning-paths/mobile-graphics-and-gaming/performance_llama_cpp_sme2/run_llm/

Physics-inspired ML / LLG literature:
- Search arXiv for "Landau-Lifshitz-Gilbert neural", "NeuralMAG", "spin spherical Fourier Neural Operators", "Neural ODEs spintronics" (2024–2026)

Bitboard and classical Othello search:
- Logistello papers (Buro), Edax source/documentation, FFO endgame test suite