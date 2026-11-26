# Specification: HybridGlobalMoL Layer (LoGo × 2, Paper Methods)

## Overview

Replace `SplitStageHybrid` with `HybridGlobalMoL` — a Mixture-of-Layers stage with
**two levels of LoGo coupling**, using the **paper's parameter-efficient design**:

1. **Level 1 (shared block)**: Shared block uses LoGoAttention with paper methods —
   shared QKV + LP transforms for global, ContextNorm on branch outputs, threshold
   tracking for budget control, progressive masking for training stability.
2. **Level 2 (thin layers)**: Thin layers use **transitive global context** — their
   global K/V come from the shared block's pooled K/V (not their own). Each thin
   block has its own gate, ContextNorm, and threshold.

This gives thin layers awareness of the full sequence through the shared block,
without each thin layer paying O(T²).

## Design Goals

1. **Paper methods**: Shared QKV + LP transforms, ContextNorm, threshold tracking,
   progressive masking. This saves ~14% params on Level 1 vs separate branches.
2. **Two-level LoGo**: Global reaches into shared block, shared pooled reaches into
   thin layers.
3. **Parallelizable**: All thin blocks run in parallel, no routing scatter/gather.
4. **Query-sparsity on Level 1 only**: Global attention computed only for selected
   tokens on Level 1 (where it matters — full T×T). Level 2 uses dense SDPA with
   pooled K/V (P=T/4) — sparsity savings are smaller and complexity is high.
5. **Compatible with CompositionModel**: Same interface as `SplitStageHybrid` —
   returns `(output, lb_loss)` tuple, accepts `(x, mask, doc)`.

## LoGo × 2 Architecture (Paper Methods)

### Level 1: Shared LoGo Block (Paper Methods)

The shared block uses **shared QKV projections** with **lightweight LP transforms**
for the global branch (paper Eq. 4-5), **ContextNorm** on branch outputs (paper Eq. 9),
**threshold tracking** for budget control (paper Eq. 11), and **progressive masking**
during early training.

```
h = RMSNorm(x)  # pre-normalization

# === SHARED QKV PROJECTIONS (paper Eq. 4) ===
# One set of projections for all tokens, used by both branches
Q_L = h W_q          # [B, T, d_model]
K_L = h W_k          # [B, T, d_model]
V_L = h W_v          # [B, T, d_model]

# === LOCAL BRANCH: SWA (all tokens, window W) ===
# RoPE continuous across chunks, same as current _swa_forward
O_L = SWA(Q_L, K_L, V_L)  # [B, T, d_model], window W

# === GLOBAL BRANCH: LP transforms + full context ===
# Lightweight per-head transforms (paper Eq. 5, LP default)
# Q^G_h = Q^L_h A_Qh, K^G_h = K^L_h A_Kh, V^G_h = V^L_h A_Vh
# Each A_Uh is d_head × d_head, initialized as identity
# Total extra params: 3 × num_heads × d_head² = 3 × 8 × 32² = 24,576
Q_G = _lp_transform(Q_L, A_Q)   # [B, T, d_model], per-head LP
K_G = _lp_transform(K_L, A_K)   # [B, T, d_model]
V_G = _lp_transform(V_L, A_V)   # [B, T, d_model]

# === THRESHOLD TRACKING (paper Eq. 7, 11) ===
# Gate predicts global preference per token
p = sigmoid(h w_g)              # [B, T, 1], w_g is [d_model]
# Threshold adapts to maintain target global ratio ρ
# b_th ← b_th + γ · sign(mean(p > b_th) - ρ)
z = (p > b_th).float()          # [B, T, 1], hard routing decision
# Progressive masking: b_th starts negative (all tokens global),
# ramps to 0.5 (gate center) over p_mask_steps epochs

# === QUERY-SPARSE GLOBAL (paper Eq. 8) ===
# Only selected tokens compute global attention
# O^G = SoftmaxAttn_∞(Q^G_I, K^G, V^G)
# I = {t : z_t = 1} — selected query positions
# K_G, V_G stay dense over all tokens (paper: "sparsifies only global queries")
# Global cost: O(|I| · T · d_model) instead of O(T² · d_model)
# At ρ=0.5, this halves the global branch cost
selected_mask = z > 0.5         # [B, T]
if selected_mask.any():
    O_G = FullAttn(Q_G[selected_mask], K_G, V_G)  # [B, |I|, d_model]
    # Scatter back to full sequence (unselected = zeros)
    O_G_full = scatter(O_G, selected_mask, dim=1)  # [B, T, d_model]
else:
    O_G_full = zeros_like(O_L)

# === CONTEXTNORM (paper Eq. 9) ===
# Branch-specific RMSNorm on outputs to prevent gate from compensating
# for branch-wise magnitude mismatch
O_L_norm = ContextNorm_L(O_L)    # head-wise RMSNorm per branch
O_G_norm = ContextNorm_G(O_G_full)

# === FUSION (paper Eq. 10) ===
# Selected tokens: weighted blend of local and global
# Unselected tokens: local only (bypass global)
# Gate value p serves as blend weight
out = torch.where(
    z > 0.5,
    (1 - p) * O_L_norm + p * O_G_norm,  # selected: blend
    O_L_norm,                               # unselected: local only
)

# === RESIDUAL + MLP ===
h_shared = x + out + shared_MLP(h)  # [B, T, d_model]
```

**Parameters per Level 1 block:**
- Shared QKV: 3 × d_model² (instead of 6 × d_model² for separate branches)
- LP transforms: 3 × num_heads × d_head² (instead of 3 × d_model²)
- Shared W_o: 1 × d_model² (instead of 2 × d_model² for separate branches)
- ContextNorm: 2 × d_model (RMSNorm per branch)
- Gate: d_model (w_g vector) + 2 × d_model × (d_model/4) (MLP) = 1.5 × d_model²
- Total attention params: ~3.5 × d_model² + 3 × num_heads × d_head²
- vs our current separate-branch: ~7 × d_model²
- **Savings: ~50% fewer attention params on Level 1**

**Cost:**
- Local SWA: O(T × W × d_model)
- Global: O(|I| × T × d_model) where |I| ≈ ρ × T
- Total: O(T × W × d_model) + O(ρ × T² × d_model)
- At ρ=0.5, this is ~50% of the cost of dense global

### Level 1: K/V Pooling for Transitive Global

After the shared block computes Q_L, K_L, V_L, we pool K/V for Level 2:

```python
h = RMSNorm(x)
K_L = h W_k  # [B, T, d_model]
V_L = h W_v  # [B, T, d_model]

def mean_pool(x, pool_ratio):
    B, T, d = x.shape
    P = (T + pool_ratio - 1) // pool_ratio
    if T % pool_ratio != 0:
        x = F.pad(x, (0, 0, 0, pool_ratio - T % pool_ratio))
    x = x.view(B, P, pool_ratio, d).mean(dim=2)
    return x  # [B, P, d_model]

k_pool = mean_pool(K_L, pool_ratio=4)  # [B, P, d_model], P=T/4
v_pool = mean_pool(V_L, pool_ratio=4)  # [B, P, d_model]
```

Cost: O(T × d_model) — negligible. Gradients flow back through K/V projections.

### Level 2: Thin Blocks with Transitive Global

Each thin block has its own gate, ContextNorm, and threshold. The global K/V come
from the shared block's pooled output (transitive), not from the thin block's own input.

```
x_thin = down_proj(h_shared)  # [B, T, d_thin]

For each thin block i in 0..K-1:
    h = RMSNorm(x_thin)

    # === LOCAL SWA: from thin block's own input ===
    q_i = h W_q_i           # [B, T, d_thin]
    k_i = h W_k_i           # [B, T, d_thin]
    v_i = h W_v_i           # [B, T, d_thin]
    local_i = SWA(q_i, k_i, v_i)  # [B, T, d_thin], window W

    # === TRANSITIVE GLOBAL: Q from thin, K/V from shared pooled ===
    q_global = h W_q_i      # [B, T, d_thin] — same Q as local
    k_global = W_k_pool @ k_pool   # [B, P, d_thin] — projects pooled shared K
    v_global = W_v_pool @ v_pool   # [B, P, d_thin] — projects pooled shared V
    global_i = SDPA(q_global, k_global, v_global)  # [B, T, d_thin]

    # === GATE + THRESHOLD TRACKING (per block) ===
    p_i = sigmoid(h w_g_i)  # [B, T, 1]
    z_i = (p_i > b_th_i).float()  # [B, T, 1]
    # b_th_i ← b_th_i + γ · sign(mean(z_i) - ρ)

    # === CONTEXTNORM (per block) ===
    local_i_norm = ContextNorm_L_i(local_i)
    global_i_norm = ContextNorm_G_i(global_i)

    # === FUSION ===
    out_i = torch.where(
        z_i > 0.5,
        (1 - p_i) * local_i_norm + p_i * global_i_norm,
        local_i_norm,
    )

    # === MLP + RESIDUAL ===
    mlp_i = GLU_i(RMSNorm(x_thin + out_i))
    h_i = x_thin + out_i + mlp_i  # [B, T, d_thin]

# === COMBINE ===
combined = mean(h_0, ..., h_{K-1})  # [B, T, d_thin]
output = up_proj(combined)  # [B, T, d_model]
return x + output
```

**Parameters per thin block:**
- QKV projections: 3 × d_thin²
- Transitive global: W_k_pool + W_v_pool at d_model × d_thin each = 2 × d_model × d_thin
- Shared W_o: 1 × d_thin²
- ContextNorm: 2 × d_thin
- Gate: d_thin + 2 × d_thin × (d_thin/4) = 1.5 × d_thin²
- MLP (GLU): 3 × d_thin × d_ff
- Total per block: ~5.5 × d_thin² + 2 × d_model × d_thin + 3 × d_thin × d_ff

### Full Per-Layer Forward Pass

```
Stage 1: Shared LoGo (Level 1, paper methods)
    h = RMSNorm(x)
    Q_L, K_L, V_L = h W_q, h W_k, h W_v                     # shared projections
    Q_G = LP(Q_L, A_Q), K_G = LP(K_L, A_K), V_G = LP(V_L, A_V)  # per-head LP
    O_L = SWA(Q_L, K_L, V_L)                                  # all tokens, window W
    p = sigmoid(h w_g)                                        # gate
    z = (p > b_th).float()                                    # hard routing
    O_G = SparseGlobalAttn(Q_G[z], K_G, V_G)                  # selected only
    O_L_n = ContextNorm_L(O_L), O_G_n = ContextNorm_G(O_G)
    attn = where(z > 0.5, (1-p)*O_L_n + p*O_G_n, O_L_n)      # fusion
    h_shared = x + attn + shared_MLP(h)                       # [B, T, d_model]

Stage 2: Pool shared K/V for transitive global
    k_pool = mean_pool(K_L, pool_ratio=4)                     # [B, P, d_model]
    v_pool = mean_pool(V_L, pool_ratio=4)                     # [B, P, d_model]

Stage 3: Down-project
    x_thin = down_proj(h_shared)                              # [B, T, d_thin]

Stage 4: Thin blocks with transitive LoGo (Level 2)
    For each thin block i:
        h = RMSNorm(x_thin)
        local_i = SWA(h W_q_i, h W_k_i, h W_v_i)             # own SWA
        global_i = SDPA(h W_q_i, W_k_pool @ k_pool, W_v_pool @ v_pool)
        p_i = sigmoid(h w_g_i)
        z_i = (p_i > b_th_i).float()
        local_i_n = ContextNorm_L_i(local_i)
        global_i_n = ContextNorm_G_i(global_i)
        out_i = where(z_i > 0.5, (1-p_i)*local_i_n + p_i*global_i_n, local_i_n)
        mlp_i = GLU_i(RMSNorm(x_thin + out_i))
        h_i = x_thin + out_i + mlp_i

Stage 5: Combine and up-project
    combined = mean(h_0, ..., h_{K-1})
    output = up_proj(combined)
    return x + output
```

## Component Details

### Level 1: Shared LoGo Block (Paper Methods)

- **Type**: Modified `LoGoAttention` with paper methods
- **Changes from current `logo_attention.py`**:
  1. **Shared QKV** instead of separate local/global projections
  2. **LP transforms** (per-head d_head × d_head matrices) for global QKV
  3. **Shared W_o** instead of separate local_wo/global_wo
  4. **ContextNorm** — branch-specific RMSNorm on O^L and O^G outputs
  5. **Threshold tracking** — b_th per layer, updated via sign gradient each step
  6. **Progressive masking** — b_th starts negative, ramps to 0.5 over p_mask_steps
  7. **Query-sparsity** — global attention computed only for selected tokens
- **Parameters**:
  - Shared QKV: 3 × d_model²
  - LP transforms: 3 × num_heads × d_head² (initialized as identity)
  - Shared W_o: 1 × d_model²
  - ContextNorm: 2 × d_model (RMSNorm per branch)
  - Gate: w_g (d_model) + MLP (d_model → d_model/4 → 1)
  - GLU MLP: gate, up, down at d_model × d_ff
- **Input**: x [B, T, d_model]
- **Output**: h_shared [B, T, d_model]
- **Cost**: O(T × W × d_model) + O(ρ × T² × d_model)
- **Note**: This replaces the current separate-branch `LoGoAttention`

### Level 1: K/V Pooling for Transitive Global

- **Purpose**: Extract pooled K/V from shared block for Level 2 thin layers
- **Implementation**:
  ```python
  h = RMSNorm(x)
  k_shared = W_k_shared(h)  # [B, T, d_model]
  v_shared = W_v_shared(h)  # [B, T, d_model]
  k_pool = mean_pool(k_shared, pool_ratio)  # [B, P, d_model]
  v_pool = mean_pool(v_shared, pool_ratio)  # [B, P, d_model]
  ```
- **Cost**: O(T × d_model) — negligible
- **Gradient flow**: mean_pool is differentiable, gradients flow back through K/V projections

### Pooling / Interpolation

- **Pooling**: Block-mean over consecutive token groups
- **Implementation**:
  ```python
  def mean_pool(x, pool_ratio):
      B, T, d = x.shape
      P = (T + pool_ratio - 1) // pool_ratio
      if T % pool_ratio != 0:
          x = F.pad(x, (0, 0, 0, pool_ratio - T % pool_ratio))
      x = x.view(B, P, pool_ratio, d).mean(dim=2)
      return x
  ```
- **Cost**: O(T) — negligible

### Thin SWA Block (Level 2 Local)

- **Type**: `ThinSWA(d_model=d_thin, window=W)`
- **Parameters per block**:
  - RMSNorm × 2
  - Attention: wq, wk, wo at d_thin width (shared, like paper)
  - Window W (from config, default 128)
- **Input**: x_thin [B, T, d_thin]
- **Output**: h_local [B, T, d_thin] = x_thin + SWA(x_thin)
- **Cost per block**: O(T × W × d_thin)
- **K blocks run in parallel**: Total O(K × T × W × d_thin)

### Transitive Global Attention (Level 2)

- **Purpose**: Inject shared block's pooled K/V into thin layers
- **Queries**: From thin layer's own normalized input (full resolution T)
- **Keys/Values**: From shared block's pooled K/V (compressed P = T/4)
- **Structure per block**:
  ```
  W_q_i: [d_thin → d_thin]           # thin layer's own Q (shared with local)
  W_k_pool: [d_model → d_thin]       # projects pooled shared K to thin
  W_v_pool: [d_model → d_thin]       # projects pooled shared V to thin
  W_o_i: [d_thin → d_thin]           # output projection (shared)
  gate_i: w_g_i (d_thin) + MLP       # per-block gate
  ContextNorm_L_i, ContextNorm_G_i    # per-block branch-specific RMSNorm
  ```
- **Forward**:
  ```python
  q = W_q_i(norm(x_thin))              # [B, T, d_thin]
  k = W_k_pool @ k_pool                # [B, P, d_thin]
  v = W_v_pool @ v_pool                # [B, P, d_thin]
  attn_global = SDPA(q, k, v)          # [B, T, d_thin]
  out_global = W_o_i(attn_global)      # [B, T, d_thin]
  ```
- **Cost per block**: O(T × P × d_thin)
- **Total for K blocks**: O(K × T × P × d_thin)
- **With T=32768, P=8192, d_thin=128, K=4**: 4 × 32768 × 8192 × 128 = 136T ops
- **No query sparsity on Level 2**: P is already compressed to T/4, sparsity savings
  are smaller. The implementation complexity (packing selected queries, scattering
  results) is high for modest benefit.

### MLP (GLU)

- **Same as current ThinBlock**: gate, up, down projections
- **Per block**: O(T × d_thin × d_ff)
- **Total for K blocks**: O(K × T × d_thin × d_ff)

### Router (Optional — for load balancing only)

- **Same as current**: nn.Linear(d_model → K)
- **Purpose**: Compute load balancing loss, not routing decisions
- **All K blocks still run** — router weights are for loss only
- **Combine method**: Simple average (or weighted by router if desired)

## Parameter Count

### Per HybridGlobalMoL Layer (Paper Methods, LoGo × 2)

| Component | Parameters |
|-----------|-----------|
| Level 1 Shared LoGo (paper) | 3×d_model² + 3×H×d_h² + 1×d_model² + 2×d_model + 1.5×d_model² |
| Shared W_o | 1×d_model² (included above) |
| K/V Pooling (shared) | 0 (no params, just mean_pool) |
| down_proj | d_model × d_thin |
| 4 × ThinSWA | 4 × (3×d_thin² + 2×d_thin) |
| 4 × Transitive global | 4 × (d_thin² + 2×d_model×d_thin) |
| 4 × Gate | 4 × (d_thin + 1.5×d_thin²) |
| 4 × ContextNorm | 4 × 2×d_thin |
| 4 × MLP | 4 × 3×d_thin×d_ff |
| up_proj | d_thin × d_model |
| Router | d_model × K |

### Comparison: SplitStageHybrid vs HybridGlobalMoL (per layer)

**SplitStageHybrid** (current, d_model=256, d_thin=128, K=4, d_ff=512):
- Shared SWA: 2×256 + 4×256² + 3×256×512 = 512 + 262,144 + 393,216 = 655,872
- 4 × ThinDeltaNet: 4 × (2×128 + 4×128² + 3×128×512) = 4 × (256 + 65,536 + 196,608) = 1,079,552
- down/up + router: 2×256×128 + 256×4 = 65,536 + 1,024 = 66,560
- **Total: 1,801,984**

**HybridGlobalMoL (Paper Methods, LoGo × 2)**:
- Level 1 Shared LoGo: 3×256² + 3×8×32² + 256² + 2×256 + 1.5×256²
  = 196,608 + 7,680 + 65,536 + 512 + 98,304 = 368,640
- Shared W_o: already counted above (1×d_model² = 65,536 included in 3×d_model²)
- 4 × ThinSWA: 4 × (3×128² + 2×128) = 4 × (49,152 + 256) = 197,696
- 4 × Transitive global: 4 × (128² + 2×256×128) = 4 × (16,384 + 65,536) = 327,680
- 4 × Gate: 4 × (128 + 1.5×128²) = 4 × (128 + 24,576) = 98,816
- 4 × ContextNorm: 4 × 2×128 = 1,024
- 4 × MLP: 4 × 3×128×512 = 4 × 196,608 = 786,432
- down/up + router: 66,560 (same)
- **Total: 2,212,608**

**Difference**: +410,624 params per layer (+22.8%)
**For 3 layers**: +1,231,872 params total
**For model with 2.1M params**: +58.7% parameter increase

**Key savings from paper methods on Level 1**:
- Separate branches (old spec): 918,530 params
- Paper methods (shared QKV + LP + shared W_o): 368,640 params
- **Savings: 549,890 params on Level 1 alone** (60% reduction)

### Revised Recommendation

Given CPU constraints and the paper methods:

1. **SplitStageHybrid (current)** — DeltaNet thin blocks, shared SWA. ~2.3T ops.
   - Fastest tok/s
   - No global context in thin blocks
   - Best for throughput

2. **HybridGlobalMoL (Paper Methods, transitive global, no query sparsity)** —
   Shared LoGo with paper methods, thin blocks with transitive global. ~149T ops.
   - Paper methods save 60% params on Level 1
   - 64× slower than current
   - +22.8% more params (vs +31.2% with separate branches)
   - **Best quality with paper methods**

3. **HybridGlobalMoL (Paper Methods, pooled bias only)** — Shared LoGo with paper
   methods, thin blocks with pooled bias injection only (no transitive global). ~10T ops.
   - Paper methods on shared block
   - 4.3× slower than current
   - +11.2% more params (vs +31.2% with separate branches)
   - **Best quality/speed tradeoff for CPU**

## Files to Create/Modify

### New file: `tinylab/model/hybrid_global_mol.py`
- `HybridGlobalMoL` class (replaces `SplitStageHybrid`)
- `mean_pool()` utility
- `ContextNorm` — branch-specific RMSNorm wrapper
- `ThresholdTracker` — per-layer threshold tracking (paper Eq. 11)
- `ProgressiveMask` — b_th schedule during training

### Modified file: `tinylab/model/logo_attention.py`
- **Shared QKV**: Replace separate local/global W_q/W_k/W_v with single set
- **LP transforms**: Add per-head A_Q, A_K, A_V matrices (d_head × d_head)
- **Shared W_o**: Replace separate local_wo/global_wo with single W_o
- **ContextNorm**: Add branch-specific RMSNorm on attention outputs
- **Threshold tracking**: Add b_th per layer, sign gradient update
- **Progressive masking**: Add b_th schedule (negative → 0.5 over p_mask_steps)
- **Query-sparsity**: Implement sparse global attention (select tokens, scatter back)
- Keep existing `_swa_forward` and `_apply_rope` (unchanged)

### Modified file: `tinylab/model/composition_model.py`
- Import `HybridGlobalMoL` instead of `SplitStageHybrid`
- Add `mol_pool_ratio` config parameter (default 4)
- Add `mol_arch` config: "hybrid" (current) or "global" (new)
- Add `mol_global_ratio` config (target ρ for threshold tracking, default 0.5)
- Add `mol_p_mask_steps` config (progressive masking duration, default 1000)

### Modified file: `tinylab/train/models.py`
- Pass `mol_arch`, `mol_pool_ratio`, `mol_global_ratio`, `mol_p_mask_steps`
  to `CompositionModel`

## Configuration

```yaml
model:
  type: composition
  mol_enabled: true
  mol_arch: global           # "hybrid" (current) or "global" (new)
  mol_d_thin: 128
  mol_n_blocks: 4
  mol_k_active: 4            # all blocks active (no routing)
  mol_d_ff: 512
  mol_pool_ratio: 4          # pool ratio for shared context
  mol_global_ratio: 0.5      # target global ratio ρ for threshold tracking
  mol_p_mask_steps: 1000     # progressive masking duration (steps)
  logo: false                # not needed with global MoL
  logo_pool_ratio: 4
```

## Implementation Order

1. **Modify `logo_attention.py`**: Shared QKV + LP transforms + ContextNorm +
   threshold tracking + progressive masking + query-sparsity
2. **Create `hybrid_global_mol.py`**: HybridGlobalMoL class with transitive global
3. **Modify `composition_model.py`**: Wire in new HybridGlobalMoL
4. **Modify `models.py`**: Pass new config params
5. **Add tests**: Verify forward pass, param count, threshold tracking
