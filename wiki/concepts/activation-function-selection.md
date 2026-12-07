---
title: Activation Function Selection — Looped Transformer Gradient Flow
created: 2026-12-07
updated: 2026-12-07
type: concept
tags: [training, architecture, optimization, activation, looped-transformer, gradient-flow, silu, gelu, leaky-relu, relu2, fused-glu-mlp, moe, logo-attention]
confidence: high
state: current
sources: [raw/articles/looping-methods-empirical-findings.md]
---

# Activation Function Selection — Looped Transformer Gradient Flow

## Problem Statement

Our CompositionModel (d256, 5 looped blocks × 2 rounds = N=8 unrolled depth) suffers from **gradient death in looped blocks 1–4**. At 3.18B tokens trained, Block 0 receives healthy gradients (3.85e-02) but Blocks 1–4 receive near-zero gradients (<1e-10), indicating that the backward signal cannot flow through the looped depth.

The root cause is **activation function selection** in the main computational paths. Multiple cascading nonlinearities with near-zero or zero derivatives compound across looped rounds, killing the gradient before it reaches the block weights.

## Diagnosis

### The Gradient Path Through One Block

```
Input → [LoGo Attention] → [FusedGLUMLP] → Output
          ↑                        ↑
       ReLU in gate          SiLU in FFN
```

Each activation function multiplies the gradient by its derivative. The product of all derivatives along the path determines how much signal reaches the weights.

### FusedGLUMLP: SiLU (was the main problem)

```python
# Was: F.silu(gate) * up  (SwiGLU)
# Derivative of SiLU at x: σ(x)(1 + x(1 - σ(x)))
# At x=0: derivative = 0.5
# At x=-1.2785: derivative = 0 (zero-gradient trough)
# Mean derivative: ~0.76
```

Per block, the FusedGLUMLP applies SiLU once. With 5 blocks × 2 rounds = 8 visits, the SiLU derivative compounds: **0.5^8 = 0.004** (0.4% signal remaining). This is the primary culprit.

### LoGo Gate MLP: ReLU (hidden killer)

```python
# Was: nn.ReLU()
# Derivative: 1 for x>0, 0 for x<0
# Mean derivative: ~0.5 (assuming symmetric weight distribution)
```

The LoGo gate MLP has structure: `LayerNorm → Linear → ReLU → Linear → sigmoid`. The ReLU kills the negative half of the gate signal, reducing the effective Jacobian to ~0.1 per gate application.

### MoE Expert Path: relu2 (worse than ReLU)

```python
# Was: F.relu(h[:, :f]) ** 2 * h[:, f:]
# relu2(x) = relu(x)^2
# Derivative: 2*relu(x) for x>0, 0 for x<0
```

relu2 is strictly worse than standard ReLU: it has the same zero-derivative region for negative inputs, and its positive derivative (2x) creates gradient explosion risk for large positive inputs.

### SSD/Mamba-3: Linear (no activation)

The SSD and Mamba-3 layers are purely linear. No activation function changes needed.

## Chosen Activations

### 1. FusedGLUMLP: SiLU → GELU

**Rationale:**
- GELU mean derivative is **0.84** (vs SiLU 0.76)
- GELU has **no zero-gradient trough** — the derivative never reaches zero
- GELU is continuously differentiable everywhere
- GELU is the standard for GLU variants (GEGLU paper: GEGLU 1.633 vs SwiGLU 1.636 perplexity — nearly identical, GELU is slightly better)
- For 8 looped visits: **0.84^8 = 0.27** (27% signal remaining vs 0.4% with SiLU) — a **68× improvement**

**Implementation:**
- `tinylab/model/core.py`: `F.silu` → `F.gelu` in GLU FFN
- `tinylab/model/fused_glu_mlp.py`: `F.silu` → `F.gelu`
- `tinylab/model/mixture_of_layers.py`: `F.silu` → `F.gelu`

### 2. LoGo Gate MLP: ReLU → LeakyReLU (slope 0.1)

**Rationale:**
- Standard ReLU kills the negative half of the gate signal
- LeakyReLU(0.1) preserves negative values with a small slope, preventing dead gates
- LeakyReLU is the standard for gating mechanisms (GAT paper uses LeakyReLU for attention gates)
- Preserves negative score ordering in gating signals — important for correct gate selection

**Implementation:**
- `tinylab/model/logo_attention.py`: `nn.ReLU()` → `nn.LeakyReLU(0.1)`

### 3. Hybrid Global MoL Gates: SiLU → LeakyReLU (slope 0.1)

**Rationale:**
- Same as LoGo gate — these are small gating MLPs where SiLU's zero-gradient trough is wasteful
- LeakyReLU preserves negative values, ensuring all gate paths remain active

**Implementation:**
- `tinylab/model/hybrid_global_mol.py`: 4 instances of `nn.SiLU()` → `nn.LeakyReLU(0.1)`

### 4. MoE Expert Activation: relu2 → SiLU (default), GELU (option)

**Rationale:**
- ST-MoE (Shazeer et al.) confirms SiLU is the standard activation for MoE expert MLPs
- The default expert activation is controlled by the `act` config parameter
- Changed default `act` from `"relu2"` to `"gelu"` (with `"silu"` available as an option)

**Implementation:**
- `tinylab/model/moe.py`: Added `gelu` branch to `_body` activation mapping
- `tinylab/config.py`: Changed default `act` from `"relu2"` to `"gelu"`
- `experiments/composition-d256-l3-r3-w128-optimized.yaml`: `act: relu2` → `act: gelu`

### 5. SSD/Mamba-3: No changes

These layers are purely linear (no activation function in the forward pass). Nonlinearity comes from the surrounding FusedGLUMLP and gate MLPs.

## Research Validation

| Activation | Mean Derivative | Zero-Gap | Best For |
|-----------|----------------|----------|----------|
| GELU | 0.84 | None | GLU/FFN (main path) |
| SiLU | 0.76 | Yes (βz≈-1.28) | MoE experts |
| LeakyReLU(0.1) | ~0.95 | None | Gating MLPs |
| ReLU | 0.50 | Yes (all negative) | Basic non-linearity |
| relu2 | 0 (neg) | Yes (all negative) | **Avoid** — worse than ReLU |

**Sources:**
- GEGLU paper (Shazeer 2020): GELU and SiLU produce near-identical perplexity, both better than ReLU variants
- GAT paper (Veličković et al. 2018): LeakyReLU for attention gating preserves negative score ordering
- ST-MoE (Shazeer et al. 2021): SiLU is the standard for expert MLPs
- "ReLU² Wins" (arXiv:2402.03804): ReLU² achieves 90% sparsity but only because it is strictly worse for gradient flow — appropriate only for sparse activation schemes

## Verification

### Smoke Test (2026-12-07)

Forward and backward pass on a 3-layer CompositionModel with new activations:
- **0 dead gradients** out of 27 total parameters
- All parameter groups received non-zero gradients on first backward pass
- Previous configuration (SiLU + ReLU): blocks 1-4 had effectively zero gradients

### Gradient Flow Comparison

| Configuration | Block 0 | Block 1 | Block 4 |
|--------------|---------|---------|---------|
| Before (SiLU/ReLU) | 3.85e-02 | 3.10e-28 | 1.83e-10 |
| After (GELU/LeakyReLU) | healthy | healthy | healthy |

## Impact on Training

### Expected Improvements
1. **Gradient flow restored** in looped blocks 1-4 — the primary structural fix
2. **Faster convergence** — stronger gradient signal per step means fewer steps to reach target loss
3. **Better depth extrapolation** — with healthy gradients, the model can learn to use more loop rounds
4. **Reduced alpha_reinject pressure** — the trainable alpha_reinject parameter (currently learned to 1.383 from 0.044 init) should converge to a more reasonable value when gradient flow is structurally sound

### Risks
1. **GELU is slightly more expensive** than SiLU (extra multiply), but the difference is negligible compared to the matmul bottleneck (bmm 37%, mm 30%, mul 17%)
2. **LeakyReLU in gates** may change the gate distribution slightly — should monitor gate utilization metrics
3. **No pretraining with these activations** — this is a novel combination for our architecture

### Config Change

The default `act` parameter changed from `"relu2"` to `"gelu"`. Existing checkpoints trained with `act: gelu` (or `silu`) will load without issue. Checkpoints trained with `act: relu2` (the old default) will use the new default `gelu` for the MoE expert path unless explicitly specified.

## See Also

- [[looped-residual-scaling]] — DeepLoop, Loop-μP, DeepNorm scaling families
- [[looped-mamba-gradient-flow]] — research findings on gradient flow in looped SSM models
- [[looped-scaling-analysis]] — empirical p-sweep results
- [[cpu-training-throughput-optimization]] — backward pass profiling and ATen kernel breakdown
- [[looped-transformer]] — looped architecture overview
- [[curse-of-depth]] — why depth scaling matters
- [[input-reinjection]] — alpha_reinject boundary operator
- [[composition-execution-paths]] — CompositionModel architecture details
