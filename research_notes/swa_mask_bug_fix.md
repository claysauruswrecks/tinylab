# SWA Mask Bug Fix

## Problem

The v0 model (and any model with SWA layers) failed with the following error when called with `mask=None`:

```
RuntimeError: The size of tensor a (512) must match the size of tensor b (1024) at non-singleton dimension 3
```

## Root Cause

The `Model.body()` method in `tinylab/model/core.py` created a causal mask of shape `[1, T, T]` when `mask` was `None`:

```python
if mask is None:
    T = idx.shape[1]
    mask = torch.tril(torch.ones(T, T, device=idx.device, dtype=torch.bool))[None, :, :]
```

But the `SlidingWindowAttention` layer expects a mask of shape `[1, W, 2W]` (where `W = c.window`), not `[1, T, T]`.

The SWA layer uses the mask at line 224:
```python
am = mask.to(q.dtype)
```

When the mask is `[1, T, T]` = `[1, 1024, 1024]`, it doesn't match the expected shape `[W, 2W]` = `[256, 512]`, causing a tensor shape mismatch in the `torch.where` call at line 230.

## Fix

Changed the `Model.body()` method to build the correct SWA mask when `mask` is `None`:

```python
if mask is None:
    from ..model.swa import swa_mask
    mask = swa_mask(self.c)
```

This creates a mask of shape `[W, 2W]` = `[256, 512]`, which matches the SWA layer's expectations.

## Verification

- `full_loss(idx, tgt, None)` now works correctly
- `full_loss(idx, tgt, mask)` still works correctly
- Backward pass works correctly
- Training loop works correctly

## Impact

This bug affected all models with SWA layers (v0, hybrid, etc.) when called with `mask=None`. The training loop in `tinylab/train/loop.py` passes `mask=None` to `full_loss` in some cases, so this bug could cause training failures.

The bug was not caught earlier because:
1. The training loop typically passes a pre-built mask
2. The error only manifests when `mask=None` is passed to `full_loss`
3. The error message is cryptic and doesn't point to the root cause

## Files Changed

- `tinylab/model/core.py`: Updated `Model.body()` to build SWA mask instead of causal mask
