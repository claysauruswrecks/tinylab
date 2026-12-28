---
title: SSD Backward Optimization: BMM Rewrite Results
created: 2026-12-10
updated: 2026-12-10
type: research-log
tags: [optimization, bottleneck, attention, memory, method, model]
sources: []
---
# SSD Backward Optimization: BMM Rewrite Results

## Summary

Replaced `torch.einsum` with `torch.bmm` (batched matrix multiply) in the SSD forward pass to improve torch.compile fusion. This reduces the backward pass overhead by avoiding einsum's generic autograd path.

## Changes Made

### File: `tinylab/model/ssd.py`

**Step 3 (Center factors):** Rewrote `einsum('bhzc,bchpn->bzhpn', decay_chunk, states_padded)` as:
```python
states_flat = states_padded.permute(0, 2, 1, 3, 4).reshape(B, n_heads, nc + 1, n_state * d_head)
new_states_flat = torch.bmm(decay_chunk, states_flat)
new_states = new_states_flat.reshape(B, n_heads, nc + 1, n_state, d_head)
```

**Step 4 (Left factors):** Rewrote `einsum('bnhcs,bnhsd->bnhcd', weighted_C, states_out)` as:
```python
weighted_C_flat = weighted_C.permute(0, 1, 3, 2, 4).reshape(B * nc * n_heads, C, n_state)
states_out_flat = states_out.permute(0, 1, 3, 4, 2).reshape(B * nc * n_heads, n_state, d_head)
inter_out_flat = torch.bmm(weighted_C_flat, states_out_flat)
inter_out = inter_out_flat.reshape(B, nc, n_heads, C, d_head)
```

Applied the same optimization to `_chunkwise_cross_forward` method.

## Benchmark Results

| Seq Len | Mode | Fwd ms | Bwd ms | Step ms | Tok/s | Change |
|---------|------|--------|--------|---------|-------|--------|
| 4,096   | Compiled | 236.0 | 397.6 | 635.7 | **25,774** | **+28.9%** |
| 16,384  | Compiled | 2,203.3 | 5,436.8 | 7,647.4 | **8,570** | **+0.2%** |

**Baseline (ReLU², compiled):** 19,995 tok/s at 4k, 8,555 tok/s at 16k.

## Analysis

### Why it works at 4k
At short sequences, the bmm operations dominate the SSD forward pass. Replacing einsum with bmm allows torch.compile to:
1. Fuse the reshape/permute operations with the bmm
2. Use optimized BLAS kernels for bmm
3. Reduce the backward pass overhead (einsum backward is generic, bmm backward is optimized)

### Why it doesn't help at 16k
At long sequences, the bottleneck shifts:
- **Forward:** The attention logits computation (`q @ k^T`) dominates, not the bmm
- **Backward:** The large-scale GEMM through the MLP layers dominates
- The bmm operations are a small fraction of total compute at 16k

### Memory Impact
No change in memory usage — the bmm rewrite uses the same intermediate tensors as einsum, just computed differently.

## Future Directions

For long-sequence optimization (16k-128k), the remaining bottlenecks are:
1. **Attention logits GEMM:** `q_c_rope @ k_c_rope^T` — could use flash attention style block computation
2. **MLP GEMM:** The `in_proj` and `out_proj` large matrix multiplications
3. **Backward through MLP:** The large linear layers dominate backward time

The bmm optimization is a free win at short sequences and should be kept.
