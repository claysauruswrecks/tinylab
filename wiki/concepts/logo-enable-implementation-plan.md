---
title: LoGo Enable — Implementation Plan (Steps 1-3)
state: draft
created: 2026-12-13
updated: 2026-12-13
tags: [lo-go, implementation, plan, ssm, attention, throughput]
type: concept
---
# LoGo Enable — Implementation Plan

## Goal

Implement Steps 1-3 from `logo-enable-minimal-impact.md` to enable LoGo local attention with learnable blending and context normalization, while retaining Mamba-3/SSD core and keeping throughput overhead <10%.

## Current State

All 5 blocks share one `_global_ssd` via `logo_shared_ssd`. Block 0 uses `logo_mode="full"`, Blocks 1-4 use `logo_mode="local"`.

### Forward Path (Block 0, `logo_mode="full"`)

```
h = x (pre-norm, caller does RMSNorm)
global_out, global_final_state = ssd_global(h)          # [B,T,d]

if logo_local_mode == "ssd":
    local_out = _local_ssd(h, global_final_state)       # [B,T,d] — tied weights, double in_proj
else:
    local_out = _swa_forward(x, mask, h)                # [B,T,d] — SWA local

# KV augmentation (disabled: logo_kv_aug=False)
# ContextNorm (disabled: logo_ctx_norm=False)
# Hymba blending (disabled: logo_hymba=False)

# Gate blending (disabled: logo_gate=False)
out = 0.5 * global_out + 0.5 * local_out                # hardcoded 50/50
return x + out                                           # residual
```

### Critical Issue: Double Projection

When `logo_local_mode == "ssd"`, both `ssd_global` and `_local_ssd` call the **same `in_proj`** (tied weights), but **compute it twice** — once for each branch. This means:
- `in_proj` is called twice per forward pass
- Q/K/V tensors are materialized twice
- This is **not** SSD-only; it is two full SSD passes

### Dead Params (42.5% of Block 0)

| Component | Params | Status |
|-----------|--------|--------|
| LoGo local heads (SWA) | 131,072 | `_swa_forward()` never called |
| Gate MLP | 192,769 | `logo_gate=False` |
| Context Norms | 16 | `logo_ctx_norm=False` |
| Hymba Blend Betas | 1,024 | `logo_hymba=False` |
| KV Aug | 131,072 | `logo_kv_aug=False` |
| SSD B_norm/C_norm | 192 | Frozen state params |

---

## Step 1: Enable Local Attention with Shared QKV Projections

### Problem

Current `logo_local_mode == "ssd"` runs two full SSD passes with tied `in_proj` but **double computation**. This wastes ~100% compute on the local branch.

### Solution

Add a new `logo_local_mode` option `"swa"` that uses the existing `_swa_forward()` method (which has its own `local_wq/local_wk/local_wv/local_wo` projections). This gives:
- **True SWA local attention** with a small window (256 tokens)
- **Independent projections** for the local branch (no double SSD)
- **Minimal overhead**: SWA local adds ~4.3B FLOPs vs 118.5B SSD = **3.6% overhead**

### Changes

#### File: `tinylab/model/logo_attention.py`

**1.1** Add `enable_logo_local_attention` config flag to `__init__` (default `True` for Block 0, `False` for looped blocks):

```python
# After line 149 (after logo_kv_aug = False)
self.enable_logo_local_attention = getattr(c, "enable_logo_local_attention", True) if c is not None else True

# After line 188 (after KV aug projections)
if self.logo_mode == "full" and self.enable_logo_local_attention:
    # SWA-style local attention: independent projections
    self.local_wq = nn.Linear(d_model, q_heads * d_head, bias=False)
    self.local_wk = nn.Linear(d_model, kv_heads * d_head, bias=False)
    self.local_wv = nn.Linear(d_model, kv_heads * d_head, bias=False)
    self.local_wo = nn.Linear(q_heads * d_head, d_model, bias=False)
```

**1.2** Modify `forward()` to support `logo_local_mode == "swa"` with independent projections:

```python
# In forward(), replace lines 751-776 with:
if self.logo_local_mode == "swa" and self.enable_logo_local_attention:
    # SWA local branch with independent projections
    local_swa_out = self._swa_forward(x, mask, h)
    local_out = local_swa_out
elif self.logo_local_mode == "ssd":
    # SSD local branch (tied weights, double compute — keep for compat)
    local_ssd_out = self._ssd_local_forward(h, global_final_state)
    local_out = local_ssd_out
else:
    # Fallback: SSD local only
    local_out = self._ssd_local_forward(h, global_final_state)
```

#### File: `tinylab/config.py`

**1.3** Add `enable_logo_local_attention` field to `ModelConfig` (around line 153):

```python
enable_logo_local_attention: bool = True  # Enable SWA local branch on Block 0
```

#### File: `tinylab/train/models.py`

**1.4** Wire `enable_logo_local_attention` from config (around line 293):

```python
logo_local_mode = str(kwargs.get("logo_local_mode", "swa"))
enable_logo_local = kwargs.get("enable_logo_local_attention", True)
```

### Compute Budget (Step 1)

| Component | FLOPs | % of Total |
|-----------|-------|------------|
| SSD global | 118.45B | 96.4% |
| SWA local (w=256) | 4.29B | 3.6% |
| **Total** | **122.74B** | **100%** |

**Net overhead: ~3.6%** — well within target.

---

## Step 2: Enable Learnable Gate MLP

### Problem

Current code uses hardcoded `0.5 * global + 0.5 * local` blend. No learnable weighting between branches.

### Solution

Wire the existing `_logo_gate_mlp` (already in `__init__` for `logo_mode == "full"`) to replace the hardcoded blend.

### Changes

#### File: `tinylab/model/logo_attention.py`

**2.1** Add `enable_logo_gate` config flag:

```python
# After line 149
self.enable_logo_gate = getattr(c, "enable_logo_gate", False) if c is not None else False
```

**2.2** Modify forward() to use gate when enabled (around line 831-836):

```python
# Replace lines 831-836:
if self.enable_logo_gate and self.logo_gate:
    gate_val = torch.sigmoid(self._logo_gate_mlp(h))  # [B, T, 1]
    out = (1.0 - gate_val) * local_scaled + gate_val * global_scaled
else:
    out = 0.5 * global_scaled + 0.5 * local_scaled
```

**2.3** Initialize gate MLP bias to favor global (SSD) branch by default:

```python
# Line 163: Change from 0.5 to 0.3 (sigmoid(0.3) ~ 0.57, favoring global)
self._logo_gate_mlp[-1].bias.fill_(0.3)
```

### Compute Budget (Step 2)

| Component | FLOPs | % of Total |
|-----------|-------|------------|
| Step 1 total | 122.74B | 99.9% |
| Gate MLP (LayerNorm + 2x Linear) | ~0.02B | <0.1% |
| **Total** | **122.76B** | **100%** |

**Net overhead: ~0.02%** — negligible.

---

## Step 3: Enable ContextNorm

### Problem

No per-head normalization on branch outputs. ContextNorm stabilizes training by normalizing each head's output magnitude independently.

### Solution

Wire the existing `_logo_ctx_norm_local` and `_logo_ctx_norm_global` parameters (already in `__init__` for `logo_mode == "full"`) to apply head-wise RMSNorm.

### Changes

#### File: `tinylab/model/logo_attention.py`

**3.1** Add `enable_logo_ctx_norm` config flag:

```python
# After line 149
self.enable_logo_ctx_norm = getattr(c, "enable_logo_ctx_norm", False) if c is not None else False
```

**3.2** Modify forward() to apply ContextNorm (around line 778-804):

```python
# Replace lines 778-804:
if self.enable_logo_ctx_norm and self.logo_ctx_norm:
    # ContextNorm: head-wise RMSNorm per branch (paper Eq. 9)
    B, T, _ = local_out.shape
    n_heads = self.q_heads
    d_head = self.d_head
    head_dim = n_heads * d_head

    if self.d_model == head_dim:
        local_normed = local_out.view(B, T, n_heads, d_head)
        global_normed = global_out.view(B, T, n_heads, d_head)

        local_rms = local_normed.pow(2).mean(-1, keepdim=True).add(self._logo_ctx_norm_eps).rsqrt()
        local_normed = local_normed * local_rms * self._logo_ctx_norm_local[None, None, :, None]

        global_rms = global_normed.pow(2).mean(-1, keepdim=True).add(self._logo_ctx_norm_eps).rsqrt()
        global_normed = global_normed * global_rms * self._logo_ctx_norm_global[None, None, :, None]

        local_out = local_normed.view(B, T, head_dim)
        global_out = global_normed.view(B, T, head_dim)
    else:
        local_mean_gain = self._logo_ctx_norm_local.mean()
        global_mean_gain = self._logo_ctx_norm_global.mean()
        local_rms = local_out.pow(2).mean(-1, keepdim=True).add(self._logo_ctx_norm_eps).rsqrt()
        local_out = local_out * local_rms * local_mean_gain
        global_rms = global_out.pow(2).mean(-1, keepdim=True).add(self._logo_ctx_norm_eps).rsqrt()
        global_out = global_out * global_rms * global_mean_gain
```

### Compute Budget (Step 3)

| Component | FLOPs | % of Total |
|-----------|-------|------------|
| Step 1+2 total | 122.76B | 99.9% |
| ContextNorm (2x RMSNorm) | ~0.01B | <0.1% |
| **Total** | **122.77B** | **100%** |

**Net overhead: ~0.01%** — negligible.

---

## Combined Compute Budget (Steps 1-3)

| Component | FLOPs | % of Total |
|-----------|-------|------------|
| SSD global | 118.45B | 96.5% |
| SWA local (w=256) | 4.29B | 3.5% |
| Gate MLP | ~0.02B | <0.1% |
| ContextNorm | ~0.01B | <0.1% |
| **Total** | **122.77B** | **100%** |

**Net overhead vs. SSD-only: ~3.7%** — well within the <10% target.

**Expected throughput impact: ~4-6% slower** (slightly more than FLOPs due to SDPA kernel launch for local branch).

---

## Gradient Flow Impact

After enabling, Block 0 dead params will receive gradients:
- SWA local heads (4 params, 131,072 total): will get gradients via `_swa_forward()`
- Gate MLP (3 params, 192,769 total): will get gradients via gate blending
- ContextNorm (2 params, 16 total): will get gradients via RMSNorm

This restores ~35% of previously dead parameters on Block 0 to active training.

---

## Files to Modify

| File | Changes |
|------|---------|
| `tinylab/model/logo_attention.py` | Add config flags, modify forward() for SWA local, gate, ContextNorm |
| `tinylab/config.py` | Add `enable_logo_local_attention`, `enable_logo_gate`, `enable_logo_ctx_norm` fields |
| `tinylab/train/models.py` | Wire new config flags to `LoGoAttention` |
| `experiments/*.yaml` | Set flags in config for experiments |

---

## Risks & Mitigations

1. **Double projection with SSD local mode**: If `logo_local_mode == "ssd"` is kept, both branches call `in_proj` twice. Mitigation: prefer `logo_local_mode == "swa"` for Step 1.
2. **SDPA kernel fragmentation**: SSD uses chunkwise scan, SWA uses SDPA. May cause kernel launch overhead. Mitigation: batch operations where possible.
3. **Memory bandwidth**: SWA local reads QKV independently from SSD global. Mitigation: at d_model=256, memory bandwidth is not the bottleneck.
4. **Gradient conflict**: SWA and SSD may compete for gradient signal. Mitigation: gate MLP learns to weight each branch.

---

## Implementation Order

1. **Step 1** — Add SWA local branch with independent projections (most compute impact)
2. **Step 2** — Wire gate MLP for learnable blending (negligible compute)
3. **Step 3** — Wire ContextNorm for per-head normalization (negligible compute)

Each step should be tested independently before proceeding to the next.

---

## Testing Plan

1. **Unit test**: Verify forward pass with `logo_local_mode == "swa"` produces correct output shape.
2. **Gradient test**: Verify SWA local heads receive non-zero gradients.
3. **Throughput test**: Benchmark tok/s with SSD-only vs. SSD+SWA local.
4. **Training test**: Run 100 steps and verify loss decreases, no NaN.
5. **Checkpoint test**: Load existing checkpoint, verify 0 missing/unexpected keys.
