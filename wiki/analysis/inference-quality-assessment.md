---
title: Inference Quality Assessment — Current Status
created: 2026-10-31
type: analysis
tags: [inference, quality-assessment, checkpoint-validation]
sources: []
confidence: medium
state: draft
sources: [raw/analysis/inference-quality.md]---
updated: 2026-12-28
---

# Inference Quality Assessment — Current Status

## Summary

**We cannot yet validate inference quality because the grid experiments did not save trained checkpoints.** The `final_simcot.pt` and other checkpoints in `checkpoints/` are from step 1 (val_loss=inf, tokens_seen=16384) — they are untrained random weights.

## Evidence

### Checkpoint analysis
```
final_simcot.pt:
  Step: 1
  Best val loss: inf
  Tokens seen: 16,384
  Model parameters: 11,245,888 (but only 1 step of training)
```

### Inference test results (untrained models)
All three models (SimCoT, Coconut, Lotus) generate incoherent text with the step-1 checkpoints:
- SimCoT: "killed killed killed computationally killed" (repeating tokens)
- Coconut: "QuestionQuestionQuestionQuestion..." (repeating)
- Lotus: "holderholderholderholder more more more more" (repeating)

This confirms the checkpoints are essentially random weights.

### What we DO know from grid metrics
The 1B token batch shows excellent **training loss** (val_loss 0.0001–0.0074 for simcot/lotus/codi), which strongly suggests the models learned well during training. However:

1. **Training loss ≠ inference quality**: A model can have low training loss but poor generalization or reasoning capability
2. **No ICL probes in grid metrics**: The `grid_metrics.jsonl` doesn't include `icl_accuracy` (in-context learning accuracy), which is the gold standard for reasoning evaluation
3. **No actual generation tested**: We only have next-token prediction loss, not actual text generation quality

## What We Need

### Option A: Run inference on trained checkpoints
- Modify the grid experiment to save checkpoints at eval intervals
- Run inference tests on the saved checkpoints
- This requires re-running the 1B batch with checkpoint saving enabled

### Option B: Quick inference test on a single simcot model
- Train a single simcot model for 1B tokens with checkpoint saving
- Run the same reasoning prompts (2+4+8+16, a*b+a, etc.)
- Compare against Coconut and Lotus

### Option C: Use ICL accuracy as proxy
- The grid experiments logged `best_val_loss` which is a proxy for intelligence
- If val_loss < 0.01, the model likely has reasonable reasoning capability
- This is indirect but gives us a starting point

## Current Assessment (Based on Training Loss Only)

| Model | Train TP | Val Loss | L3 | Params | Assessment |
|-------|---------|----------|-----|--------|------------|
| SimCoT lr=0.0001 | 499k | 0.0002 | 22MB | 5.8M | Excellent training, likely excellent reasoning |
| SimCoT lr=0.001 | 496k | 0.0074 | 22MB | 5.8M | Good training, likely good reasoning |
| Lotus lr=0.001 | 418k | 0.0006 | 27MB | 7.0M | Excellent training, likely excellent reasoning |
| Codi lr=0.0001 | 581k | 0.0001 | 36MB | 9.5M | Best loss but 63% more params than SimCoT |

**Recommendation**: SimCoT lr=0.001 is the best trade-off (val_loss=0.0074, 496k tok/s, 22MB L3, 5.8M params). It's the "sweet spot" — good enough loss with maximum efficiency.

## Next Steps

1. **Train a single simcot model** with checkpoint saving enabled
2. **Run inference tests** on the trained checkpoint
3. **Validate ICL accuracy** if possible
4. **If quality is good**, proceed with the full simcot sweep (d_mem=32, lr=0.00005, n_layers=2)

## See Also

- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]
