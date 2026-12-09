---
title: Hybrid SSM-Attention Fusion — Frontier Approaches to State Sharing
created: 2026-12-08
updated: 2026-12-08
type: concept
tags: [ssm, attention, hybrid, sisa, march, hymba, memmamba, global-local, score-fusion, state-anchoring, cross-attention]
sources: []
state: [CURRENT]
---

# Hybrid SSM-Attention Fusion — Frontier Approaches to State Sharing

## Overview

Multiple 2025–2026 papers address how to share information between SSM and attention branches within the same layer. Our CompositionModel uses LoGoAttention with parallel SSD (global) and SWA (local) branches. The question is: how should the global SSD state influence the local SWA branch?

## Approaches from the Literature

### 1. SISA — Score-Level Fusion (Forget Attention, arXiv:2606.02332)

**Key idea**: Add the SSM's decayed state transition kernel directly into the attention **scores** (before softmax), not the outputs.

**Mechanism**:
```
s_ij = q_i^T k_j / sqrt(d)   +   lambda_h * exp(g_i - g_j) * C_tilde_i^T B_tilde_j   +   (F_i - F_j)
```
- Term 1: Standard content-based attention (query-key dot product)
- Term 2: Mamba-3-style SSM state transition — a decayed match between rotated SSM projections
- Term 3: FoX-style forget gate — recency bias that fades with distance

**Why it matters for us**: SISA adds the SSM state transition as a positional/orientation signal in the attention scores. The SSM's data-dependent decay and rotation already encode relative position, so SISA drops RoPE entirely. The SSM never shapes the values — only the scores.

**Results**: SISA outperforms parameter-matched Transformer and FoX in language modeling. Only SISA benefits from context beyond the training window (−0.028 nats at 50M on FineWeb-Edu up to 64K tokens).

**Relevance to our architecture**: Instead of appending the global SSD output as a KV token to local SWA, we could add a score-level term where the global SSD state at each position modulates the local SWA attention scores. The global state's decay factor exp(g_i - g_j) would bias attention toward recently relevant positions.

### 2. MARCH — State Anchors with Content-Routed Retrieval (ICLR 2027, arXiv:2608.12435)

**Key idea**: Periodically checkpoint the recurrent state as "state anchors" at chunk boundaries. Each anchor gets a content-conditioned routing key. At each token, the model queries all visible anchors and aggregates their readouts.

**Mechanism**:
```
At anchor boundary b_m:
  A^(m,ℓ) = S_(b_m)^(ℓ)    ← snapshot of recurrent state
  κ_m^(ℓ) = W_k * u_m^(ℓ)  ← routing key from anchor's aligned readout

At token t:
  ρ_t = W_R * x_t           ← routing query
  a_(t,m) = ρ_t^T κ_m       ← score against each visible anchor
  o_t = S_t q_t + Σ π_(t,j) A^(j) q_t   ← current state readout + weighted anchor readouts
```

**Key design choices**:
- **Cumulative checkpoints** (46.4%) outperform disjoint chunking (45.1%) — states capture successive stages of evolving memory
- **Anchor-derived keys** (48.7% NIAH) outperform pooled-segment keys (39.7%) and state-derived keys (44.8%)
- **Null route option** with zero payload allows bypassing historical memory when not needed
- **Top-K sparse** variant (K=4) trades accuracy (41.3% vs 48.7%) for 40% lower first-token latency

**Relevance to our architecture**: MARCH checkpoints the global SSD state at chunk boundaries (exactly our loop/round boundaries). Each checkpoint becomes an anchor with a learned routing key. The local SWA can attend to these anchors instead of just its local window. This is a natural fit for our `n_rounds=2` architecture — each round's global state becomes an anchor that the next round's local SWA can query.

### 3. Hymba — Hybrid-Head Parallel Architecture (ICLR 2025)

**Key idea**: Within each layer, attention heads and SSM heads process the same input in parallel (not sequentially). Outputs are normalized and re-scaled by learnable vectors, then averaged.

**Key mechanism**:
```
Y = W_out [ β1 * norm(Mattn * X̃) + β2 * norm(Mssm * X̃) ]
```
- β1, β2 are learnable per-channel re-scaling vectors
- Input X̃ is prepended with learnable "meta tokens" that serve as learned cache initialization
- SSM heads summarize global context; attention heads provide high-resolution recall

**Key insight**: "SSM heads summarize the context through a constant cache and thus function as fading memories, which gradually forget the details of past events while retaining their core or gist. This enables replacing most global attention with local attention."

**Relevance to our architecture**: Hymba shows that SSM heads can replace global attention entirely — the SSM's context summarization allows attention heads to use only local windows. Our local SWA already uses a small window; Hymba validates this design. The learnable β1/β2 re-scaling is a simpler alternative to our fixed 50/50 blend.

### 4. MemMamba — State Summarization with Cross-Token Attention (arXiv:2510.03279)

**Key idea**: A "Note Block" compresses salient tokens into a state pool. When forgetting is detected (threshold-based), cross-token attention restores forgotten information from the pool.

**Mechanism**:
```
if I_token(x_t^l) > τ_1:
    s_t^l = N^l(x_t^l)     ← compress summary
    S_t^l = Insert(S_(t-1)^l, s_t^l)   ← add to state pool

if I_state(z_(t-1)^l) > τ_2:
    c_t^(token,l) = Attention(Q=h_t^l, K=s_tilde_(t-1)^l, V=s_tilde_(t-1)^l)
```

**Key features**:
- **Threshold-based activation**: Cross-token attention only fires when forgetting is detected
- **State pool** (capacity=50, FIFO/priority replacement): Stores compressed summaries
- **Cross-layer attention**: Triggered every p layers, aggregates summaries from last g layers
- **48% speedup** vs Transformer at context lengths up to 60K tokens
- **Passkey retrieval**: Works at 200K+ token contexts where Mamba fails completely

**Relevance to our architecture**: MemMamba's cross-token attention between current state and compressed summaries is similar to our Attention Injection (re-inject), but with a threshold-based gate. Instead of always injecting, the model learns when the state is forgetting and needs restoration.

### 5. Harmonic — Hierarchical SSM Timescales (arXiv:2606.24650)

**Key idea**: Stack three SSM levels at progressively slower timescales (τ ≈ 4/32/128). Each level receives the **prediction error** of the level below (not the raw hidden state).

**Mechanism**:
```
h_ℓ(t) = A_ℓ(t) ⊙ h_ℓ(t-1) + b_ℓ(t)
e_ℓ = h_(ℓ-1) - P_ℓ(h_ℓ)    ← prediction error from level below
h_(ℓ+1) receives RMSNorm(e_ℓ) as input
```

**Key findings**:
- **Error signals** (not raw states) passed between levels prevent gradient explosion
- **Timescale hierarchy** (τ₁≪τ₂≪τ₃) is the load-bearing component
- At 64K tokens, Harmonic trains successfully while Mamba and Transformer run out of memory
- Outperforms Mamba at every tested length by 0.7–1.8%

**Relevance to our architecture**: The prediction-error inter-level signal is a clean way to pass information between global and local branches. Instead of adding the global SSD output to the local SWA output, we could pass the residual (what the global branch failed to explain) to the local branch.

### 6. TransXSSM — Unified RoPE for Hybrid Models (arXiv:2506.09507)

**Key idea**: Apply the same Rotary Position Embedding to both attention (Q, K) and SSM (C, B) projections, creating a consistent positional phase across both modules.

**Mechanism**:
```
f_Q(q, m) = q * e^(i·m·θ)
f_C(c, m) = c * e^(i·m·θ)
attn_score = <f_Q(q_m, m), f_K(k_n, n)>
ssd_score  = <f_C(c_m, m), f_B(b_n, n)>
```

**Key insight**: "A Transformer layer and an SSM layer will 'see' positional shifts in the same way, facilitating seamless information flow between the two."

**Relevance to our architecture**: Our SSD uses chunkwise processing with implicit positional encoding (segsum-based). If we want the global SSD state to influence local SWA scores, we need a consistent notion of position across both branches. TransXSSM shows that unified RoPE achieves this.

## Comparison Matrix

| Approach | Fusion Point | State Inheritance | KV Augmentation | Score Modulation | Cross-Attention |
|----------|-------------|-------------------|-----------------|------------------|-----------------|
| SISA | Attention scores | No | No | Yes (SSM decay) | No |
| MARCH | Residual fusion | Yes (anchors) | No | No | Yes (anchor routing) |
| Hymba | Output blending | No | No | No | No |
| MemMamba | Residual fusion | Yes (pool) | No | No | Yes (pool→current) |
| Harmonic | Error passing | Yes (hierarchy) | No | No | No |
| TransXSSM | Position encoding | No | No | No | No |

## Recommendations for Our Architecture

### For SSD State Inheritance (Option B)

**Best match: MARCH** — State anchors at chunk boundaries with content-routed retrieval.

Our `n_rounds=2` architecture naturally maps to MARCH's anchor checkpoints:
- Round 1 global SSD state → anchor 1
- Round 2 local SWA queries both anchors via routing keys
- Cumulative checkpoints outperform disjoint chunking (46.4% vs 45.1% NIAH)

**Implementation sketch**:
```python
# After each round's global SSD:
self.anchor_states[round] = global_ssd_state   # snapshot at round boundary

# In local SWA:
anchor_keys = [self.anchor_key_proj(state) for state in self.anchor_states]
anchor_values = [state for state in self.anchor_states]
routing_query = self.routing_query_proj(x)
anchor_scores = routing_query @ anchor_keys.T  # [B, T, num_anchors]
anchor_weights = softmax(anchor_scores)
anchor_readout = sum(anchor_weights[m] * anchor_values[m] for m in visible_anchors)
local_swa_out = local_swa_out + anchor_readout
```

### For Local SWA Influence from Global SSD

**Best match: SISA (score-level) or MemMamba (cross-token attention)**

- **SISA approach**: Add global SSD decay factor to local SWA attention scores
  - Pros: No new parameters, naturally encodes position
  - Cons: Requires unified position encoding across branches

- **MemMamba approach**: Cross-token attention between global SSD summary and local SWA
  - Pros: Threshold-based (only fires when needed), proven at 200K+ contexts
  - Cons: Extra attention computation

- **Simplest**: Hymba's learnable β1/β2 re-scaling on the blended output
  - Pros: One learnable vector pair, replaces fixed 50/50 blend
  - Cons: No information flow between branches, just output scaling

### Hybrid Recommendation

For maximum research alignment with minimal engineering cost:

1. **SSD state inheritance**: MARCH-style anchors at round boundaries
2. **SWA influence**: SISA-style score modulation (global decay factor biases local SWA scores)
3. **Output blend**: Hymba-style learnable β1/β2 scaling

This gives us state inheritance + score-level fusion + learnable output scaling — three orthogonal mechanisms that each add a different type of information flow between global and local branches.

## See Also

- [[lo-go-token-level-local-global]] — LoGo local-global attention architecture
- [[ssd-chunkwise-attention]] — SSD chunkwise attention mechanism
- [[composition-model-gradient-flow-fixes]] — Structural gradient flow fixes
- [[looped-mamba-gradient-flow]] — Looped Mamba research findings
- [[looped-residual-scaling]] — DeepNorm, DeepLoop, Loop-muP scaling families
- [[input-reinjection]] — Re-inject mechanism and Attention Injection solution
