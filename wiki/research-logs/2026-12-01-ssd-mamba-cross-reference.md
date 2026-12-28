---
title: SSD Implementation vs Mamba (1, 2, 3) — Cross-Reference Analysis
created: 2026-12-04
type: research-log
tags: []
state: current
sources: []
updated: 2026-12-04
---

# SSD Implementation vs Mamba (1, 2, 3) — Cross-Reference Analysis

Date: 2026-12-01
Last updated: 2026-12-01 (expanded with Mamba-3 Part 2 deep dive)

This document compares our `tinylab/model/ssd.py` implementation against the official Mamba papers and codebase to validate our design choices.

## 1. Architecture Lineage

| Model | Paper | Key Idea | Our Mapping |
|-------|-------|----------|-------------|
| Mamba-1 | arXiv:2312.00752 | Selective SSM (S6), diagonal A, input-dependent B/C/delta, parallel scan + recurrent decode | Not implemented (we use SSD directly) |
| Mamba-2 | arXiv:2405.21060 | SSD: chunkwise algorithm combining parallel intra-chunk + recurrent inter-chunk | **Directly matches our `SSD` class** |
| Mamba-3 | arXiv:2603.15569 | MIMO SSM, complex-valued state, exponential-trapezoidal discretization | Not implemented (future work) |

## 2. SSD Chunkwise Algorithm: Official vs Our Implementation

### 2.1 The Four Steps (Mamba-2 Paper, Section 6)

The official SSD algorithm (from `ssd_minimal.py`, Mamba-2 Part III blog) has four steps:

1. **Diagonal blocks (intra-chunk):** `Y_diag = einsum(C, B, L, X)` where `L = exp(segsum(A))`
2. **Right factors (inputs → chunk state):** `states = einsum(B, decay_states, X)`
3. **Center factors (chunk state → chunk state):** `new_states = einsum(decay_chunk, states)` via scalar scan
4. **Left factors (chunk state → outputs):** `Y_off = einsum(C, states, state_decay_out)`

### 2.2 Our Implementation (`ssd.py:_chunkwise_forward`)

| Step | Official (ssd_minimal.py) | Ours (ssd.py) | Match? |
|------|--------------------------|---------------|--------|
| 1 | `einsum("bclhn,bcshn,bhcls,bcshp->bclhp", C, B, L, X)` where `L = exp(segsum(A))` | `attn_w @ v_c` with softmax + causal mask + RoPE | **Partial** — we use softmax attention instead of raw kernel |
| 2 | `einsum("bclhn,bhcl,bclhp->bchpn", B, decay_states, X)` | `einsum('bnhcs,bnhcd->bnhsd', weighted_B, v_c)` | **Yes** — same einsum pattern, same `decay_per_pos = exp(log_A_cum[..., -1:] - log_A_cum)` |
| 3 | `einsum("bhzc,bchpn->bzhpn", decay_chunk, states)` with `segsum` | `einsum('bhzc,bchpn->bzhpn', decay_chunk, states_padded)` with `segsum` | **Yes** — identical |
| 4 | `einsum('bclhn,bchpn,bhcl->bclhp', C, states, state_decay_out)` | `einsum('bnhcs,bnhsd->bnhcd', weighted_C, states_out)` | **Yes** — same pattern |

### 2.3 Key Difference: Step 1 (Intra-Chunk)

**Official Mamba-2:** Uses the raw SSD kernel — element-wise multiplicative decay mask `L = exp(segsum(A))` applied to `K^T V`. No softmax. This is a *linear attention* form.

**Our implementation:** Uses **softmax attention** with RoPE on QK, then applies the decay mask `L` implicitly through the state-passing (Steps 2-4). The intra-chunk attention is standard causal softmax attention, not the raw SSD kernel.

**Why this matters:** Our local-global coupling (LoGo) uses softmax attention for the local branch (SWA) and SSD for the global branch. The SSD global branch in our code actually *does* use softmax attention in Step 1 (line 220: `attn_w = torch.softmax(attn_logits, dim=-1)`). This is a design choice that makes our global branch more like a "chunked attention with SSM state passing" rather than pure SSD, but preserves all the O(T) training and O(1) decode properties.

**Trade-off:**
- Pure SSD (Mamba-2): Linear attention form, O(C²) per chunk, no softmax, no RoPE. Matches Mamba-2 exactly.
- Our SSD: Softmax attention form with RoPE, O(C²) per chunk, same state-passing between chunks. More expressive locally but deviates from pure SSD.

### 2.4 Stability: The segsum Primitive

The Mamba-2 blog (Part III) emphasizes that naive segsum implementations produce NaNs due to catastrophic cancellation:

1. **Attempt 1** (ratios of cumprods): Fails due to underflow (0.9^10000 ≈ 0).
2. **Fix 1** (segsum in log-space): Uses `cumsum` instead of `cumprod`.
3. **Attempt 2** (differences of cumsums): `x_cumsum[:, None] - x_cumsum[None, :]` — fails due to catastrophic cancellation when cumsums are large.
4. **Fix 2** (no subtractions): Our `segsum()` (ssd.py:36) uses einops-repeat semantics with cumsum along dim=-2. No subtraction. Matches Mamba-2's approach.

**Verdict:** Our segsum implementation correctly follows the Mamba-2 stability fix.

## 3. Discretization: Mamba-1/2 vs Mamba-3

### 3.1 Mamba-1 / Mamba-2 Discretization

Mamba-1 uses the zero-order hold (ZOH) discretization:
```
A_bar = exp(Δ * A)
B_bar = A^(-1) * (exp(Δ * A) - I) * B
```

Mamba-2 paper says they work directly with "discrete parameters" A and B (no discretization step on paper), but kept the same discretization as Mamba-1 in the full codebase. They note: "we hypothesize that 'discrete-centric' variants (such as the gamma normalization of LRU and Griffin) should work equally well."

**Our implementation:** We skip discretization entirely. We compute `A = exp(-dt)` directly from the learned `dt` parameter. This is the "discrete-centric" approach that Mamba-2 says should work.

### 3.2 Mamba-3 Discretization (New, March 2026)

Mamba-3 formalizes the discretization framework in their Part 2 blog. Key findings:

1. **Prior Mamba used a heuristic:** The paper "frankensteined" canonical ZOH and Euler methods. `A_bar_t = exp(Δ_t * A_t)` (ZOH) but `B_bar_t = Δ_t * B_t` (Euler approximation). This works empirically but lacks theoretical grounding.

2. **Exponential-Euler:** Mamba-3's framework recovers the Mamba-1/2 formula as a special case. They call it "exponential-Euler" because it comes from applying an integrating factor `exp(-∫A(s)ds)` and then approximating the state-input integral with Euler's rule.

3. **Exponential-Trapezoidal (new):** Uses both endpoints of the interval to approximate the integral, resulting in an implicit data-dependent convolution of size 2 on the SSM's state-input. The recurrence becomes:
   ```
   h_t = α_t * h_{t-1} + β_t * B_{t-1} * x_{t-1} + γ_t * B_t * x_t
   ```
   where `α_t = exp(Δ_t * A_t)`, `β_t = (1-λ_t) * Δ_t * exp(Δ_t * A_t)`, `γ_t = λ_t * Δ_t`.

**Our status:** We use `A = exp(-dt)`, which corresponds to exponential-Euler (Mamba-1/2). Could upgrade to trapezoidal for more expressive recurrence.

## 4. Mamba-3 Insights: What We're Missing

Mamba-3 (arXiv:2603.15569, ICLR 2026) introduces three improvements over Mamba-2:

### 4.1 MIMO (Multi-Input, Multi-Output) SSM

Mamba-2 uses SISO (single-input, single-output). Mamba-3 generalizes to MIMO by expanding B from `[N]` to `[N×R]` and x from `[P]` to `[P×R]`, turning the outer product `B⊗x` into a matrix multiply `B⊗x^T` with rank R.

**Benefit:** Increases arithmetic intensity from Θ(1) to Θ(R), allowing more FLOPs during the memory-bound decode phase without increasing latency. Mamba-3 (MIMO) improves hardware utilization, increasing decoding FLOPs by up to 4× relative to Mamba-2 at fixed state size.

**Our status:** We use SISO (B is `[n_state]`, x is `[d_head]`). Could upgrade to MIMO for better CPU hardware utilization.

### 4.2 Complex-Valued State Update

Mamba-3 uses a complex-valued state update rule equivalent to data-dependent RoPE embeddings, enabling richer state tracking than Mamba-2's real-valued recurrence.

**Benefit:** Solves synthetic tasks (parity detection, state tracking) that Mamba-2 fails. Mamba-3's complexification enables near-perfect solution of arithmetic tasks, while Mamba-2 performs not better than random guessing.

**Our status:** Not implemented. Our state is real-valued. This is a known limitation of linear RNN-style models (Grazzi et al. 2025, Merrill et al. 2025).

### 4.3 Exponential-Trapezoidal Discretization

Mamba-3 formalizes Mamba-2's "exponential-Euler" discretization and adds a more expressive "exponential-trapezoidal" variant that induces an implicit convolution on the state-input.

**Benefit:** Can replace the short causal convolution used in Mamba-2. Combined with explicit B,C biases, Mamba-3 can empirically replace the short causal convolution in language model architectures.

**Our status:** We use `A = exp(-dt)`, which is exponential-Euler (Mamba-2 / Mamba-1). Could upgrade to trapezoidal.

### 4.4 BC / QK Normalization

Mamba-3 adds RMS normalizations following the B,C projection, mirroring QKNorm commonly used in modern Transformers. This stabilizes large-scale runs and removes the need for the post-gate RMSNorm layer that Mamba-2 introduced.

**Our status:** Not implemented. No normalization on B,C projections.

## 5. Recurrent Decode: Official vs Our Implementation

### 5.1 Mamba-2 Recurrent Path (`mamba2.py:step`)

The official Mamba-2 recurrent step does:

```python
dt = F.softplus(dt + self.dt_bias)
dA = torch.exp(dt * A)          # [B, H]
dBx = torch.einsum("bh,bn,bhp->bhpn", dt, B, x)  # [B, H, N, P]
ssm_state.copy_(ssm_state * rearrange(dA, "b h -> b h 1 1") + dBx)
y = torch.einsum("bhpn,bn->bhp", ssm_state, C)
```

Key points:
- Processes **one token at a time** (T=1)
- State shape: `[B, nheads, headdim, d_state]` = `[B, H, P, N]`
- Outer product `B ⊗ x` for state update (SISO)
- Arithmetic intensity: ~2.5 ops/byte (memory-bound)

### 5.2 Our Recurrent Step (`ssd.py:_chunkwise_forward_step`)

Our recurrent step processes **one token at a time** but pads to chunk size C=64:

```python
x_padded = F.pad(x, (0, 0, 0, C - 1))  # [B, C, d_model]
# ... projects all C positions ...
# Step 1: intra-chunk attention (only first token is real)
# Step 2: new contribution from this token → state
new_contrib = einsum('bhcs,bhcd->bhsd', weighted_B, v_c)  # [B, h, n_state, d_head]
# Step 3: decay previous state, add new
new_state = state * decay_chunk[..., None, None] + new_contrib  # [B, h, n_state, d_head]
# Step 4: state → output
inter_out = einsum('bhcs,bhsd->bhcd', weighted_C, new_state)  # [B, h, C, d_head]
```

Key points:
- **Pads single token to chunk size** — processes C positions but only first is real
- State shape: `[B, n_heads, n_state, d_head]` = `[B, H, N, P]` (same as Mamba-2, transposed)
- Outer product `B ⊗ x` for state update (SISO) — same as Mamba-2
- Decay: `exp(log_A_cum[..., -1])` = scalar per head (same as Mamba-2's `dA = exp(dt * A)`)

### 5.3 Validation: Our Recurrent Step Matches Mamba-2

| Aspect | Mamba-2 | Ours | Match? |
|--------|---------|------|--------|
| State shape | `[B, H, P, N]` | `[B, H, N, P]` | **Yes** (transposed, same size) |
| State update | `dA * state + dt * B * x` | `decay * state + new_contrib` | **Yes** — `decay = exp(log_A_cum[-1]) = product of decays = dA` |
| Single-token | T=1 | T=1 (padded to C) | **Yes** — only first token output is real |
| SISO | Outer product B⊗x | Outer product B⊗x | **Yes** |
| Discretization | `dA = exp(dt * A)` (exponential-Euler) | `A = exp(-dt)` (same) | **Yes** — Mamba-3 formalizes this as "exponential-Euler" |

**Conclusion:** Our recurrent step is algorithmically equivalent to Mamba-2's recurrent decode. The only difference is our padding to chunk size C, which adds O(C) overhead per token but keeps the same O(1) asymptotic complexity.

## 6. Performance Implications

### 6.1 Our Benchmark Results (CPU, OMP=12)

| Metric | Value |
|--------|-------|
| Eager gen at 128k | 0.2 tok/s |
| Recurrent gen at 128k | 5.1 tok/s |
| Speedup (recurrent/eager) | 25.5x |
| Parallel SSD per-token | 48k–377k tok/s |
| Recurrent SSD per-token | 727–878 tok/s |

### 6.2 Why Parallel SSD Is Faster Per-Token But Not Used for Decode

The official Mamba-2 blog (Part III) explains: the SSD chunkwise algorithm processes the sequence in parallel using matmuls (tensor cores on GPU). On CPU, our parallel SSD is 55–518x faster per-token than recurrent.

**But** parallel decode reprocesses the entire growing context at each step:
- Step 1: process 1 token → O(C²) work
- Step 2: process 2 tokens → O(C²) work
- ...
- Step T: process T tokens → O(C²) work
- **Total: O(T² × C²)** — quadratic in sequence length

Recurrent decode processes only the new token:
- Step 1: pad to C, process C positions → O(C²) work
- Step 2: pad to C, process C positions → O(C²) work
- ...
- Step T: pad to C, process C positions → O(C²) work
- **Total: O(T × C²)** — linear in sequence length

At T=128k, C=64: parallel = 128,000² × 64² ≈ 6.7×10¹⁷ ops vs recurrent = 128,000 × 64² ≈ 5.2×10⁸ ops. **130 million times fewer operations.**

### 6.3 GPU vs CPU Differences

On GPU (H100), Mamba-2 achieves 2–8x speedup over Mamba-1 because:
1. SSD uses matmuls → tensor cores (312 TFLOPS BF16 vs 19 TFLOPS FP32 on A100)
2. Chunked algorithm: only Step 3 (inter-chunk scan) is sequential, operating on T/C ≈ T/256 positions

On CPU, we don't have tensor cores. The advantage of SSD's matmul-heavy algorithm is reduced. Our benchmarks show:
- Parallel SSD: 48k–377k tok/s (matmul-heavy, benefits from OMP=12)
- Recurrent SSD: 727–878 tok/s (same per token regardless of T)

The 55–518x speedup of parallel over recurrent is real on CPU but irrelevant for decode because of the O(T²) vs O(T) total cost.

### 6.4 Mamba-3 Performance Claims

Mamba-3 (MIMO variant) achieves:
- 1.5B scale: +2.2 points over Transformers, +1.9 over Mamba-2, +1.8 over GDN
- Comparable perplexity to Mamba-2 with **half the state size** (N=64 vs N=128)
- Up to 4× more decoding FLOPs at fixed state size without increasing latency

## 7. Validation Summary

| Aspect | Verdict |
|--------|---------|
| SSD chunkwise algorithm (Steps 1-4) | **Matches Mamba-2** except Step 1 uses softmax attention instead of raw linear attention kernel. This is a deliberate design choice for LoGo. |
| Recurrent decode (step function) | **Matches Mamba-2** — same state shape, same SISO outer-product update, same exponential-Euler discretization. |
| Chunk-based state passing | **Matches Mamba-2** — intra-chunk parallel + inter-chunk recurrent is the core SSD insight. |
| segsum stability | **Matches Mamba-2** — no subtractions, uses cumsum with einops-repeat semantics. |
| SISO recurrence | **Matches Mamba-2** (not Mamba-3 MIMO). |
| Discretization | **Matches Mamba-2** (exponential-Euler, not Mamba-3 trapezoidal). |
| Real-valued state | **Matches Mamba-2** (not Mamba-3 complex-valued). |
| BC/QK normalization | **Not implemented** (Mamba-3 addition). |

**Bottom line:** Our SSD implementation is a faithful Mamba-2 clone with one key deviation: Step 1 uses softmax attention with RoPE instead of the raw SSD linear attention kernel. This makes our global branch more like a "chunked attention with SSM state passing" rather than pure SSD, but preserves all the O(T) training and O(1) decode properties.

## 8. Future Work

1. **MIMO SSM:** Upgrade to rank-R projections for better CPU hardware utilization during decode. Mamba-3 shows 4× more FLOPs at fixed state size without latency penalty.
2. **Complex-valued state:** Add complex-valued state update for better state tracking (parity, counting tasks). Mamba-2 fails parity; Mamba-3 solves it near-perfectly.
3. **Trapezoidal discretization:** Replace `A = exp(-dt)` with exponential-trapezoidal for more expressive recurrence (replaces short causal convolution).
4. **Chunk size tuning:** Our default C=64 is from Mamba-2. Mamba-3 suggests C = N = P for optimal FLOP balance. Our model has n_state=128, d_head=128, so C=128 might be better.
5. **BC/QK normalization:** Add RMS normalization after B,C projections for stability (Mamba-3 addition).
6. **Pure SSD Step 1:** Consider removing softmax from SSD Step 1 to match Mamba-2 exactly (use raw kernel `L = exp(segsum(A))` instead).

## 9. Related Work

- **Jamba (A21 Labs):** Hybrid Transformer-Mamba MoE architecture. Interleaves Transformer and Mamba layers. Shows Mamba layers can coexist with attention in a single model.
- **Zamba (Zyphra):** 7B SSM-transformer hybrid. Combines Mamba backbone with shared attention module. 2× faster inference than comparable transformers.
- **TransMamba:** Sequence-level hybrid Transformer-Mamba. Shows Mamba blocks can be inserted at sequence level in transformers.
- **Gated DeltaNet (GDN):** SISO linear RNN with identity-plus-low-rank state transitions. Mamba-3's closest SISO competitor at 1.5B scale.
- **GRiffin:** Gated linear attention + local attention. Uses "gamma normalization" (discrete-centric) — same philosophy as our approach.
- **Retentive Network:** Mentioned by Mamba-2 as a "chunkwise" algorithm precursor. Computes quadratic form on chunks and passes final state. Mamba-2's derivation comes from block matrix decomposition, a different direction.
- **Gated Linear Attention (GLA):** Similar chunkwise recurrence pattern. Mamba-2's block decomposition makes parallelization more obvious.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
