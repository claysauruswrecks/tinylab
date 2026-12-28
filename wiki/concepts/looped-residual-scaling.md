---
title: Looped Residual Scaling: DeepLoop, Loop-μP, and Compromise Scaling
created: 2026-12-05
updated: 2026-12-28
type: concept
tags: [recursive-reasoning, looped-transformer, input-reinjection, curse-of-depth, fixed-point, stability]
sources: []
---
# Looped Residual Scaling: DeepLoop, Loop-μP, and Compromise Scaling

## The gradient flow problem in looped models

When a physical block is looped R times at fixed depth K (unrolled depth N = K×R), the same weights are visited R times. This creates a **tied-depth aggregation** effect: the optimizer update aggregates gradients from all R visits, and the updated tensor is then read back by all R visits in the next forward pass.

Standard residual scaling analyses (DeepNorm) assume each unrolled sublayer owns distinct parameters. Weight sharing violates this assumption.

## Three scaling families

### DeepNorm (untied depth, p = 1/4)
- α = (2N)^{1/4}, β = (8N)^{-1/4}
- Works when each layer has independent parameters
- For N=8: α=2.0, β≈0.354, skip/branch ratio = 5.7×

### DeepLoop (tied depth, p = 1/2) — original tinylab default
- α = (2N)^{1/2}, β = (8N)^{-1/2}
- From: Li, Zhang, Guo, Gu, Wang "DeepLoop: Depth Scaling for Looped Transformers" (arXiv:2607.13491)
- The tied-depth bound is M·κ_R·(β/α)² = O(1), where κ_R is the visit-alignment coefficient
- In the aligned regime (κ_R = Θ(R)), the exponent must rise from p=1/4 to p=1/2
- For N=8: α=4.0, β≈0.125, skip/branch ratio = 32×
- **Problem:** The skip connection dominates so heavily that gradients cannot flow back through branch weights. Blocks 1-4 get effectively zero gradients in our d256 model.

### Loop-μP (single shared block, linear scaling)
- ε = 1/N for single shared block; ε = λ/(N√L) for multi-layer blocks
- From: Saunshi et al. "Loop-μP: Residual Scaling and Hyperparameter Transfer in Looped Transformers" (arXiv:2606.18524)
- Key finding: weight sharing changes residual accumulation from Θ(√N) (random walk) to Θ(N) (constructive accumulation)
- Requires ε = 1/N, not ε = 1/√N
- For N=8: ε=0.125 (matches DeepLoop's β)
- Learning rate becomes independent of N once 1/N scaling is applied

### Half-compromise (p = 3/8)
- α = (2N)^{3/8}, β = (8N)^{-3/8}
- For N=8: α≈2.83, β≈0.210, skip/branch ratio = 13.5×
- Gradient flow improvement over DeepLoop: **2.38×**
- Alpha reduced 29%, beta increased 68%
- Net effect: skip/branch ratio drops from 32× to 13.5×

### Shallow (p = 0.15) — current tinylab default
- α = (2N)^{0.15}, β = (8N)^{-0.15}
- For N=8: α≈1.52, β≈0.542, skip/branch ratio = 2.8×
- Best gradient flow observed: Block 4 gradients 10⁻¹³ (vs 10⁻¹² for DeepLoop, but still weak)
- Block 0 gradients healthy: 7.61e-03 (stable across all p values)
- **Key finding**: gradient problem is not scaling — it's parameter count. At 2.5M params, gradient signal is ~50× weaker than GPT-2 scale (125M params) regardless of alpha/beta.
- Model closed 50.9% of unigram gap (loss 2.72 vs log(256)=5.55), perplexity 15.18
- See `looped-scaling-analysis.md` for full empirical results and model comparison table.

## Looped Mamba-SSD literature

### Looped Mamba (arXiv:2607.10110)
- First systematic study of looping Mamba backbones
- Uses R=4 recurrent steps with N=6-8 Mamba layers (370M params)
- **No DeepLoop scaling** — uses standard post-normalized loop with ε=1
- Trains on 100B-150B tokens (vs. our 7.28B tokens)
- Three-stage training pipeline: (1) standard pre-training, (2) entropy-regularized adaptive compute, (3) exit-gate fine-tuning
- Looped Mamba outperforms parameter-matched non-looped baselines on reasoning tasks

### Looped Hybrid Mamba-Transformer
- Same looped construction applied to Mamba-Transformer hybrids
- Looping applied to the entire hybrid backbone (not just Mamba layers)
- Identifies "cache hole" problem: skipping recurrent steps on SSMs leaves missing state updates

### Mamba-3 SSD (arXiv:2603.15569)
- Current SSM state-of-the-art
- Complex-valued SSM with exponential-trapezoidal discretization
- MIMO (multi-input multi-output) SSMs
- BC/QK normalization (RMSNorm on B,C projections)
- **Nobody has combined Mamba-3 SSD with looped depth yet** — our LoGo (SSD local + SSD global) with DeepLoop scaling is novel

## Practical recommendations for tinylab

### Option A: Shallow scaling (p=0.15) — **current default**
Modify `tinylab/model/composition_model.py`:
- Line 190: `self.alpha = (2 * self.N) ** 0.15`
- Line 196: `init_alpha = 1.0 / (8 * self.N) ** 0.15`

Best gradient flow observed. See `looped-scaling-analysis.md` for full results.

### Option B: Push below p=0.15 (e.g. p=0.05)
α = (2N)^0.05 ≈ 1.15, β = (8N)^-0.05 ≈ 0.74
Stronger branch signal, weaker skip connection. Risk: skip path provides minimal memory of input.

### Option C: Train longer
At 2.5M params, gradient signal is ~50× weaker than GPT-2 scale (125M params) regardless of alpha/beta. The looped Mamba paper trains 100B+ tokens. Our 7.28B tokens is a start but likely insufficient. Expect to need ~50B+ tokens for meaningful gradient accumulation in looped blocks.

### Option D: Increase parameter count
The gradient problem is fundamentally about parameter count, not scaling. Doubling params to ~5M would give ~7× stronger gradient signal (scales as √params). Consider widening (d_model=512) or adding more looped blocks.

### Option E: Combined approach (recommended)
1. Keep shallow scaling (p=0.15)
2. Train to at least 50B tokens
3. Consider increasing params (d_model=512 or more blocks)
4. Add stochastic R (R~U{1,2}) for better gradient diversity

### Option F: Activation function fix (applied 2026-12-07) ✅

The scaling approach alone cannot fix gradient death. The activation functions compound near-zero derivatives across looped rounds:
- **FusedGLUMLP:** SiLU → GELU (mean deriv 0.84 vs 0.76, no zero-gradient trough)
- **LoGo gate:** ReLU → LeakyReLU(0.1) (preserves negative gate scores)
- **Hybrid MoL gates:** SiLU → LeakyReLU(0.1)
- **MoE expert:** ReLU² → SiLU (ST-MoE standard)

Smoke test: 0 dead gradients out of 27 params after activation fix. See [[activation-function-selection]] for full details.

### Option G: Attention Injection for re-inject — FIXED (2026-12-08) ✅

The re-inject boundary operator has been replaced with **Attention Injection**. The previous round's output now serves as a cross-attention query (multi-token, last `nh` tokens) to select information from the current block's full sequence. Multi-token queries ensure softmax has multiple terms, preventing 1x1 attention gradient death in Q/K projections.

Result: 96/96 re-inject parameters alive (100%). See [[composition-model-gradient-flow-fixes]] for full details.

**Recommended combination:** Activation fix (Option F) + proper scaling (Option A or E) + Attention Injection (Option G) + sufficient training tokens (Option C).

## Key theoretical bounds

### DeepLoop perturbation bound (Prop 3.1, arXiv:2607.13491)
For scaling family α=(cN)^p, β=(dN)^{-p}, the tied-depth condition M·κ_R·(β/α)² = O(1) holds uniformly as R→∞ if and only if:

p ≥ (1 + γ) / 4

where γ ∈ [0,1] is the visit-decorrelation coefficient:
- γ = 0 (decorrelated): p ≥ 1/4 (DeepNorm)
- γ = 1 (fully aligned): p ≥ 1/2 (DeepLoop)

### Loop-μP bound (Theorem 1, arXiv:2606.18524)
For a single shared block looped N times, bounded residual-stream norm requires εN = O(1), i.e. α ≥ 1. This means the branch must scale as 1/N, not 1/√N.

### Learning rate transfer (Theorem 2, arXiv:2606.18524)
Once 1/N scaling is applied to the residual branch, the optimal learning rate is constant in N. A learning rate tuned at N=1 remains near-optimal at larger N without retuning.

## References

- DeepLoop: Li, Zhang, Guo, Gu, Wang. "DeepLoop: Depth Scaling for Looped Transformers." arXiv:2607.13491, 2026.
- Loop-μP: Saunshi et al. "Loop-μP: Residual Scaling and Hyperparameter Transfer in Looped Transformers." arXiv:2606.18524, 2026.
- Looped Mamba: "Looped State-Space Language Models with Adaptive Exit-State Selection." arXiv:2607.10110, 2026.
- Mamba-3: Lahoti et al. "Mamba-3: Improved Sequence Modeling using State Space Principles." arXiv:2603.15569, 2026.
- Parcae: "Parcae: Scaling Laws For Stable Looped Language Models." arXiv:2604.12946, 2026.
- LoopMDM: "Looped Diffusion Language Models." arXiv:2605.26106, 2026.
- Fixed-Point Reasoners: "Fixed-Point Reasoners: Stable and Adaptive Deep Looped Transformers." arXiv:2606.18206, 2026.
- RLT: Zhang et al. "Recurrent Looped Transformer." arXiv:2610.07591, 2026.

## See Also

- [[deeploop]] — the DeepLoop paper's p=1/2 scaling (original tinylab default)
- [[looped-scaling-analysis]] — empirical p-sweep results and model comparison
- [[looped-transformer]] — where residual scaling applies
- [[mamba-3]] — Mamba-3 SSD architecture (complex-valued SSM, MIMO)
- [[lo-go-token-level-local-global]] — our LoGo hybrid attention (SSD local + SSD global)
- [[input-reinjection]] — boundary operator re-injection (alpha_reinject)
- [[recursive-reasoning]] — fixed-point reasoning with different scaling
- [[curse-of-depth]] — training stability and depth scaling
