---
---
title: AMX Throughput Optimization — Action Items (Dec 9, 2026)
created: 2026-12-09
updated: 2026-12-09
type: research-log
tags: [amx, throughput, optimization, gemm, dispatch, ssd, composition-model, activation, fused-kernels]
confidence: high
state: [CURRENT]
---

# AMX Throughput Optimization — Action Items (Dec 9, 2026)

## Current State

### Activations Used in Codebase

| Location | Activation | File | Notes |
|---|---|---|---|
| **FusedGLUMLP** (FFN in Block) | `F.gelu(gate) * up` | `fused_glu_mlp.py:63` | Default — used by composition model |
| **GLUMLP** | `F.silu(gate)` | `glu_mlp.py:48` | Not used in composition model (legacy) |
| **LoGo gate MLP** | `nn.LeakyReLU(0.1)` | `logo_attention.py:150` | Correct — standard for gating |
| **Hybrid MoL gates** | `nn.LeakyReLU(0.1)` | `hybrid_global_mol.py:198,216,365,376` | 4 instances — correct |
| **LinearAttentionBlock** | `F.gelu(gate) * up` | `core.py:462` | Separate GLU path |

### Model Config (`composition-d256-l3-r3-w128-optimized-smoketest-light.yaml`)

- `compile.mode: max-autotune` — correct (not `reduce-overhead`)
- `TORCHINDUCTOR_FREEZING=1` — weight packing at compile time
- `TORCHINDUCTOR_CPP_CACHE_PRECOMPILE_HEADERS=0` — no precompile cache
- `TORCHINDUCTOR_VECTORIZE=1` — enables vectorization

### Benchmark Configs

- **Uncompiled sweep** (`experiments_grid_composition_ssd_inject_sweep.yaml`): No `compile` key — runs without `torch.compile`
- **Compiled sweep** (`experiments_grid_composition_ssd_inject_sweep_compile.yaml`): `compile: true`, `compile_mode: reduce-overhead`
- Both use the same model architecture: `d256-l5-r2-ssd`, `logo_local_mode: ssd`

## What Has Changed Since Research

### 1. Fused GLU-MLP — GEMM Fusion Already Done

`FusedGLUMLP` already fuses gate+up projections into one GEMM (`self.w_gu`). This matches the TLX GLU Fusion V1 approach.

**What we DON'T have:** The epilogue (`F.gelu(gate) * up`) is still separate ops. On CPU, `torch.compile(max-autotune)` fuses it via `cpp_fused_mul_gelu`. On MPS, gelu has a native Metal kernel (PyTorch 2.12 PR #181451).

### 2. Activation — GELU Default, LeakyReLU in Gates

- The composition model uses `F.gelu` in `FusedGLUMLP` (hardcoded).
- `StochasticActivation` wrapper supports silu/relu/gelu but is only enabled with `stochastic_act=True`.
- Gate MLPs use `LeakyReLU(0.1)` — correct and standard.
- No `ReLU²` anywhere in the codebase.

### 3. Compile Mode — max-autotune in Config, reduce-overhead in Benchmarks

The model config uses `max-autotune` (correct). The compiled benchmark sweep uses `reduce-overhead` (may not fuse epilogues — cuBLAS is opaque).

## Actionable Optimizations

| Priority | Action | Source | Expected Impact |
|---|---|---|---|
| **P0** | Benchmark `ReLU²` vs `GELU` in `FusedGLUMLP` | AMX paper (2.7× SiLU overhead) | Free speedup if quality holds |
| **P1** | Switch compiled benchmark to `max-autotune` | PyTorch Inductor (epilogue fusion) | Enables C++ template fusion |
| **P2** | Add `ReLU²FusedGLUMLP` variant | TLX GLU Fusion (memory floor) | 1.5–1.8× on MLP path |
| **P3** | Fuse softmax into C×C attention GEMM | Fused-Softmax (AMD) | Eliminates softmax bottleneck |
| **P3** | Exploit AMX tile reuse for C×C chunks | TileGEMM (ICPP 2026) | 7–20% on small GEMMs |

## Benchmark Updates Needed

1. **Add ReLU² activation variant** to the benchmark sweep configs
2. **Create `experiments_grid_composition_ssd_inject_sweep_relu2.yaml`** — same sweep but with `act="relu"` in model config
3. **Update compiled sweep to use `max-autotune`** instead of `reduce-overhead`
4. **Run sequential sweep** with new configs (B=2, 5 timed steps, 3 warmup)

## Related

- [[2026-12-09-amx-throughput-optimization|AMX Throughput Optimization — GEMM and Dispatch Strategies]]
- [[2026-12-09-frontier-throughput-research|Frontier Research — Throughput Optimization]]
- [[bench/output/benchmark/RESULTS.md]] — Current benchmark results
- [[activation-function-selection|Activation Function Selection]]
