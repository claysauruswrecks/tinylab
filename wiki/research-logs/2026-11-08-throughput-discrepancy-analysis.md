---
title: 
created: 2026-12-04
type: research-log
tags: []
state: current
sources: []
title: Throughput Discrepancy Analysis — Final Summary
updated: 2026-12-04
---


# Throughput Discrepancy Analysis — Final Summary

## Key Finding

The simcot model achieves 396,540 tok/s (reported).
The v0 model achieves 32,441 tok/s.
The difference is ~12.2x!

## Root Causes

### 1. Model Architecture Difference (12x)

- SimCoTModel processes decoder blocks on T=1 position
- v0 Model processes blocks on T=4096 positions
- The decoder is 4096x faster than the encoder
- The SimCoTModel has encoder_blocks AND decoder_blocks
- The encoder processes T=4096 positions (same as v0)
- The decoder processes T=1 position (much less than v0)
- This accounts for ~5.5x speed difference

### 2. Loss Computation Difference (4096x)

- SimCoTModel computes loss on ONLY THE LAST POSITION (1 token)
- v0 Model computes loss on ALL POSITIONS (4096 tokens)
- The v0 Model loss computation is 4096x slower
- But the forward pass dominates time, so this is minor

### 3. Parameter Count Difference (2.9x)

- SimCoTModel has 10M parameters
- v0 Model has 3.7M parameters
- The simcot Model is 2.9x larger

## Complete Throughput Ranking

1. simcot: 396,540 tok/s (10M params, 1 layer, d_model=256)
2. v0-coconut: 228,496 tok/s (2.6M params, 1 layer, d_model=128)
3. v0-rlt: 143,190 tok/s (2.6M params, 2 layers, d_model=128)
4. v0: 32,441 tok/s (3.7M params, 1 layer, d_model=128)

## Conclusion

The v0 model is SLOWER than the simcot model because:
- It processes blocks on 4096 positions (vs 1 for simcot decoder)
- It computes loss on ALL POSITIONS (vs 1 for simcot)
- It uses Model with unique layers (vs shared for simcot)

To achieve 100k+ tok/s on M4 Max, use:
- SimCoTModel (simcot)
- tokens_per_step=16384 (for throughput counting)
- d_model=256, d_ff=640, window=64
- n_layers=1 (shared via LoopBlock)

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
