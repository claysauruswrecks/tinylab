---
task: "1.1 - Add BCE-compatible loss path to SimCoTModel"
status: completed
date: 2026-10-31
---

# Task 1.1: Add BCE-compatible loss path to SimCoTModel

## Summary

Added a separate BCE loss path to SimCoTModel WITHOUT replacing the existing cross-entropy path. The tied-embedding readout remains completely unchanged.

## Files Modified

### 1. `tinylab/model/simcot_model.py`
- **Added `bce_head` Linear layer** (line 87): `nn.Linear(c.d_model, c.vocab_size, bias=False)` — a separate head independent of tied embeddings
- **Added `bce_loss()` method** (lines 216-257): Computes BCE with logits over vocabulary dimension using 1-hot targets built from token indices
- **Updated `stored_params()`** (line 284): Added `d * vocab` to parameter count for the new BCE head
- **Tied readout unchanged**: `full_loss()`, `tied_logits()`, and `forward()` remain exactly as before

### 2. `tinylab/train/cli.py`
- **Added `--loss` flag** (lines 423-429): choices `["cross_entropy", "bce"]`, default `"cross_entropy"`

### 3. `tinylab/train/config.py`
- **Added CLI override handler** (lines 92-93): Warns when `--loss` is provided (no config field needed — loss type is a runtime dispatch)

### 4. `tinylab/train/loop.py`
- **Modified `_run_standard_step()`** (lines 748-783): Conditionally dispatches to `model.bce_loss()` when `args.loss == "bce"` and model has `bce_loss` method, otherwise falls back to `model.loss()` (which is `full_loss` for SimCoT)
- Applied in both AMP and non-AMP branches

## Architecture Details

```
SimCoTModel
├── tied_logits(hidden) → hidden @ emb.T          [B, vocab]  ← CE path (unchanged)
├── bce_head(hidden)    → hidden @ W_bce.T         [B, vocab]  ← BCE path (new)
├── full_loss()          → F.cross_entropy(...)     ← CE path
└── bce_loss()           → F.binary_cross_entropy_with_logits(...) ← BCE path (new)
```

The BCE path uses `F.binary_cross_entropy_with_logits()` (numerically stable) with 1-hot targets built via `scatter_`. Gradient flow goes through `bce_head` independently of the tied embedding matrix.

## Verification Results

| Check | Result |
|-------|--------|
| `simcot_model.py` syntax | PASS |
| `cli.py` syntax | PASS |
| `config.py` syntax | PASS |
| `loop.py` syntax | PASS |
| `parse_args()` returns `loss='cross_entropy'` | PASS |
| `model.full_loss()` computes CE | PASS |
| `model.bce_loss()` computes BCE | PASS |
| `bce_head` has trainable params (1,048,576) | PASS |
| Gradients flow through `bce_head` | PASS |
| `tied_logits()` output unchanged | PASS |
| Both losses coexist independently | PASS |

## Notes

- The `stored_params()` formula had a pre-existing discrepancy vs actual parameter count (off by 3,072 in the readout formula) — not related to this change
- BCE loss values on untrained models are very high (expected: vocab_size=16384 means 1-hot targets are extremely sparse)
- The `--loss` flag is model-agnostic: non-SimCoT models will fall back to `model.loss()` since they lack `bce_loss` attribute
