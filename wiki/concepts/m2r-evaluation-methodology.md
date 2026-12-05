---
---
title: M2R Evaluation Methodology
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [evaluation, icl-probes, loss-calculation, validation, perplexity, generalization]
sources: [tinylab/train.py, tinylab/model/core.py, tinylab/model/rlt_model.py]
confidence: high
state: current
---

# M2R Evaluation Methodology

## Overview

M2R uses three evaluation methods: standard validation loss, in-context learning (ICL) probes, and per-step token/s throughput. Each method has strengths and limitations depending on model architecture.

## Validation Loss

### Standard Models (V0/V1/V2/Hybrid/Sandwich)
- **Full-sequence cross-entropy**: `loss = F.cross_entropy(logits, target)`
- Computes loss on all tokens except first (causal LM)
- `target = seq[1:]` aligned with `logits = model(seq[:-1])`
- Batch size is preserved through the loss computation

### RLT Models
- **Last-token-only loss**: Only the final token's prediction is evaluated
- `full_loss` in `rlt_model.py` computes `F.cross_entropy(last_token_logits, last_token_target)`
- Explains rapid convergence to 0.0000 — single token prediction is easier
- Not suitable for comparing RLT configurations

### Known Issues Fixed
- **2026-09-30**: Fixed `evaluate` function target calculation — changed `tgt = seq[None, 1:seq_len + 1]` to `tgt = seq[None, :seq_len]` to align with `idx` and prevent batch size mismatch in SandwichModel
- **2026-09-30**: Fixed `icl_probe_sum_mod_256` target handling — changed `target.squeeze()` to `target.reshape(-1)` to ensure 1D shape for `cross_entropy`
- **2026-09-30**: Fixed `icl_probe_reverse_string` cross-entropy — removed `.T` from `logits_target` which was transposing `[length, V]` to `[V, length]`, causing batch/class dimension mismatch

## ICL Probes

### icl_probe_reverse_string
- **Purpose**: Test string reversal with in-context examples
- **Method**: Provide prefix examples (e.g., "abc → cba") then test on new input
- **Metrics**: reverse_acc (percentage correct)
- **Prefix lengths**: 4, 16, 64, 256, 512 tokens
- **Requirements**: 3D logits `[B, L, V]` from model.body()
- **Padding**: Input padded to satisfy SWA window and linear attention chunk constraints

### icl_probe_sum_mod_256
- **Purpose**: Test modular addition with in-context examples
- **Method**: Provide prefix examples (e.g., "5 + 3 = 8") then test on new input
- **Metrics**: sum_acc (percentage correct)
- **Prefix lengths**: 4, 16, 64, 256, 512 tokens
- **Requirements**: 3D logits `[B, L, V]` from model.body()

### ICL Probe Limitations
- **2D-body models** (coconut, rlt, lotus, codi, simcot) return `[B, d_model]` from body()
- Per-position probing impossible — these models were correctly detected and skipped
- Dynamic detection: `pred_logits.ndim == 2` triggers skip
- Future work: aggregate evaluation metrics for 2D-body architectures

## Throughput (Tokens/s)
- Wall-clock measurement: `tokens / elapsed_seconds`
- Affected by: architecture, d_model, seq_len, attention type, model type
- Not a quality metric — fast models can overfit
- Useful for comparing training efficiency

## Padding Constraints

### SWA Window Constraint
- Sequence length must be multiple of sliding window size
- `_pad_to_fit` function checks `model.c.swa_window` (not `model.config`)
- Fixed 2026-09-30: was checking `model.config` but `Model` class stores config in `self.c`

### Linear Attention Chunk Constraint
- Sequence length must be multiple of `C = min(64, max(1, T // 2))`
- `_pad_to_fit` function satisfies both constraints simultaneously

## See Also

- [[m2r-training-empirics|M2R Training Empirics]] — empirical findings
- [[in-context-learning|In-Context Learning]] — ICL methodology overview
- [[m2r-architecture|M2R Architecture]] — model variant definitions
