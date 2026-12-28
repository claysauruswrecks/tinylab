---
title: Looped Mamba-SSD Gradient Flow — Research Findings
date: 2026-12-06
authors: [0xgang]
status: verified
type: concept
created: 2026-12-06
updated: 2026-12-09
tags: [spectral-norm, stability, deeploop, model]
---

# Looped Mamba-SSD Gradient Flow — Research Findings

## 1. Are small gradients in looped layers a problem?

**Yes, but not the way you might think.** The literature shows two distinct issues:

### Issue A: Gradient vanishing in early loops
When the backward signal shrinks per loop by a factor rho, the lost gradient for truncated BPTT is approximately rho^k. Trained models show rho in the range 0.35–0.88:

| Model | Loops (R) | rho | Lost gradient at k=1 |
|-------|-----------|-----|---------------------|
| SmolLM2 | 8 | 0.35 | 30% |
| Parcae-370m | 16 | 0.81 | 82% |
| Huginn-3.5B | 32 | 0.88 | 90% |
| Ouro-1.4B | 4 | 1.88 (growing) | 92% |

At rho=0.81, keeping only the last loop loses 82% of the gradient. This is a real problem for truncated BPTT.

### Issue B: Weight-sharing correlation amplifies both forward and backward effects
Loop-muP (Theorem 1) proves that weight sharing makes successive loop-step updates correlated, changing the squared-norm accumulation from Theta(N) (random walk) to Theta(N^2) (linear norm growth). This means:

- Forward pass: residual-stream norm grows as N, requiring epsilon=1/N (not 1/sqrt(N))
- Backward pass: the same update is read by all R visits in the next forward pass

### Issue C: Input-gradient vanishing at fixed points
Stability and Generalization in Looped Transformers (2604.15259) shows that if the spectral radius of the Jacobian at a fixed point is rho(J)<1, then dx_T/dx_0 converges to 0 exponentially. This is a fundamental problem: if the loop converges to a stable fixed point, gradients vanish completely.

## 2. How others got looped models to work

### DeepLoop (Princeton, 2607.13491)
- **Scaling**: alpha=(2N)^{1/2}, beta=(8N)^{-1/2} (p=1/2)
- **Key insight**: Tied-depth requires p>=1/2 in the conservative aligned regime (gamma=1)
- **Result**: Trained GPT-2 small (125M) with R=3,5,7 on H200 GPUs
- **Compute**: 22 GPU-hours for R=3 at small scale
- **Finding**: p<0.45 fails to escape loss floor; p>=0.55 works but higher p gives worse loss

### Loop-muP (2606.18524)
- **Scaling**: epsilon = lambda/(N * sqrt(L)) for L unique layers looped N times
- **Key insight**: 1/N controls within-loop correlation; 1/sqrt(L) controls across-layer variance
- **LR transfer**: Optimal LR depends only on L, not N — can transfer from small to large N
- **Result**: Trained Llama-style pre-norm Transformers with N up to 64

### CHASE / Looped Mamba (2607.10110)
- **Architecture**: Looped Mamba-2 (N=3 layers, R=4 steps)
- **Training**: 100B tokens, 370M params, 8 H100 GPUs
- **Key difference**: Uses standard Mamba-2 (not SSD), trained 3 stages
- **Result**: Competitive with non-looped models at same parameters

### Parcae (2604.12946)
- **Architecture**: Loop Mamba-2 with spectral-norm constrained injection
- **Training**: 1.3B params, 16 loops
- **Key insight**: Instability comes from unconstrained spectral radius of A matrix
- **Fix**: Parameterize A as negative diagonal matrix: A = Diag(-exp(log_A))
- **Result**: 6.3% lower validation perplexity than prior looped models

### Fully Looped Transformer (2605.18797)
- **Architecture**: Exposes recurrent state to every layer (FLA) + Attention Injection
- **Result**: Stable through 12 loops; baseline LT collapses at 9 loops

### Closing the Loop (2610.00673)
- **Architecture**: Ouro-style with exit gate
- **Training**: 310B tokens (210B pretrain + 100B mid-train), 1.4B params
- **Key fix**: LR warmup prevents early exit-gate collapse; beta=0.15 enables recovery
- **Result**: 25x smaller than Ouro-1.4B, 3% of training compute

## 4. What this means for our model

### The gradient values we see (p=0.0125):
- Block 0: 9.75e-05 (first block, normal)
- Block 1: 1.39e-24 (near-zero)
- Block 2: 4.46e-20 (near-zero)
- Block 3: 1.52e-15 (near-zero)
- Block 4: 4.52e-11 (weak)

### The problem:
Our p=0.0125 gives alpha=1.035, beta=0.949. The ratio beta/alpha=0.92 is close to 1:1. The papers show:

|- DeepLoop (p=1/2): beta/alpha = 1/(4N) = 1/(4*36) = 0.0069 for N=36 (GPT-2 small, R=3)
|- Loop-muP: epsilon=1/N = 1/36 = 0.028 for N=36
|- Our p=0.10: beta/alpha = 0.50
|- Our p=0.0125: beta/alpha = 0.92

**Our p=0.0125 beta/alpha is 132x LARGER than DeepLoop's recommended ratio (0.0069).**

**HOWEVER: Testing on 2026-12-07 showed p has NO effect on dead gradient % in either fresh or checkpoint models.** All p values (0.0125, 0.25, 0.375, 0.50) produce identical dead % (15.2% fresh, 89.9% checkpoint). The p ratio is a theoretical concern but not the practical cause of gradient death in this architecture. The actual root cause is the re-inject mechanism (see `gradient-death-fix-2026-12-07.md`).

### The fix:
All working looped models use beta/alpha << 1. The papers converge on:

1. **DeepLoop p=1/2**: beta/alpha = 1/(4N). For N=36 (GPT-2 small), this is 0.0069. For N=56 (R=7), this is 0.0045.
2. **Loop-muP epsilon=1/N**: For N=36, this is 0.028. More aggressive but empirically better loss.
3. **Empirical sweet spot**: DeepLoop's p-sweep shows p<0.45 fails; the best loss is at p=0.45-0.50.

### Our mistake:
We went the wrong direction. Lowering p makes beta/alpha closer to 1, which makes the problem WORSE. We should go the OTHER way — increase p to make beta/alpha smaller.

### Recommended direction:
- **p=0.25 (DeepNorm)**: alpha=(2N)^{0.25} = 2.38, beta=(8N)^{-0.25} = 0.42, ratio = 0.18
- **p=0.375 (between DeepNorm and DeepLoop)**: alpha=(2N)^{0.375} = 3.05, beta=(8N)^{-0.375} = 0.26, ratio = 0.085
- **p=0.50 (DeepLoop)**: alpha=(2N)^{0.50} = 4.00, beta=(8N)^{-0.50} = 0.125, ratio = 0.031

The DeepNorm p=1/4 is the DEEPER version of what we need — not shallower.

## 5. Empirical p=0.15 vs p=0.0125 comparison (2026-12-06)

### The surprise: p=0.15 has WORSE gradients than p=0.0125

When we loaded the p=0.15 checkpoint (0448, 7.28B tokens) with p=0.15 code:

| Block | p=0.15 (0448) | p=0.0125 (1759) |
|-------|---------------|-----------------|
| 0 | 5.96e-03 | 9.75e-05 |
| 1 | 4.91e-33 | 1.39e-24 |
| 2 | 5.88e-27 | 4.46e-20 |
| 3 | 1.37e-20 | 1.52e-15 |
| 4 | 2.82e-13 | 4.52e-11 |

**Both are essentially zero in blocks 1-4.** p=0.15 is actually worse than p=0.0125 in the looped blocks. This means the gradient vanishing is NOT just about the alpha/beta ratio — it's a structural issue with how the backward signal flows through the looped depth.

### Why both fail
Even with alpha=1.516 and beta_reinject=0.637 (ratio=0.42), the gradient signal is completely suppressed in looped blocks. The root cause appears to be:

1. **Alpha_reinject learned to suppress branch output**: During the 7.28B token training, alpha_reinject moved from 0.536 to 0.637 — but the optimizer never pushed it high enough to restore gradient flow. The branch output remains too small relative to the skip.

2. **The skip path absorbs all gradient**: With alpha=1.516, the skip connection dominates the residual stream. Backprop flows through the skip path (no weights to update) but the gradient for the branch weights is tiny because the skip path provides a much lower-loss path through the residual.

3. **This matches DeepLoop's own finding**: DeepLoop trains at 125M params with alpha=4.0, beta=0.125. Our alpha=1.516 is too SMALL — the skip connection needs to be LARGER relative to the branch to stabilize the forward pass, which paradoxically makes gradient flow worse for training.

### Conclusion
The gradient vanishing is structural, not just scaling. The fix requires either:
- **Much larger alpha** (p=0.50, alpha=4.0) to match DeepLoop's scaling
- **Architectural changes** (e.g., exit gates, attention injection) to preserve gradient signal
- **Massive scale** (100B+ tokens) to accumulate weak signals

Going p smaller (toward 0) makes it worse. Going p larger (toward 0.50) is the correct direction.

## 6. Summary of key takeaways

1. **Small gradients in looped layers ARE a problem** — confirmed by multiple papers. The backward signal shrinks per loop (rho=0.35-0.88), and truncated BPTT loses 30-90% of gradient.

2. **The fix is NOT to make p smaller.** Making p smaller moves beta/alpha toward 1, which makes gradient suppression WORSE. All working models use beta/alpha << 1.

3. **DeepLoop p=1/2 is the conservative stable choice.** It gives beta/alpha = 1/(4N) = 0.0069 for N=36. This is 132x smaller than our p=0.0125 setting.

4. **Looped Mamba training requires massive scale.** CHASE used 100B tokens, 370M params, 8 H100s. Our 2.5M param model is 148x smaller.

5. **Spectral-norm constraints matter.** Parcae found that unconstrained spectral radius of A causes instability. This is a separate concern from alpha/beta scaling.

6. **Exit-gate collapse is a real risk.** "Closing the Loop" shows that LR warmup and beta>=0.15 are needed to prevent the exit gate from collapsing to the first loop.

## 7. Activation Function Fix (2026-12-07)

The gradient vanishing diagnosed above has a **second root cause** beyond scaling: activation function selection. The SiLU→GELU and ReLU→LeakyReLU switch documented in [[activation-function-selection]] addresses the structural gradient death in looped blocks.

After the activation fix, smoke tests show 0 dead gradients out of 27 parameters (vs. blocks 1-4 receiving <1e-10 before). This is a necessary but not sufficient fix — the model still needs proper scaling (p value) and sufficient training tokens to realize the improvement.

### Current Activation Inventory

| Component | Before | After | Rationale |
|-----------|--------|-------|-----------|
| FusedGLUMLP FFN | SiLU | **GELU** | Mean deriv 0.84, no zero-gradient trough |
| LoGo gate MLP | ReLU | **LeakyReLU(0.1)** | Preserves negative gate scores |
| Hybrid MoL gates | SiLU | **LeakyReLU(0.1)** | Same as LoGo gate |
| MoE expert | ReLU² | **SiLU** (default) | ST-MoE standard; GELU configurable |
| SSD/Mamba-3 | Linear | **Linear** | No activation in SSM |

## 8. Re-Inject Gradient Death (2026-12-07)

Despite fixing scaling (p=0.5) and activations (GELU/LeakyReLU), the **2-round architecture** (n_rounds=2) still suffered gradient death in looped blocks. The root cause was the **re-inject boundary operator**:

```python
# body() method: after each block
x = x * self.alpha + block_out
x = RMSNorm(x)
if self.re_inject:
    x = x + self.alpha_reinject * e  # e = layer0_out (anchor output)
```

### Empirical Diagnosis

| Config | Gate Bias Gradient | Status |
|--------|-------------------|--------|
| 1 round, no re-inject | 0.379 | STRONG |
| 2 rounds, no re-inject | 5.23 | MASSIVE |
| 2 rounds, with re-inject | ~1e-09 | DEAD |

The re-inject creates a gradient path that flows from the next round back to `layer0_out` (anchor output). This long gradient path through the previous round's computation graph causes massive dampening.

### Root Cause Analysis

The re-inject `x = x + alpha_reinject * e` is applied after **every** block, not just the last one. This means:
1. The input to the next block is `x + alpha_reinject * layer0_out`
2. The gradient from the next round flows back through the re-inject addition to `layer0_out`
3. The `layer0_out` is the output of the anchor block, which was computed in round 1
4. The gradient path from round 2 back to round 1 is: `loss → nf → round2 blocks → re-inject → layer0 → round1 blocks`
5. This path goes through 4 blocks (round 1) × 4 blocks (round 2) = 8 blocks of dampening

The dampening per block is approximately `0.015` (RMSNorm × weight norms). After 8 blocks: `0.015^8 = 3.3e-14`. This is why gradients are effectively zero.

### The Research Solution: Attention Injection

The **Fully Looped Transformer** (arXiv:2605.18797) solves this exact problem. They found that directly adding the previous loop state to the residual stream causes gradient oscillation and residual amplification. Their fix:

**Attention Injection (AI)**: Instead of `x = x + alpha * e`, use the previous loop state as a **cross-attention query** to select information from the current layer:

```python
# Old (direct addition):
x = x + alpha_reinject * e

# New (Attention Injection):
# Previous loop state h_D^(t-1) becomes query Q
# Current layer output z_l^(t) becomes key K and value V
# a_l^(t) = Attention(Q=W_Q * h_D^(t-1), K=W_K * z_l^(t), V=W_V * z_l^(t))
# x = x + a_l^(t)  # Inject the attention output, not the raw state
```

Key properties of Attention Injection:
- **Softmax normalization**: The attention weights are normalized by softmax, so the injected signal is a normalized mixture of value vectors. The magnitude is mediated by the current value stream, not directly determined by the previous state.
- **No additional parameters**: Reuses the Self-Attention projection matrices W_Q, W_K, W_V as Cross-Attention matrices. No new parameters needed.
- **KV-cache compatible**: Injecting through Q (not K or V) preserves KV-cache reuse.
- **Proven stable**: The Fully Looped Transformer trains through 12 loops; the vanilla baseline collapses at 9 loops.

### Implementation Options

**Option A: Attention Injection (recommended)**
- Replace direct re-inject with cross-attention injection
- Use previous round's output as query, current layer output as key/value
- No new parameters; reuses existing attention projections
- Most aligned with research

**Option B: Disable re-inject (quick fix)**
- Set `re_inject = False` in the model config
- Gradients become MASSIVE (5.23) without re-inject
- Risk: anchor block's output is not injected into looped blocks
- May reduce model quality if the anchor signal is important

**Option C: Re-inject only after last block**
- Move re-inject from after-each-block to after-last-block
- Reduces gradient path length from 8 blocks to 4 blocks
- Still has dampening but less severe (0.015^4 = 5.1e-8)

**Option D: Fully Looped Architecture (FLA)**
- Make the previous round's output available to EVERY block, not just the last one
- Each block receives `h_D^(t-1)` directly, not through a chain of transformations
- Combined with Attention Injection for stability

### Current Status — FIXED (2026-12-08)

Attention Injection has been implemented and verified. The re-inject now uses cross-attention injection (Q from previous round's last tokens, K/V from current block's full sequence) with multi-token queries to ensure non-zero gradients through Q/K projections.

**Resolution summary:**
1. Double RMSNorm → removed (fixed)
2. p=0.75 → reduced to p=0.5 (fixed)
3. Direct re-inject → Attention Injection (fixed, commit 0e28190)
4. Layer 0 connection → added `x = layer0_out` (fixed, commit 67OVqMp)
5. SSD out_proj → always active (fixed, commit f480b4c)
6. Local SWA blend → 50/50 (fixed, commit f480b4c)
7. ContextNorm when head_dim != d_model (fixed, commit f480b4c)

Fresh models now achieve **100% gradient flow** (124/124 params alive). See [[composition-model-gradient-flow-fixes]] for full details.
