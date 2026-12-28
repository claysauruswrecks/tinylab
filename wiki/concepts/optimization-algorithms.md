---
title: Optimization Algorithms
created: 2026-11-24
updated: 2026-12-28
type: concept
tags: [optimization, training, adam, lion, muon, sophia, ademamix, adamp, sgd, adaptive-learning-rate, 3d-params, gram-newton-schulz, fp16, bf16, activation-overflow, rmsnorm, amp]
sources: []
confidence: medium
state: current
---
---

# Optimization Algorithms

## Overview

This page catalogs optimization algorithms relevant to training small language models on CPU. The default optimizer in `tinylab` is AdamW. We have also implemented Lion, Sophia-G, Muon, and MuonWithAuxAdam in `tinylab/train/optimizers.py`.

## AdamW (Adam with Decoupled Weight Decay)

The standard optimizer for LLM training. Combines Adam's adaptive learning rates with decoupled weight decay.

- **State:** 2 tensors per param (first moment `m`, second moment `v`)
- **Formula:** `theta_t = theta_{t-1} - lr * (m_hat / (sqrt(v_hat) + eps) + wd * theta_{t-1})`
- **Defaults:** lr=1e-3, beta1=0.9, beta2=0.95, eps=1e-8, weight_decay=0.01–0.1
- **Pros:** Robust, well-tuned, works across architectures
- **Cons:** 2x optimizer state memory (2 bytes per param for bf16 training)

## Lion (Evolved Sign Momentum)

Lion uses sign of momentum instead of sign of gradient. This gives smoother updates.

- **State:** 1 tensor per param (momentum `m`) — half the memory of AdamW
- **Formula:** `m_t = beta * m_{t-1} + g_t`, then `theta_t = theta_{t-1} - lr * sign(m_t)`
- **Defaults:** lr=1e-4, beta=0.99
- **Pros:** Half the optimizer state, competitive loss curves
- **Cons:** Requires larger batch sizes for stable sign estimation; sensitive to LR

The benchmark the benchmarking-LLM-pretraining study (2025) found Lion benefits significantly from batch sizes >= 256×512. With small batches (32×512), Lion underperforms AdamW. With large batches and high weight decay (0.5), Lion can outperform AdamW on short training horizons.

## Sophia-G (Second-Order Hessian Approximation)

Sophia-G approximates the diagonal Hessian to precondition gradients.

- **State:** 1 tensor per param (diagonal Hessian `s`)
- **Formula:** `s_t = beta2 * s_{t-1} + (1-beta2) * g_t^2`, then `theta_t = theta_{t-1} - lr * g_t / (sqrt(s_t) + eps)`
- **Defaults:** lr=1e-3, beta2=0.999, rho=0.01 (update interval), update every 10 steps
- **Pros:** 1 state tensor, second-order preconditioning
- **Cons:** Diverges with small batches; update interval tuning critical

The benchmark the benchmarking-LLM-pretraining study found Sophia diverges at small batch sizes (32×512) even with LR tuning. It works at large batch sizes (256×512) but degrades over long training. It was excluded from the small-batch benchmark entirely.

## Muon (Matrix-aware Orthogonalized Update)

Muon orthogonalizes the momentum matrix using Newton-Schulz iteration. Only works on 2D parameters.

- **State:** 1 tensor per param (momentum buffer)
- **Formula:** `B_t = mu * B_{t-1} + g_t`, then orthogonalize via Newton-Schulz, then `theta_t = theta_{t-1} - lr * O_t`
- **Newton-Schulz:** `X_0 = G / ||G||`, `X_{k+1} = a * X_k + b * X_k @ X_k^T @ X_k + c * X_k @ X_k^T @ X_k @ X_k^T`
- **NS coefficients:** a=3.4445, b=-4.7750, c=2.0315 (5 steps)
- **Defaults:** lr=0.02, momentum=0.95, ns_steps=5, weight_decay=0.1
- **LR adjustment:** `adjusted_lr = lr * sqrt(max(1, A/B))` (original) or `0.2 * lr * sqrt(max(A,B))` (match_rms_adamw)
- **Pros:** Theoretically principled, state-of-the-art speed records (NanoGPT speedrun)
- **Cons:** Only 2D params; Newton-Schulz is O(n³) per step; requires MuonWithAuxAdam for 1D/3D+ params

Muon is used in the [[littlelearner-project]] (LittleLearner 88B token training). Muon is Scalable for LLM Training (Moonshot, 2025) showed Muon can reuse AdamW learning rates with the `match_rms_adamw` scaling, making it practical for LLM training.

PyTorch now includes Muon natively (`torch.optim.Muon`) as of 2025, confirming its production readiness.

### Parameter Routing: 2D vs 1D/3D+

Muon requires 2D parameters. The community convention (KellerJordan reference, PyTorch PR #180561, Microsoft Dion, timm) routes parameters as follows:

| Param shape | Example | Optimizer |
|-------------|---------|-----------|
| 2D `[out, in]` | Linear weights, attention projections | Muon |
| 1D `[d]` | Biases, embeddings, norm weights/gains | AdamW |
| 3D+ `[a, b, c, ...]` | SSD state-space params, conv weights | AdamW or reshape |

**Reshape-to-2D for conv-like weights:** For conv layers with shape `[C_out, C_in, kH, kW]`, the standard approach is to flatten to `[C_out, C_in × kH × kW]` before Newton-Schulz, then reshape back. This is a view (no copy), and the gradient flows correctly through the view. PyTorch's official `torch.optim.Muon` does this internally via `reshape_for_muon()`.

**When NOT to flatten:** Parameters with semantically distinct dimensions (not fan_out/fan_in structure) should go to AdamW. Example: `mimo_B_expand` in SSD has shape `[n_rounds, n_heads, d_head]` and is used in an einsum `einsum('bhcr,hnr->bhcn')`. Flattening to `[2, 2048]` would destroy the per-head structure. The Microsoft Dion issue #119 confirmed this caveat: for Mamba/GDN hybrids, 3D params are a small fraction and often have non-standard structure.

**Our convention:** `p.ndim == 2` → Muon, everything else → AdamW. No reshape.

### fp16 Stability: Gram Newton-Schulz

Newton-Schulz iteration is numerically unstable in fp16 due to spurious negative eigenvalues in the Gram matrix `X @ X.T`. The fix (per Tri Dao, Dion3, 2026):

1. **Normalize in fp32** before casting to fp16 for the iteration loop
2. **Use fp16 (not bf16)** for the iteration — 10-bit mantissa vs 7-bit gives better precision for values near [0, 1]
3. **Restart at iteration 2:** recompute `R = X @ X.T` to reset spurious negative eigenvalues
4. **Safety factor 1.02** on normalization to handle roundoff drift
5. **Gram variant:** iterate on the small Gram matrix `R = X @ X.T` instead of the full rectangular `X`, reducing FLOPs when m >> n

Our implementation uses Gram NS with all five stability measures.

#### fp16 Stability Research Summary (Dec 2026)

**Dion3 (Microsoft + Tri Dao, arXiv:2608.11612)** published the definitive analysis of Gram NS instability in half precision:
- Naive Gram NS **diverges** in both bf16 and fp16 due to spurious negative eigenvalues in the Gram matrix
- The negative eigenvalues start tiny (from the first `X @ X.T` multiplication) but grow exponentially because the update polynomial diverges for negative inputs
- **Restart after 2 iterations** resets eigenvalues to near zero, restoring commutativity of X, Q, and R
- **Float16 over bf16** for Newton-Schulz: fp16's 10-bit mantissa gives better precision for values in [0, 1], the relevant range for NS iterations
- Safety factor 1.02 (or more conservative 1.05) ensures convergence even for singular values slightly above 1 due to roundoff
- **Moonlight 3B/16B (Moonshot AI)**: Trained 5.7T tokens with Muon. Uses bf16 compute with fp32 accumulation. Notes NS "can be stably run in bfloat16" — but this is the standard NS, not Gram NS. They use weight decay (0.1) to control weight growth.
- **CarnegieBin/muon**: Two implementations — `muon.py` (standard NS, bf16) and `muon_gram.py` (Gram NS, fp16). Uses Polar Express coefficients, restart stabilization, and `torch.baddbmm` for fused operations.
- **i8muon**: CUTLASS CUDA kernels supporting all 9 paths: FP32/FP16/BF16 × Standard/Gram/INT8. Explicitly supports fp16.
- **bab2min/muon_sr**: Stochastic rounding for bf16. Pure bf16 with SR matches FP32 loss. BF16 only (no fp16).
- **DeepSpeed issue #8432**: Confirmed that Muon + fp16 ZeRO fails because the first loss-scale overflow permanently poisons the momentum buffer. This is a ZeRO-specific issue, not a fundamental fp16 problem.
- **NVIDIA Megatron-LM**: Explicitly blocks fp16 (`raise Exception('muon with fp16 is not supported')`) — uses bf16.
- **Full-stack FP4 paper**: Shows Newton-Schulz can work even in NVFP4 with shape-optimized coefficients.

**Verdict:** Our implementation has all five stability measures from Dion3. The optimizer itself is fp16-stable. The remaining issue is the **forward pass**: large activations (~75K) exceed fp16's max value (65,504), causing overflow → inf → nan. This is a model-level problem, not an optimizer problem. The solution is bf16 (fp32 exponent range avoids overflow) or activation clipping/normalization.

### AdamW fp16 eps Underflow

AdamW's default `eps=1e-8` underflows to 0.0 in fp16, causing division by zero in the adaptive denominator on step 0. Fix: use `eps=1e-3` for fp16 training. For bf16, `eps=1e-8` is safe (bf16 has fp32 range).

## MuonWithAuxAdam

Composite optimizer: Muon for 2D hidden weights, AdamW for 1D and 3D+ params (biases, embeddings, norms, SSD state-space params). This is the recommended configuration for Muon.

- **State:** 1 tensor for 2D params (Muon), 2 tensors for 1D/3D+ params (AdamW)
- **Design:** Matches the official Muon usage pattern from Keller Jordan's repo and PyTorch docs
- **Split:** `p.ndim == 2` → Muon, everything else → AdamW. No reshape.

## AdEMAMix (Apple, 2024)

AdEMAMix uses three EMA buffers: fast first moment, slow first moment, and second moment.

- **State:** 3 tensors per param (m_fast, m_slow, v)
- **Formula:** `m_fast_t = beta_fast * m_fast_{t-1} + (1-beta_fast) * g_t`, `m_slow_t = beta_slow * m_slow_{t-1} + (1-beta_slow) * g_t`, `v_t = beta2 * v_{t-1} + (1-beta2) * g_t^2`
- **Update:** `(m_fast_hat + alpha * m_slow) / sqrt(v_hat) + eps`
- **Defaults:** beta=(0.9, 0.999, 0.9999), alpha=5–8
- **Pros:** Best performer in the benchmarking-LLM-pretraining study across all batch sizes and durations
- **Cons:** 3 state tensors (1.5x AdamW memory); Apple-only open source; beta3 warmup schedule needed

The benchmark found AdEMAMix consistently outperforms all other optimizers across all training durations. It takes the lead early and maintains it.

## AdamP (ClovaAI, 2020)

AdamP removes the radial component of gradients for scale-invariant parameters (weight matrices).

- **State:** 2 tensors per param (same as Adam)
- **Mechanism:** Projects gradient onto the tangent space of the scale-invariant manifold
- **Additional params:** delta=0.1 (scale-invariance threshold), wd_ratio=0.1 (weight decay ratio for scale-invariant params)
- **Pros:** No new state tensors; good for models with batch/layer normalization
- **Cons:** Published 2020; limited recent LLM benchmarking; ICLR 2021

AdamP is included in timm and used by ConvNeXt and ViT training pipelines. Not widely adopted for LLM pretraining.

## SAGE (Sign Adaptive GradiEnt, 2026)

SAGE is a Lion-style optimizer with an adaptive "safe damper" scale.

- **State:** 1 tensor per param (momentum) + 1 tensor for adaptive scale (O(d) per layer)
- **Mechanism:** Combines Lion direction with EMA of mean absolute gradients as a bounded damper
- **Pros:** Provable bound on scale (<= 1.0); 50% memory reduction vs AdamW hybrid; SOTA on LLaMA 1.3B
- **Cons:** Very recent (ACL 2026 Findings); only tested up to 1.3B params

SAGE replaces AdamW's static 1.0 scale with an adaptive scale that damps high-variance dimensions. The adaptive scale is bounded by 1.0, defaulting to Lion's behavior for "quiet" dimensions.

## SGD

Baselines for comparison.

- **State:** 0 tensors (no momentum) or 1 tensor (with momentum)
- **Cons:** Worst optimal performance and worst LR stability among all tested optimizers

## Key Findings from Benchmarking

The comprehensive the benchmarking-LLM-pretraining study (2025) benchmark of 124M Llama-like models on FineWeb found:

1. **AdEMAMix** is the clear winner across all batch sizes and training durations
2. **D-Muon** leads at short horizons with large batches
3. **Lion** benefits significantly from batch size >= 256; poor at batch 32
4. **Sophia** diverges at small batches; degrades over long training at large batches
5. **Signum** (Lion with beta1=beta2) performs comparably to AdamW
6. **Weight decay matters:** 0.5 weight decay helps Lion/Signum on short horizons
7. **No single optimizer wins universally** — batch size and training duration matter more than optimizer choice for most methods

The Deconstructing What Makes a Good Optimizer study (2025) on 150m–1.2b models found that Adam, Adafactor, Lion, Signum, and Sophia all perform comparably at optimal LR, with SGD being the only clear loser. This suggests optimizer choice can be guided by practical considerations (memory, implementation ease) rather than expected loss gains.

## References

- Lion: Chen et al. "An Empirical Study of AdamW Training Dynamics" (2023)
- Sophia-G: Liu et al. "Second-Order Optimization for LLM Pretraining" (2024)
- Muon: Jordan et al. "Muon: An optimizer for hidden layers in neural networks" (2024)
- AdEMAMix: Wang et al. "AdEMAMix: Better, Faster, Older" (Apple, 2024)
- AdamP: Heo et al. "Slowing Down the Slowdown for Momentum Optimizers on Scale-invariant Weights" (ICLR 2021)
- SAGE: Lee & Kim "Sign-Adaptive Gradient for Memory-Efficient LLM Optimization" (ACL 2026 Findings)
- Benchmarking: "Benchmarking Optimizers for Large Language Model Pretraining" (2025)
- Deconstructing: "Deconstructing What Makes a Good Optimizer for Autoregressive Language Models" (2025)
- Muon Scalable: Moonshot "Muon is Scalable for LLM Training" (2025)
- [[littlelearner-project]] | the benchmarking-LLM-pretraining study | Deconstructing What Makes a Good Optimizer
