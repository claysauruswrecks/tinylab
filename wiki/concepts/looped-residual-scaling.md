# Looped Residual Scaling: DeepLoop, Loop-μP, and Compromise Scaling

## The gradient flow problem in looped models

When a physical block is looped R times at fixed depth K (unrolled depth N = K×R), the same weights are visited R times. This creates a **tied-depth aggregation** effect: the optimizer update aggregates gradients from all R visits, and the updated tensor is then read back by all R visits in the next forward pass.

Standard residual scaling analyses (DeepNorm) assume each unrolled sublayer owns distinct parameters. Weight sharing violates this assumption.

## Three scaling families

### DeepNorm (untied depth, p = 1/4)
- α = (2N)^{1/4}, β = (8N)^{-1/4}
- Works when each layer has independent parameters
- For N=8: α=2.0, β≈0.354, skip/branch ratio = 5.7×

### DeepLoop (tied depth, p = 1/2) — current tinylab default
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

## Looped Mamba-SSD literature

### Looped Mamba (arXiv:2607.10110)
- First systematic study of looping Mamba backbones
- Uses R=4 recurrent steps with N=6-8 Mamba layers (370M params)
- **No DeepLoop scaling** — uses standard post-normalized loop with ε=1
- Trains on 100B-150B tokens (vs. our 27M smoke test)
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

### Option A: Half-compromise scaling (p=3/8)
Modify `tinylab/model/composition_model.py`:
- Line 190: `self.alpha = (2 * self.N) ** 0.375`  (was `math.sqrt(2 * self.N)`)
- Line 196: `init_alpha = 1.0 / (8 * self.N) ** 0.375`  (was `1.0 / math.sqrt(8 * self.N)`)

This gives 2.38× better gradient flow while maintaining forward stability at d256.

### Option B: Train longer
The looped Mamba paper trains 100B+ tokens. Our 27M is a smoke test. At 100M+ tokens, the weak gradient signal from DeepLoop would accumulate enough to move weights.

### Option C: Stochastic loop counts
Sample R~U{1,2} at each training step (from LoopMDM paper). Exposes shared blocks to different effective depths. Standard practice in looped models.

### Option D: Combined approach (recommended)
1. Apply half-compromise scaling (p=3/8)
2. Train to at least 100M tokens
3. Add stochastic R (R~U{1,2})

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

- [[deeploop]] — the DeepLoop paper's p=1/2 scaling (our current default)
- [[looped-transformer]] — where residual scaling applies
- [[mamba-3]] — Mamba-3 SSD architecture (complex-valued SSM, MIMO)
- [[lo-go-attention]] — our LoGo hybrid attention (SSD local + SSD global)
- [[input-reinjection]] — boundary operator re-injection (alpha_reinject)
- [[recursive-reasoning]] — fixed-point reasoning with different scaling
- [[curse-of-depth]] — training stability and depth scaling
