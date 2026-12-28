---
title: LoGo Enable — Minimal Impact Plan
state: draft
created: 2026-12-13
updated: 2026-12-13
tags: [lo-go, ssm, attention, throughput, optimization, mamba-3, ssa]
type: concept
---
# LoGo Enable — Minimal Impact Plan

## Goal

Enable LoGo features (local attention heads, blending) while retaining Mamba-3/SSD-only core. Target: <10% throughput overhead.

## Current State

All 5 blocks share one `_global_ssd` instance. Block 0 uses `logo_mode="full"` (anchor), Blocks 1-4 use `logo_mode="local"`.

### Dead Code Paths (all auxiliary flags disabled)

| Component | Flag | Params | Status |
|-----------|------|--------|--------|
| LoGo local heads (SWA) | `logo_local_mode="ssd"` | 131,072 | Never called — `_swa_forward()` dead |
| Gate MLP | `logo_gate=False` | 192,769 | Dead — hardcoded 50/50 blend |
| Context Norms | `logo_ctx_norm=False` | 16 | Dead |
| Hymba Blend Betas | `logo_hymba=False` | 1,024 | Dead |
| KV Augmentation | `logo_kv_aug=False` | 131,072 | Dead |
| Shared SSD B_norm/C_norm | (structural) | 192 | Frozen state params |

**Root cause:** `logo_local_mode="ssd"` skips the SWA/attention branch entirely. Auxiliary flags are hardcoded `False`.

## Mamba-3 Simplification

Mamba-3 replaced SWA (sliding-window attention) with **SSA (selective scan architecture)** — essentially the Mamba block without the parallel convolution branch. This means:

- SSD already implements the core selective scan (S6) mechanism
- Adding LoGo attention means adding back a **local attention branch** alongside SSD
- The "minimal impact" path: add a lightweight local attention path that shares the same QKV projections as SSD's in_proj

## Implementation Plan

### Step 1: Enable Local Attention on Block 0 (Anchor)

**File:** `tinylab/model/logo_attention.py`

In `LoGoMixer.forward()`, change `logo_local_mode` default from `"ssd"` to `"local"` for Block 0:

```python
# Current: skips attention entirely
if self.logo_local_mode == "swa":
    local_out = self._swa_forward(x, ...)
# Add: enable local attention mode
elif self.logo_local_mode == "local":
    local_out = self._local_attn_forward(x, ...)
```

Create `_local_attn_forward()` that:
1. Reuses existing QKV from SSD `in_proj` (no new projection params)
2. Applies causal local attention with a small window (e.g., 64 or 128)
3. Returns output in same shape as SSD output

**Compute impact:** Local attention with window=64 adds ~6.46B FLOPs per forward pass (vs 118.45B SSD-only = **5.5% overhead**).

### Step 2: Enable Gate Blending

**File:** `tinylab/model/logo_attention.py`

Set `logo_gate=True` and wire the gate MLP:

```python
if self.logo_gate:
    gate_weight = self._gate_mlp(hidden)  # learnable 0-1 weight
    out = gate_weight * ssm_out + (1 - gate_weight) * local_out
else:
    out = 0.5 * ssm_out + 0.5 * local_out  # current dead code
```

**Compute impact:** Negligible — one small MLP (3 params, ~0.2M params total across all blocks).

### Step 3: Enable ContextNorm (Optional)

**File:** `tinylab/model/logo_attention.py`

Set `logo_ctx_norm=True` and wire ContextNorm:

```python
if self.logo_ctx_norm:
    ssm_out = self.ctx_norm_ssm(ssm_out)
    local_out = self.ctx_norm_local(local_out)
```

**Compute impact:** Minimal — two LayerNorm instances (~0 params overhead, just batch statistics).

### Step 4: Keep Auxiliary Features Disabled

Leave these flags as-is for minimal impact:
- `logo_hymba=False` — blend betas not needed yet
- `logo_kv_aug=False` — KV augmentation adds complexity
- `re_inject=False` — input reinjection not needed

## Compute Budget Summary

| Component | FLOPs | % of Total |
|-----------|-------|------------|
| SSD (global) | 118.45B | 94.5% |
| Local attention (w=64) | 6.46B | 5.5% |
| Gate MLP | ~0.01B | <0.1% |
| **Total** | **124.92B** | **100%** |

**Net overhead: ~5.5%** — well within the <10% target.

## Training Throughput Impact

Expected throughput impact: **~5-7% slower** (slightly more than FLOPs due to attention kernel launch overhead). This is acceptable for the architectural benefit of having local attention heads.

## Gradient Flow Impact

After enabling, Block 0 dead params will receive gradients:
- LoGo heads: ~131K params → will get gradients
- Gate MLP: ~193K params → will get gradients
- ContextNorm: ~0 params → just batch stats

This restores ~35% of previously dead parameters on Block 0 to active training.

## Files to Modify

1. `tinylab/model/logo_attention.py` — enable `_local_attn_forward()`, gate blending, ContextNorm
2. `tinylab/model/core.py` — no changes needed (Block class already handles logo_mode)
3. `tinylab/train/models.py` — no changes needed (model wiring is already correct)
4. Config files — set `logo_local_mode: "local"` for experiments

## Risks

1. **Attention kernel fragmentation:** SSD uses optimized scan kernel, attention uses SDPA — may cause kernel launch overhead. Mitigation: fuse if needed.
2. **Memory bandwidth:** Local attention reads QKV twice (once for SSD, once for attention). Mitigation: cache QKV after in_proj.
3. **Gradient conflict:** SSD and attention may compete for gradient signal. Mitigation: gate blending learns to weight each branch.

## Next Steps

1. Implement `_local_attn_forward()` in `logo_attention.py`
2. Add gate blending logic
3. Run smoketest to verify forward/backward pass
4. Benchmark throughput vs. SSD-only baseline
5. Run training for 100 steps to verify gradient flow
