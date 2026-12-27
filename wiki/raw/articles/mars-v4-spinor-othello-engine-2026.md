---
source_url: https://github.com/evaccorp/MarsMV4, https://x.com/marshallbanang/status/2137036337760895027
ingested: 2026-12-27
sha256: 2ea93656636fd1937f70f12e6a17980406dc810b5d372dd9accde7a6ce20b092
---

# Technical Report: Mars v4 Native (S^2) Spinor Othello Engine — Architecture, ARM64/NEON Optimizations, and Mobile Deployment on Termux

**Document purpose**: Exhaustive technical reference for local agents (e.g., Hermes with llm-wiki skill) to independently research, reimplement, or adapt the techniques into frontier local AI research projects. Focus areas include physics-constrained neural architectures, extreme quantization resilience, zero-dependency high-performance C++20 inference, ARMv8.2-A NEON vectorization, and Android Termux core-affinity strategies.

**Primary sources**:
- Repository: https://github.com/evaccorp/MarsMV4
- Architecture specification: https://github.com/evaccorp/MarsMV4/blob/master/ARCHITECTURE.md
- README: https://github.com/evaccorp/MarsMV4/blob/master/README.md
- Originating X discussion (Termux ARM64 practical notes): https://x.com/marshallbanang/status/2137036337760895027 and parent thread
- Related announcement: https://x.com/cirnosad/status/2136615345804939739

**License note**: MIT + NO CLAUDE (MITNC-1.0). Review before commercial or restricted use.

## 1. Project Overview

Mars v4 (`MarsV4_H4_MasterV4_L26`) is a 32,666-parameter Othello (Reversi) evaluation engine. Model footprint is 63.80 KB in Q1.15 or 31.90 KB in INT8. It combines:

- Native (S^2) (unit sphere) Landau–Lifshitz–Gilbert (LLG) spinor dynamics
- 15-region unburied Front Macro-Spinor PDE with (D_4) equivariance
- Unified single-tree GPU-MCTS (128 SMs on Ada Lovelace)
- Multi-threaded exact endgame solver

Performance highlights (equal-clock matches):
- +21.7 Elo vs. 16-thread Egaroucid 7.8.2 Level 20
- Raw forward: ~948K boards/s (RTX 4090 fused Tensor-Core kernels)
- Unified GPU-MCTS: 872K–918K simulations/s
- Exact solver: 522 Mnps (AVX2+BMI2)

Cross-platform backends share the identical checkpoint binary and CPU reference oracle:
- NVIDIA CUDA (`sm_89` fused inline PTX Tensor-Core kernels)
- Apple Silicon Metal 3.1 + ARM64 NEON
- Pure C++20 CPU (AVX2 / NEON)

No PyTorch, no runtime graphs, no Python in the hot loop.

## 2. Architectural Foundations

### 2.1 Design Philosophy
The engine enforces mathematical constraints that simultaneously improve accuracy, quantization robustness, and hardware efficiency:

- Exact (D_4) equivariance in all spatial operators
- Strict (S^2) unitarity (maximum norm deviation (2.43 \times 10^{-13}) over 128 ticks) via an exact Cayley–Möbius LLG integrator
- Zero-parameter analytical geometry (Jacobi-whitened Green's operators, SWAR 2-bit ray-gauge links)
- Weight-tied micro + macro PDE hierarchy with Kadanoff V-cycles
- Decoupled thin readouts (no buried MLPs)

Because every intermediate state lives on (S^2) with bounded norm, the network quantizes to Q1.15 and INT8 with essentially zero accuracy loss (OOD Probe-400 MAE: 0.350 FP32 / 0.350 Q1.15 / 0.349 INT8; 100% unmasked legality).

### 2.2 Core Mathematical Components
Input is a pair of 64-bit SWAR bitboards expanded into 18 structural features per square (legality, flips, rays, stability, parity, mobility, etc.).

Embedding produces 72-dimensional features (H = 24 heads \times S^2) that are normalized to unit spinors (s_{i,h} \in S^2 \subset \mathbb{R}^3).

Dynamics follow the exact Cayley–Möbius LLG integrator:
1. Cayley SO(3) precession
2. Möbius Gilbert damping (12-FLOP dyadic identity with error (1.67 \times 10^{-16}))

No trigonometric or exponential function calls appear in the hot path.

Macro stage uses a 15-region unburied front PDE with 44 (D_4)-equivariant orbits. Value, disc-margin, and policy heads are thin and phase-conditioned.

### 2.3 Search
- Unified single-tree MCTS across all SMs (avoids Elo collapse observed with split trees)
- Coherent memory access patterns + eval cache
- Exact endgame solver with Kogge-Stone bitboard primitives (portable NEON version exists)

## 3. ARM64 / NEON Implementation Notes

The Apple Silicon backend (`mac/`) demonstrates production-quality ARM64 support without source changes to the core:
- Drop-in `immintrin.h` NEON shim for AVX2/BMI2 intrinsics
- Portable 4-lane NEON Kogge-Stone legal-move / flip kernels
- Metal 3.1 fused shaders for forward + unified-memory MCTS
- Verified GPU-vs-CPU parity

**Termux / Android practical techniques** (from the 2026-12-27 X thread and accompanying technical note):

- Zero-dependency C++20 + LTO compilation:
  ```bash
  clang++ -O3 -std=c++20 -march=armv8.2-a+dotprod+fp16 -flto ...
  ```
  No PyTorch, no Python, no runtime graph engine in the evaluation loop.

- Hand-rolled ARMv8.2-A NEON primitives (`vfmaq_f32`, `vaddq_f32`, etc.) for inner products and residual updates, with scalar and FP64 gradcheck parity verification to prevent silent physics drift.

- Core pinning to the performance cluster:
  ```bash
  taskset -c 4-7 ./marsv4_cpu ...
  ```
  Prevents Android scheduler migration onto efficiency cores, which destroys throughput and timing predictability for MCTS and training loops.

- Quantization-friendly state representation: Keeping spinors on (S^2) and pruning dead weights allows Q1.15 and INT8 to remain near-lossless without heavy quantization-aware training plumbing. Backward/streaming buffers are moved to the heap to avoid Android thread-stack overflows as models grow.

- Streaming / constant-memory KV-style updates (mentioned in the Deimos-related note in the same technical image): (O(1)) per-step state updates replace growing attention caches, keeping wider "byte" runs feasible on phone memory.

These techniques are directly transferable to other local inference engines.

## 4. Related and Prior Work

### 4.1 Strong Othello Engines
- Egaroucid (Nyanyan / Takuto Yamana): https://github.com/Nyanyan/Egaroucid — pattern-based evaluation + Negascout; primary comparison baseline. Technical write-up: https://www.egaroucid.nyanyan.dev/en/technology/explanation/
- Edax / Zebra lineage: classical strong engines still used for endgame and FFO benchmarks.
- Logistello (Buro): foundational pattern evaluation work.

### 4.2 Physics-Inspired and Manifold Neural Dynamics
- Landau–Lifshitz–Gilbert equation applications in machine learning and spintronics (multiple 2024–2026 papers on Neural ODEs, NeuralMAG, spin-bath views of attention).
- Spherical / SO(3) equivariant architectures and spin spherical Fourier Neural Operators.
- Exact integrators that preserve geometric constraints (Cayley, Möbius, retraction methods).

### 4.3 Mobile / ARM64 Local Inference Ecosystem
- llama.cpp on Termux: extensive community practice for NEON, i8mm, KleidiAI, SME2, core pinning via `taskset`, and big.LITTLE awareness.
  - Relevant GitHubs and guides: sanatani-hackers/Llama.cpp-termux, hardwiredagent/silicon-forge-arm-neon-study (tiled K-quant NEON kernels), Arm Learning Paths on SME2.
- Android-native agent harnesses: https://github.com/anoscranel/Android-Native-Termux-Agents
- General Termux developer environments and NDK toolchains.

### 4.4 Quantization and Tiny Models
- Extreme low-parameter models with geometric inductive bias that survive aggressive quantization (Q1.15 / INT8 near-lossless).
- Streaming / paged expert and KV-cache techniques (e.g., DeimosStream-style low-VRAM MoE engines).

## 5. Research Directions for Local Agents

Agents should independently explore and implement the following:

1. **Port the pure C++20 NEON CPU path to Termux** and measure boards/s and sims/s on real Snapdragon / Exynos / Tensor devices under `taskset` pinning. Compare against the published Apple M4 Max numbers.

2. **Extract the exact Cayley–Möbius LLG integrator and (S^2) residual design** as a reusable primitive for other constrained or continuous-state models (control, physics simulation, equivariant networks).

3. **Quantization ablation**: Reproduce the Q1.15 / INT8 parity results and test further bit-widths or mixed-precision schemes that preserve the unit-norm invariant.

4. **MCTS + tiny evaluator co-design**: Study how a 32k-parameter evaluator that is 100–1000× smaller than traditional pattern tables can still produce competitive Elo when paired with high-throughput search. Investigate unified-tree vs. split-tree trade-offs on mobile memory hierarchies.

5. **Zero-dependency mobile training loops**: Adapt the MP-2S / AdamW trainer (or a lighter CPU version) to run under Termux with core pinning and heap-resident buffers. Measure end-to-end training of similar geometric models on-device.

6. **Cross-pollination with LLM inference**: Apply the NEON primitive style, core-affinity discipline, and streaming state updates to custom attention or linear-attention kernels for local LLMs.

7. **Formal verification of the geometric constraints**: Use the existing unitarity and (D_4) equivariance checks as a starting point for more rigorous verification of the integrator.

## 6. Exhaustive Reference List

**Primary project**
- https://github.com/evaccorp/MarsMV4
- https://github.com/evaccorp/MarsMV4/blob/master/ARCHITECTURE.md
- https://github.com/evaccorp/MarsMV4/blob/master/README.md

**Originating discussion**
- https://x.com/marshallbanang/status/2137036337760895027
- https://x.com/cirnosad/status/2136615345804939739

**Othello engines**
- https://github.com/Nyanyan/Egaroucid
- https://www.egaroucid.nyanyan.dev/en/
- https://www.egaroucid.nyanyan.dev/en/technology/explanation/

**Mobile / Termux / NEON inference**
- https://github.com/ggml-org/llama.cpp (core project)
- https://github.com/hardwiredagent/silicon-forge-arm-neon-study
- https://github.com/sanatani-hackers/Llama.cpp-termux
- https://github.com/anoscranel/Android-Native-Termux-Agents
- https://learn.arm.com/learning-paths/mobile-graphics-and-gaming/performance_llama_cpp_sme2/run_llm/
- Community Termux + llama.cpp guides (search "Termux llama.cpp taskset NEON")

**Physics-inspired ML / LLG**
- Search arXiv for "Landau-Lifshitz-Gilbert neural", "NeuralMAG", "spin spherical Fourier Neural Operators", "Neural ODEs spintronics" (2024–2026 literature is rich).

**Bitboard and classical Othello search**
- Classic references: Logistello papers (Buro), Edax source and documentation, FFO endgame test suite.

---

**End of report**. Local agents are encouraged to clone the MarsMV4 repository, inspect `src/marsv4_cpu_ref.h`, `mac/immintrin.h`, and the Metal shaders, then systematically reproduce and extend the ARM64 path under Termux. All claims above are drawn from the cited primary sources; independent verification is required before treating any performance number as definitive on new hardware.
