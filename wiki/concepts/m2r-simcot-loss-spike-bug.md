---
title: Bug — simcot 500M Loss Spikes
created: 2026-10-16
updated: 2026-10-16
type: todo
tags: [training, bug, simcot, loss-spike, 500m]
confidence: medium
state: open
sources: [tinylab/model/]
---

# Bug — simcot 500M Loss Spikes

## Problem

The simcot-base run (500M token training) exhibits **erratic loss spikes** at step ~12,000:

```
Step 11100 | Loss 4.34 (norm 0.448)
Step 11200 | Loss 2.92 (norm 0.301)
Step 11300 | Loss 3.49 (norm 0.359)
Step 11400 | Loss 6.05 (norm 0.623)   ← spike
Step 11500 | Loss 3.87 (norm 0.399)
Step 11600 | Loss 2.74 (norm 0.283)
Step 11700 | Loss 4.42 (norm 0.456)
Step 11800 | Loss 0.18 (norm 0.018)   ← collapse
Step 11900 | Loss 7.11 (norm 0.733)   ← spike
```

Loss oscillates between 0.18 and 7.11. Gradient norm stays at 1.0 (clipped).

## Observations

- **Data looks valid**: I/O snapshots show correct reasoning traces with correct answers
- **LR is normal**: ~3.65e-4 (not diverging)
- **Tokens/sec stable**: ~475k (no slowdown)
- **Gradient norm clipped at 1.0**: not an overflow issue
- **Loss computation path**: simcot is a 2D-body model, uses different loss path than v0-allswa

## Hypotheses

1. **Data corruption**: A single bad batch in the LittleCurriculum stream causes the spike
2. **Loss computation bug**: 2D-body models have a different loss path — may have a bug in how targets are indexed
3. **Sequence boundary issue**: A document boundary crossing causes misaligned targets
4. **Numerical instability**: fp32 intermediate in a critical path causes NaN-like behavior

## Investigation Steps

1. Read the simcot model code (`models/simcot.py` or similar) — check the loss computation path
2. Check if the spike occurs at regular intervals (suggests data stream issue) or randomly
3. Compare with the 250M grid results — simcot had stable loss there (~9.98)
4. Check if other simcot runs (simcot-lr-0p001, simcot-lr-0p0005) show the same pattern
5. Look at the validation loss — is it also spiking, or only training loss?

## Files to Check

- `tinylab/models/simcot.py` (or wherever simcot model is defined)
- `tinylab/train.py` — loss computation path for 2D-body models
- `logs/train-fast-10-500M-v3.log` — full simcot-base training log
- `bench/output/fastest10.yaml` — simcot experiment configuration

## See Also

- [[m2r-500m-grid-results|M2R 500M Grid Results]] — full analysis including this bug
- [[m2r-evaluation-methodology|M2R Evaluation Methodology]] — loss computation reference
- [[m2r-model-variants|M2R Model Variants]] — simcot architecture details
