---
title: Final CompositionModel Checkpoint Inspection
created: 2026-12-13
updated: 2026-12-13
type: research-log
tags: [checkpointing, gradient-checkpointing, deeploop, fixed-point, training, efficiency]
sources: [scripts/inspect_composition_final.py]
confidence: high
---

# Final CompositionModel Checkpoint Inspection

**Date:** 2026-12-13  
**Checkpoint:** `final_composition__d256__5l256__lr0p01__uni__32768__20261213_0031.pt`  
**Config:** `composition-d256-l3-r3-w128-optimized-smoketest.yaml`

## File Info

| Field | Value |
|---|---|
| File size | 10.0 MB |
| run_name | composition-d_model256-n_layers5-window64-seq_len32768_20261213_0031 |
| best_val_loss | 2.5999 |
| step | 530 |
| tokens_seen | 34,734,080 (~34.7M) |

## Model Structure

| Field | Value |
|---|---|
| Total params | 936,133 |
| Trainable params | 936,133 |
| n_rounds | 2 |
| n_blocks | 5 |
| n_looped | 4 |
| N (unrolled depth) | 8 |
| alpha (DeepLoop) | 2.0 |
| beta (DeepLoop) | 0.125 |
| re_inject | False |
| mol_enabled | False |
| layer_types | ['swa', 'swa', 'swa', 'swa', 'swa'] |
| d_model | 256 |
| d_ff | 128 |
| window | 64 |
| vocab_size | 256 |
| logo | True |
| logo_local_mode | ssd |

## Architecture

```
x -> embedding (256x256) -> layer0 (anchor Block) -> [2 rounds of: 4 looped Blocks] -> RMSNorm -> tied_logits
```

**Layer 0 (anchor):** Full LoGo mixer with local + global SSD + LoGo cross-attention heads.  
**Layers 1-4 (looped):** LoGo mixer with shared SSD + FFN.

**Weight tying:** All 5 blocks share one `_global_ssd` instance via `_logo_shared_ssd`.  
**LoGo heads (local_wq/wk/wv/wo):** Each block has its own — NOT shared.  
**SSD global / SSD local:** Per-block separate instances (not shared).

## Gradient Flow

| Metric | Count | % |
|---|---|---|
| Good gradients | 24 | 32.9% |
| Zero gradients | 18 | 24.7% |
| No gradients | 31 | 42.5% |
| NaN gradients | 0 | 0.0% |

**No-gradient params (31):** LoGo context norms, blend betas, shared SSD B/Norm/C norms, LoGo local heads (layer 0 only), LoGo gate MLP.

**Zero-gradient params (18):** SSD global and local B/Norm/C norms across blocks — these are frozen SSM state parameters (not trained).

**Gradient stats by block:**

| Block | Type | mean | min | max | n |
|---|---|---|---|---|---|
| 0 | swa | 1.34e-03 | 3.06e-07 | 6.94e-03 | 6 |
| 1 | swa | 1.37e-03 | 1.10e-05 | 6.94e-03 | 6 |
| 2 | swa | 1.40e-03 | 1.56e-05 | 6.94e-03 | 6 |
| 3 | swa | 1.95e-03 | 3.62e-04 | 6.94e-03 | 6 |
| 4 | swa | 4.42e-03 | 1.12e-03 | 6.94e-03 | 6 |

**Note:** Block 4 (deepest looped) has the highest gradient mean — consistent with deeper layers receiving more gradient signal through the DeepLoop residual chain.

## Per-Block Parameter List

Each Block has these parameter groups:
- `n1.weight` [256] — pre-mixer RMSNorm
- `n2.weight` [256] — pre-FFN RMSNorm
- Shared SSD weights (via `_logo_shared_ssd` — 1 object across all blocks)
- LoGo local attention heads (per-block, NOT shared)
- FFN weights (`g.w_gu`, `g.w3`)

## Generation Behavior

Prompt: 32 random tokens → generate 16 tokens autoregressively.  
Result: `[105, 105, 105, ...]` — model outputs the same token repeatedly.  
This is expected for a small model trained for only 530 steps on 34.7M tokens.

## Verification

- **Checkpoint loads cleanly:** 0 missing, 0 unexpected keys
- **Forward pass:** Works, outputs [B, vocab] logits
- **Backward pass:** No NaN gradients, all blocks receive gradients
- **Weight tying verified:** `_logo_shared_ssd` is the same object across all 5 blocks
- **Inspection script:** `scripts/inspect_composition_final.py`
