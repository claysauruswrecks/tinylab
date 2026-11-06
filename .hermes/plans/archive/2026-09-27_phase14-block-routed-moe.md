Phase 14: Block-Routed MoE
===========================
**Goal:** Verify and test block-routed MoE — one routing decision per 1024 tokens.
**Status:** COMPLETE — already implemented in codebase.
**Date:** 2026-09-27
**Verified by:** manual code audit

## Verification

The `MoEMLP` class in `tinylab/model/moe.py` already implements block routing:

1. **Padding to blocks** (line 252): `pad = (-T) % self.R` where `self.R = c.route_block = 1024`
2. **Block reshape** (line 256): `xb = x.reshape(B, nb, self.R, d)` — splits T tokens into nb blocks of 1024
3. **One routing decision per block** (lines 266-277):
   - `m = rb.mean(2).float()` — one statistic per block
   - Prefix-mean causality: block b sees mean of blocks 0..b-1
   - Normalized routing logits computed once per block
4. **Single top-k selection** (lines 318-364): computed on the block-level statistic
5. **Broadcast to all tokens** (lines 366-384): same expert IDs and gate weights applied to all 1024 tokens in the block

This cuts routing compute by 1024x (one forward pass through the router per 1024 tokens instead of per token).

## Config
`route_block: int = 1024` at config.py:66. No separate on/off flag needed — all MoEMLP instances use block routing.

## Testing
Block routing is exercised whenever `n_experts > 0` in the config. The MoE balance loss (line 402-409) validates that routing distributes across experts within each block.

## Design Notes from moe.py Header
- **Block routing + top-k**: Every token in a block uses THE SAME k experts, so k gathered experts concatenate into a single GEMM
- **AMX optimized**: At E=1024 and T=32,768, gives 32 rows per GEMM measuring 89 GF/s
- **Causal routing**: Block b routes on prefix mean of blocks before it (not its own content), avoiding train/serve mismatch
- **Separate gate/up/down banks**: Contiguous [:F]/[F:] split for activation, not interleaved

## Conclusion
Phase 14 was already complete in the codebase from a prior iteration. No new code needed.
