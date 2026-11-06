# Phase 13: Training Methods (TPT, Quiet-STaR, GRPO, Critic-Free RL)

**Status:** COMPLETE
**Date:** 2026-09-26
**Prerequisites:** Phase 12 (RLTModel) complete — commit `4058e25`
**Delivered by:** commit `2050d1a`

## Goal
Implement training methods that enable self-training and RL fine-tuning on the RLT architecture. These are loop-level modifications — not architectural changes.

## Scope

### 1. TPT (Think-Prune-Train)
- Generate candidate reasoning traces
- Prune low-quality traces before training (based on answer correctness or perplexity)
- Train only on pruned traces
- Implementation: `class TPTTrainer` in `tinylab/data/reasoning.py`

### 2. Quiet-STaR
- STaR with lower generation budget (quiet regime)
- Only generate traces for problems where the model is uncertain
- Implementation: `class QuietStarTrainer` in `tinylab/data/reasoning.py`

### 3. Critic-Free RL
- GRPO-like advantages computed without a critic network
- Uses group-relative baseline instead of learned value function
- Implementation: `class CriticFreeRLTrainer` in `tinylab/data/reasoning.py`

### 4. Score Centering Utility
- Compute running mean/std of rewards for stable advantage normalization
- Implementation: `class ScoreCenter` utility in `tinylab/data/reasoning.py`

### 5. Training Loop Integration
- Add CLI flags for each training method to `train.py`
- Create wrapper functions for each method
- Implementation: updates to `tinylab/train.py`

## Implementation Strategy

**Single file: `tinylab/data/reasoning.py`**
- Add all new classes to the existing file
- Follow existing patterns (StarTrainer, GRPOTrainer)
- Use `model.body()` + `model.tied_logits()` interface (compatible with RLTModel)

**Test file: `tinylab/tests/test_training_methods.py`**
- Test each trainer class independently
- Verify compatibility with RLTModel
- Test score centering utility

**Training integration: `tinylab/train.py`**
- Add `--training-method` CLI flag with choices: `standard`, `tpt`, `quiet-star`, `grpo`, `critic-free`
- Create training method factory/wrapper

## Files to Create/Modify

| File | Action | Description |
|------|--------|-------------|
| `tinylab/data/reasoning.py` | MODIFY | Add TPTTrainer, QuietStarTrainer, CriticFreeRLTrainer, ScoreCenter |
| `tinylab/tests/test_training_methods.py` | CREATE | Test suite for all new trainers |
| `tinylab/train.py` | MODIFY | Add `--training-method` CLI flag and wiring |
| `.hermes/plans/2026-09-26_phase13-training-methods.md` | UPDATE | Mark COMPLETE |

## Integration Points

### RLTModel compatibility
- All trainers use `model.body(input_ids, None)` and `model.tied_logits(hidden)`
- This matches RLTModel's interface exactly
- No architectural changes needed

### Score Centering
- Running mean/std of reward values
- Used by GRPO and CriticFreeRL to normalize advantages
- Implementation: exponential moving average (EMA) with configurable decay

### TPT vs Quiet-STaR difference
- TPT: generate all traces, prune by correctness, train on remaining
- Quiet-STaR: only generate traces for uncertain predictions (low confidence)

## Dependencies
- `StarTrainer` and `GRPOTrainer` already exist in reasoning.py
- `ReasoningTracer` already exists
- `TraceRecord` dataclass already exists
- RLTModel already has `body()` and `tied_logits()` methods

## Acceptance Criteria
- All four training methods implementable
- All trainers work with RLTModel
- Score centering produces correct running statistics
- CLI integration allows switching training methods
- Test suite passes (12+ tests)

## Handoff to Next Phase
After Phase 13:
- Training methods are ready for benchmarking
- Phase 14 will compare training methods on RLTModel
- All code lives in `tinylab/data/reasoning.py`
