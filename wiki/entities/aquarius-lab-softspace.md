---
title: Aquarius Lab Softspace Full-Stack Architecture
created: 2026-12-27
updated: 2026-12-27
type: entity
tags: [reversible-computing, formal-verification, lean-proofs, kv-cache-compression, bijective-addressing, feistel-networks, hyperfactor-ipr, jolt-pulsar, softnet, rcu-networking, landauer-principle, closed-glean-compilation, aquarius-lab, merlin-numa]
sources: [raw/articles/aquarius-lab-softspace-fullstack-2026.md]
confidence: low
contested: true
---

# Aquarius Lab Softspace Full-Stack Architecture

Boundary-locked reversible substrate ("pure softspace") enabling extreme model compression and O(1) random-access context for trillion-token sequences on consumer hardware. Self-reported claims verified via internal Lean 4 proofs but requiring independent reproduction.

## Overview

**Organization:** Aquarius Lab / Merlin Numa  
**Primary contact:** https://x.com/merlin_numa  
**Lab sites:** https://aquariuslab.org · https://research.aquariuslab.org · https://github.com/aquariuslab  
**Announcement:** https://x.com/merlin_numa/status/2136796691571372417  
**Version:** 1.0 — 27 December 2026  

The stack asserts that a closed-world, boundary-locked reversible substrate enables dramatic reductions in training time, KV cache footprint, and inference cost while maintaining formal correctness guarantees through Lean 4 theorem proving.

## Core Architectural Concepts

### Softspace / Softerspace

A boundary-locked reversible state space where every interior step is a bijection. Finite composition of bijections remains a bijection, so interior execution erases zero logical bits. Landauer's principle ($k_B T \ln 2$ per erased bit) confined to single declared boundary cut.

**Key innovations:**
- **Nested Softspace Thinking:** Softerspace = softspace nested to depth $d$
- **N2 zero-copy scouts:** Efficient exploration without materialization
- **N4 holographic residual masters:** Residual encoding across hierarchy levels
- **N5 recursive IPR-in-IPR cavities:** Nested iterative prehistory repositioning

**Specification:** IETF Internet-Draft `draft-lmtlssss-softspace-*` series (latest known draft-lmtlssss-softspace-05)  
https://www.ietf.org/archive/id/draft-lmtlssss-softspace-04.html

### Closed-Glean Compilation

Single-source closed-world compilation emitting mechanical bit-exact `_back()` inverses. Glean 0.10.1 claimed capabilities:
- Compiles dozens of closed worlds in seconds (cold) / tens of milliseconds (warm)
- Zero local spills, zero scalar FMA on verification paths
- Portable CUDA (sm_75/sm_86, zero Ampere-only LDGSTS)
- Zero-import wasm32-simd128 support

### Hyperfactor-IPR

Zero-RAM bijective virtual addressing via multi-limb balanced Feistel networks and exact-quota priority-stratified warping.

**Iterative Prehistory Repositioning (IPR):**
- Bidirectional search: forward ($t \ge 0$), reversible backward ($t < 0$)
- Involutory XOR rollback ($\le 128$ B, `memcmp == 0`)
- Merlin tunnels/funnels: fail-closed HWM1 framing, O(changed) incremental sealing, vacuum skipping

**Repositories:**
- https://zenodo.org/records/25549668
- https://github.com/libdense/hyperfactored-ipr
- https://git.colony.technology/hyperfactored-ipr

### Jolt / Pulsar

Bounded-cavity inference stack with byte-addressable tensor planes, warm-once trigonometric `.jolt` images, and $10^{21}$-bit pbit Hilbert-Zeckendorf addressing.

Pulsar is the sovereign nested kinetic pod engine tied to the Aquarius foundation paper (Theorems A0–A27).

### Softnet

RCU-style networking for massive multiplayer / multi-agent zones with O(1) per-client bandwidth and minimal zone simulation RAM.

## Key Reported Performance Numbers (Self-Reported)

⚠️ **All numbers below are self-reported and require independent reproduction.**

| Component | Hardware | Claim | Source |
|-----------|----------|-------|--------|
| 1T-token O(1) KV | RTX 3070 8 GB | 56.88 MiB active footprint; 0.31 ms exact recall at token ~999.9 B | softspace-local-ai |
| Frontier training compression | Projected 220 k GB300 | 58.3 min conservative / 35.3 min Koopman | lifting the cat |
| Local 2.85 B training | RTX 3070 | 5.76 h (22 B high-density) to 63.92 h (250 B raw), $0 | lifting the cat |
| Jolt decode | RTX 3070 | ~70.95 tok/s native; hybrid streaming multi-T models in low-GB VRAM | announcement + papers |
| Softnet zone | — | 250 k players, 55.8 kbps/client, ~159 MB RAM, 74 µs median tick (100 k) | announcement |
| Silicon verification | RTX 3070 | 1 000 000 full audit loops in ~45.9 ms | hyperfactor-ipr / softspace-local-ai |
| Lean corpus | — | >6 500 zero-sorry pure-kernel theorems | lifting the cat |

### Critical Claims Summary

1. **Training compression:** 220,000-GPU, 20-day frontier training run compressed to 58.3 min (conservative) or 35.3 min (Koopman-assisted) via compounding of five verified layers plus Highwayman HWM1 / Softnet RCU.

2. **KV cache reduction:** 1-trillion-token O(1) random-access context for Qwen4-35B-A3B-class model inside fixed 56.88 MiB active GPU KV footprint on single 8 GB RTX 3070 (~343,370,683× reduction versus raw BF16).

3. **Search acceleration:** ~300,000,000× KV-cache reduction class and ≥1,000,000× structured-search speed-ups via hyperfactor-ipr bijective addressing.

4. **Inference throughput:** Native Jolt inference delivering ~70.95 tok/s on RTX 3070, with hybrid streaming of multi-trillion-parameter MoE models inside single-digit GB VRAM.

5. **Networking scalability:** Softnet supporting 250,000 players in one zone at 20 Hz with flat 55.8 kbps per client, ~159 MB zone RAM, sub-100 µs median tick.

6. **Formal verification:** >6,500 zero-sorry Lean 4 theorems across corpus, with mechanical bit-exact inverses, 10-way cross-target parity, cryptographic tamper refusal.

7. **Quantum-style computation:** Compilation and execution of reversible, arbitrarily nested quantum-style computational programs in pure C on classical silicon.

## Primary Artifacts and Repositories

### Monographs and Papers

- **lifting the cat** (v1.0.1) — closed-glean training + Jolt/Pulsar inference monograph  
  https://zenodo.org/records/25655614  
  https://zenodo.org/records/25650521  

- **softspace-local-ai** (v1.0.0, Apache-2.0)  
  https://zenodo.org/records/25550206  
  https://github.com/libdense/softspace-local-ai  

- **hyperfactor-ipr**  
  https://zenodo.org/records/25549668  
  https://github.com/libdense/hyperfactored-ipr  

- **Aquarius foundation paper** (Theorems A0–A27, closed circulation)  
  https://zenodo.org/records/25464866  
  https://zenodo.org/records/25465349  

### Code Repositories

- **Glean compiler:** https://github.com/colonytech/glean  
- **Jolt inference:** https://git.colony.technology/jolt  
- **Highwayman:** https://git.colony.technology/highwayman  
- **pbit/qbit libraries:** https://github.com/colonytech/pbit · https://github.com/colonytech/qbit  
- **Pulsar engine:** https://github.com/aquariuslab/pulsar  
- **Colony tech org:** https://git.colony.technology/aquariuslab  

### Lab Surfaces

- Main site: https://aquariuslab.org
- Research portal: https://research.aquariuslab.org
- GitHub: https://github.com/aquariuslab
- Twitter/X: https://x.com/merlin_numa · https://x.com/aquariuslab
- Interactive demos: smoke, water, beach, brot, fluid (listed on lab site)

### Standards Documents

IETF drafts: softspace/softerspace series and related (glean, liquidlight, exact-state-contraction)

### Implementation Stack

All code claimed as:
- Zero-dependency C11
- Portable CUDA (sm_75/sm_86)
- Freestanding WASM (wasm32-simd128)
- Python bindings
- Pure-kernel Lean 4.37.1 modules (0 `sorry`, 0 custom axioms in reported modules)

## Prior and Related Work

### Reversible Computing Foundations

- R. Landauer, "Irreversibility and Heat Generation in the Computing Process," IBM J. Res. Dev. 5, 183 (1961).
- C. H. Bennett, "Logical Reversibility of Computation," IBM J. Res. Dev. 17, 525 (1973); later uncomputation improvements.
- E. Fredkin & T. Toffoli, "Conservative Logic," Int. J. Theor. Phys. 21, 219 (1982).
- Modern NEQT treatments and adiabatic CMOS / quantum-coherent classical reversible proposals.

### Formal Verification & Proof Assistants

- Lean 4 / Mathlib ecosystem.
- Prior large-scale verified systems (CompCert, seL4, verified compilers, neural-network verification literature).

### Efficient Transformers & KV Management

- FlashAttention and successors.
- PagedAttention / vLLM.
- Sparse / sliding-window / Sinkhorn / linear-attention families.
- Quantization, speculative decoding, MoE expert-routing literature.
- Local-first inference stacks (llama.cpp, MLX, etc.) as baselines for 8 GB consumer GPU performance.

### Bijective Addressing, Feistel Networks, Hilbert Curves

- Classic Feistel cipher constructions and space-filling curves (Hilbert, Z-order).
- Sampling-without-replacement and reservoir techniques.

### Distributed Systems & Networking

- RCU (Read-Copy-Update).
- CRDT literature for order-independent convergence.
- Massive multiplayer / lockstep simulation architectures.

### Kinetic / Fluid / Optical Analogies

The Aquarius papers map to closed-circulation Euler/Navier–Stokes solutions and optical/fluidic instruments. Compare against known exact solutions in fluid dynamics and reversible cellular automata.

## tinylab Relevance Assessment

### Potential Integration Points

1. **Extreme compression comparison:** Compare hyperfactor-ipr bijective addressing against [[integer-online-learning]] approaches (int4/int8 weights without float master copy). Both target severe resource constraints.

2. **KV cache optimization:** The claimed 56.88 MiB footprint for 1T tokens contrasts sharply with tinylab's current approach using banded SWA and SSD/Mamba hybrids. Worth investigating whether bijective addressing could complement existing attention optimizations.

3. **Formal verification methodology:** Lean 4 proof infrastructure could inform tinylab's component verification work ([[component-verification]], [[component-verification-advanced]]). Mechanical bit-exact inverses provide template for verifying gradient flow fixes.

4. **Consumer GPU inference:** Jolt's ~70.95 tok/s on RTX 3070 provides benchmark target for tinylab CPU-native training direction. Different hardware paradigm (GPU vs AMX CPU) but same goal: efficient inference on constrained devices.

5. **Softnet networking patterns:** RCU-style O(1) per-client bandwidth relevant if tinylab ever scales beyond single-machine training/inference.

6. **Reversible computing theory:** Boundary-locked reversible substrate connects to theoretical CS foundations underlying looped transformer architectures ([[looped-transformer]], [[recurrent-depth]]).

### Validation Strategy Before Pursuing

Given LOW confidence rating, recommend:

1. **Clone repositories** and verify build process works as documented
2. **Run verification scripts** on available hardware (RTX 3070 or equivalent)
3. **Measure actual VRAM usage** for claimed 1T-token scenario
4. **Audit Lean proofs** for consistency with claimed bit-exact inverses
5. **Compare against baselines** (standard BF16/FP16, llama.cpp, vLLM) on identical tasks
6. **Scale analysis** modeling compounding factors under realistic communication/memory constraints

### Research Directions Suggested by Document

1. Independent reproduction of 56.88 MiB 1T-token footprint and Jolt decode rates
2. Lean proof audit for consistency with bit-exact inverses and zero-axiom status
3. Scaling analysis under realistic multi-GPU/multi-node regimes
4. Energy accounting: Landauer boundary costs vs interior reversible savings
5. Softnet implementation prototype measuring tick latency under packet loss
6. Integration experiments coupling hyperfactor-ipr/Jolt with llama.cpp/vLLM/MLX
7. Security/tamper model examining cryptographic seals and HWM1 framing

## Limitations & Caveats

⚠️ **No independent third-party replication yet**

⚠️ **Not peer-reviewed in mainstream venues**

⚠️ **Scaling confirmation on large clusters remains open**

⚠️ **Custom notation and terminology differs from standard literature**

⚠️ **Performance numbers are self-reported hypotheses, not established benchmarks**

**Confidence assessment:** LOW until independently reproduced. Treat as ambitious research direction requiring substantial validation effort before integration into tinylab workflow.

**Contested aspects:**
- Magnitude of compression ratios (343M× KV reduction claim seems extraordinary)
- Practical applicability to production training pipelines
- Whether Lean proofs cover all critical correctness properties
- Real-world energy savings vs theoretical Landauer bounds

## Cross-References

- [[integer-online-learning]] — Alternative extreme compression approach (int4/int8 without float master)
- [[composition-model-gradient-flow-fixes]] — Gradient flow verification methodology parallel
- [[component-verification]] — Formal verification framework alignment
- [[banded-swa]] — Current tinylab KV optimization strategy
- [[sliding-window-vs-linear-attention]] — Context window extension comparison point
- [[cpu-native-training]] — Different hardware paradigm (AMX CPU vs GPU)
- [[roofline]] — Performance analysis framework application
- [[l3-cache-optimization]] — Memory hierarchy optimization parallels

## References

Primary sources:
- Announcement: https://x.com/merlin_numa/status/2136796691571372417
- lifting the cat: https://zenodo.org/records/25655614, https://zenodo.org/records/25650521
- softspace-local-ai: https://zenodo.org/records/25550206, https://github.com/libdense/softspace-local-ai
- hyperfactor-ipr: https://zenodo.org/records/25549668, https://github.com/libdense/hyperfactored-ipr
- Aquarius foundation: https://zenodo.org/records/25464866, https://zenodo.org/records/25465349
- IETF drafts: https://www.ietf.org/archive/id/draft-lmtlssss-softspace-04.html

Foundational literature:
- Landauer (1961): Irreversibility and Heat Generation in Computing
- Bennett (1973): Logical Reversibility of Computation
- Full treatment of these foundations: [[thermodynamic-limits-of-computation]]
- Fredkin & Toffoli (1982): Conservative Logic
- Lean 4 / Mathlib documentation
- FlashAttention, vLLM, PagedAttention papers