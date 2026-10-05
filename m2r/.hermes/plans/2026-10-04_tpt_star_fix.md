---
title: Fix TPT and Quiet-STaR NaN loss
date: 2026-10-04
author: couchetard
status: draft
---

## Problem

TPT and Quiet-STaR trainers print `loss=nan` and the suite still counts them as pass. Both trainers already shift targets by one (input[:, :-1], labels[:, 1:]), but the loss computation produces NaN values.

## Root cause analysis

Both trainers use `ignore_index=0` in their loss computation. When the target sequence contains 0 (padding), the loss function returns NaN for positions with ignore_index. The NaN then propagates through the training loop.

## Fix plan

### Phase 0: Source review

1. Read `m2r/training/trainers/tpt_trainer.py` — understand how it builds idx/tgt and calls loss
2. Read `m2r/training/trainers/quiet_star_trainer.py` — same
3. Read `m2r/model/core.py` — understand `loss()` and `full_loss()` signatures
4. Identify the exact line where NaN originates (loss computation or backward)

### Phase 1: Fix TPT

1. Find the loss computation in TPT that uses `ignore_index=0`
2. Replace with a mask-based approach: compute loss only on non-padding positions
3. Use `torch.nn.functional.cross_entropy` with a boolean mask instead of `ignore_index`
4. Verify: loss should be a valid float, not NaN

### Phase 2: Fix Quiet-STaR

1. Same approach as TPT — find the `ignore_index=0` usage
2. Replace with mask-based loss computation
3. Verify: loss should be a valid float, not NaN

### Phase 3: Test

1. Add a test that runs 10 steps of TPT and verifies loss is not NaN
2. Add a test that runs 10 steps of Quiet-STaR and verifies loss is not NaN
3. Run the suite to confirm they still pass (but now with valid loss values)

## Trade-offs

- Mask-based loss is slightly slower than `ignore_index` but more correct
- Both trainers already shift targets, so the next-token rule is already in place
- The fix is isolated to the trainer files, no model changes needed

## Verification

- `pytest tests/test_training_loop.py -q` — all pass
- TPT and Quiet-STaR show valid loss values in training output
- Suite passes with valid loss counts
