# V2: Linear Attention Everywhere

## Goal
Replace all attention (SWA + LinAttn) in V0 with a single simple O(T) linear attention variant, keeping V0's Block + Model architecture intact. Target: >1500 tok/s.

## Background

V0 baseline: 1194 tok/s (123s, 7.49M params) — layers: ["lin", "swa", "swa", "lin", "swa", "lin"]
V1 baseline: 263 tok/s (561s, 5.13M params) — 4.5x SLOWER

V0's existing `LinearAttention` (from `lin_attn.py`) is already O(T) and fast. The bottleneck is V0's 3 `SlidingWindowAttention` layers — each does an SDPA call with a [W, 2W] chunked mask, creating quadratic intermediates during backward.

**Key insight**: V0 already has O(T) linear attention that works. V2 replaces SWA with a simpler O(T) linear attention (no chunks, no state management) so ALL 6 layers are the same simple linear attention. This eliminates the SDPA backward bottleneck.

## Architecture

### Core linear attention function (`tinylab/model/linear_attention.py`)

Simple O(T) gated linear attention using the same recurrence as V0's `lin_attn.py`:

```
S_t = a_t * S_{t-1} + k_t^T * v_t
o_t = q_t * S_t
```

Where:
- a_t = log_sigmoid(wg(x_t)) — per-head decay, clipped to <= 0
- k_t = w_k(x_t), v_t = w_v(x_t) — projections to d_state dims
- q_t = w_q(x_t) — projections to d_state dims
- S_t accumulates: S_t = a_t * S_{t-1} + k_t^T @ v_t (shape [h, ds, ds])
- output = q_t @ S_t (shape [h, ds])

Key difference from V0's lin_attn.py:
- No chunks — just the simple per-token recurrence, fully parallel via cumsum
- No cross-chunk scan — just one accumulate over the sequence
- Returns only output (no state for continuation), simpler backward

Implementation (fully parallel, no Python loop):
```python
def linear_attention(q, k, v, a):
    """
    Args:
        q: [B, h, T, ds]
        k: [B, h, T, ds]
        v: [B, h, T, ds]
        a: [B, h, T] — decay log (<=0, from log_sigmoid)
    Returns:
        output: [B, h, T, ds]
    """
    B, h, T, ds = q.shape
    dev = q.device
    
    # Per-position state: k^T @ v for each position
    # k_t^T: [B, h, ds, 1] @ v_t: [B, h, 1, ds] -> [B, h, ds, ds]
    # But we accumulate: S_t = a_t * S_{t-1} + k_t^T @ v_t
    # 
    # Equivalent via parallel scan:
    # S_t = sum_{j<=t} exp(sum_{i=j+1}^{t} a_i) * k_j^T @ v_j
    
    # Compute cumulative decay: cumsum(a) gives L[t] = sum_{i=0}^{t} a_i
    L = a.cumsum(-1)  # [B, h, T]
    
    # For each position t, the weight for position j (j <= t) is exp(L[t] - L[j]) * a_t_factor
    # Actually: S_t = sum_j exp(L[t] - L[j] + a[t]) * k_j^T v_j  (with proper causality)
    # 
    # Simpler: factor out exp(L[t]), compute prefix sums
    # S_t = exp(L[t]) * sum_{j<=t} exp(-L[j]) * k_j^T @ v_j
    # Let P_j = exp(-L[j]) * k_j^T @ v_j, then prefix_sum(P) = sum_{j<=t} P_j
    # S_t = exp(L[t]) * prefix_sum(P)_t
    
    ek = torch.exp(-L).unsqueeze(-1).unsqueeze(-1)  # [B, h, T, 1, 1]
    kv = (k.unsqueeze(-1) * v.unsqueeze(-2)).to(torch.float32)  # [B, h, T, ds, ds]
    weighted_kv = ek * kv  # [B, h, T, ds, ds]
    
    # Prefix sum over T axis
    prefix = torch.cumsum(weighted_kv, dim=-3)  # [B, h, T, ds, ds]
    
    # S_t = exp(L[t]) * prefix[t]
    exp_L = torch.exp(L).unsqueeze(-1).unsqueeze(-1)  # [B, h, T, 1, 1]
    S = exp_L * prefix  # [B, h, T, ds, ds]
    
    # Output: o_t = q_t @ S_t
    output = (q.unsqueeze(-1) @ S).squeeze(-1)  # [B, h, T, ds]
    
    return output
```

**Wait — this is O(T * ds²) for the prefix sum but ds=32 so it's fast. The backward is O(T * ds²) not O(T² * ds²). On seq=16384 with ds=32: 16384 * 32² = 16M FLOPs vs softmax attention's 16384² * 32 = 8.6B FLOPs.**

### LinearAttentionBlock (replaces both Swa and LinearAttention)

Follows V0's Block pattern exactly:

```python
class LinearAttentionBlock(nn.Module):
    """Single linear attention block — replaces both Swa and LinAttn from V0."""
    
    def __init__(self, c: ModelConfig) -> None:
        super().__init__()
        h, ds = c.q_heads, c.d_state
        self.n1 = RMSNorm(c.d_model, c.rms_eps)  # pre-attention norm
        self.n2 = RMSNorm(c.d_model, c.rms_eps)  # pre-MLP norm
        
        # Linear attention: projections to d_state (not d_head!)
        self.wq = nn.Linear(c.d_model, h * ds, bias=False)
        self.wk = nn.Linear(c.d_model, h * ds, bias=False)
        self.wv = nn.Linear(c.d_model, h * ds, bias=False)
        self.wg = nn.Linear(c.d_model, h, bias=False)
        self.wo = nn.Linear(h * ds, c.d_model, bias=False)
        
        # Output normalization (V0's LinAttn had this — raw output ran 8-15x larger)
        self.no_weight = nn.Parameter(torch.ones(ds))
        
        # Dense MLP (same as V0: GLU with gate, up, down)
        self.g = nn.Linear(c.d_model, c.d_ff, bias=False)
        self.u = nn.Linear(c.d_model, c.d_ff, bias=False)
        self.d = nn.Linear(c.d_ff, c.d_model, bias=False)
    
    def forward(self, x, mask, doc=None, aux=None):
        """Follows V0 Block.forward interface exactly."""
        # Pre-normalization
        h = self.n1(x)
        
        # Linear attention
        q = self.wq(h).view(B, T, h, ds).transpose(1, 2)  # [B, h, T, ds]
        k = self.wk(h).view(B, T, h, ds).transpose(1, 2)
        v = self.wv(h).view(B, T, h, ds).transpose(1, 2)
        a = log_sigmoid(self.wg(h)).view(B, T, h).transpose(1, 2)  # [B, h, T]
        
        # Apply RoPE to Q and K
        pos = torch.arange(T, device=dev)
        if c.rope_window is not None:
            pos = pos % c.rope_window
        q = rope(q, pos, c.rope_base)
        k = rope(k, pos, c.rope_base)
        
        # Core linear attention
        attn_out = linear_attention(q, k, v, a)  # [B, h, T, ds]
        
        # Output projection
        attn_out = attn_out.permute(0, 2, 1, 3)  # [B, T, h, ds]
        attn_out = _acc(attn_out)
        attn_out = attn_out * torch.rsqrt(attn_out.pow(2).mean(-1, keepdim=True) + c.rms_eps)
        attn_out = (attn_out * _acc(self.no_weight)).reshape(B, T, h * ds)
        x = x + self.wo(attn_out.to(x.dtype))
        
        # Pre-MLP normalization
        h2 = self.n2(x)
        
        # GLU-MLP
        return x + self.d(F.silu(self.g(h2)) * self.u(h2))
```

### V2Config (replaces ModelConfig for V2)

Same as V0 but with all "lin" layers:
```python
layer_types = ("lin", "lin", "lin", "lin", "lin", "lin")
```

### V2Model

Just V0's Model with V2Config — no changes needed to core.py! The Block class in core.py checks `kind` to select the mixer. If we make all blocks use the same `LinearAttentionBlock`, the training loop doesn't need changes.

## Implementation Steps

### Phase 1: Linear Attention Core
- Create `tinylab/model/linear_attention.py` with `linear_attention()` function
- Port `log_sigmoid` and `_acc` from V0's lin_attn.py
- Add RoPE integration via imported `rope` function
- Unit test: verify forward output shape and that backward produces gradients
- Verify: `python -c "from tinylab.model.linear_attention import linear_attention; ..."` passes

### Phase 2: LinearAttentionBlock
- Modify `tinylab/model/core.py`: add `LinearAttentionBlock` class alongside existing `Block`
- Follow V0's Block.forward interface exactly (same signature, same return)
- Reuse V0's RMSNorm, Dense MLP (g, u, d) patterns
- Test: instantiate V2 model with all "lin" layers, forward + backward on seq=512

### Phase 3: Training Integration
- Modify `m2r/train.py`: add `--model v2` flag
- Wire V2Model creation (use same Model class, but with V2Config)
- Benchmark against V0 and V1 baselines
- Compare loss convergence and throughput

### Phase 4: Validation
- Run 10-step training, verify loss decreases
- Compare throughput to V0 (target: >1200 tok/s)
- Document results in wiki

## Success Criteria

- Throughput > 1200 tok/s (approaching or exceeding V0)
- Loss converges (decreases over training steps)
- No OOM at seq=16384
- Single attention type for all 6 layers (code simplicity)

## Files to Create/Modify

**Create:**
- `tinylab/model/linear_attention.py` — core linear attention function + log_sigmoid

**Modify:**
- `tinylab/model/core.py` — add `LinearAttentionBlock` class; update `Block.mixer` selection for "lin_v2" kind
- `m2r/train.py` — add `--model v2` flag, wire V2Config into model builder
- `m2r/config.py` — optionally add V2 config helper

## Design Decisions

1. **Keep V0's Block + Model architecture**: No new model class. V0's existing Model class works with any mixer that follows the `(x, mask, doc)` → `(output, state)` or `(output,)` interface. We add a "lin_v2" mixer kind to Block.

2. **Use d_state not d_head for projections**: V0's LinearAttention already uses d_state=32 which is smaller than d_head=32. For V2, d_state is the right choice — it reduces projection size and intermediate computation.

3. **No chunks, no state**: V0's LinearAttention has chunk-based parallelization and state management for continuation. V2 skips both — the sequence is short enough for simple cumsum, and training doesn't need state continuation.

4. **RoPE on Q/K**: Same as V0 — position encoding applied to Q and K before the linear attention computation.

5. **Same MLP as V0**: Dense GLU-MLP (g, u, d). No BottleneckFFN — that's a V1 concept that doesn't exist in V0.

## Risk Assessment

**High risk:** The simple prefix-sum linear attention may not converge (no gating per-position beyond the decay a_t).
- Mitigation: Use log_sigmoid gating on per-head basis (same as V0's LinAttn)
- Fallback: Add position-dependent scaling to the decay

**Medium risk:** Without chunks, the cumsum may overflow for long sequences.
- Mitigation: Clamp decay values, use float32 accumulation
- Fallback: Add periodic normalization

**Low risk:** Code integration issues with V0's training loop.
- Mitigation: Follow V0's Block interface exactly
- The Model class and loss functions don't need changes
