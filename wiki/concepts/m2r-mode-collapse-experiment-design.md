---
---
title: M2R Mode Collapse Experiments
created: 2026-10-21
updated: 2026-10-21
type: concept
tags: [experiment-design, mode-collapse, amx-comparison, tiny-models, training-diagnosis]
sources: [tinylab/model/codi_model.py, tinylab/model/coconut_model.py, tinylab/model/core.py, tinylab/training/next_token.py, tinylab/config.py, tinylab/bench/experiments_grid_all.yaml]
confidence: high
state: current
---

# M2R Mode Collapse Experiments

## Objective

Confirm that the mode collapse in `grid-codi-base` is caused by insufficient model capacity, and validate that increasing capacity (matching the AMX architecture) resolves it.

## Hypothesis

The mode collapse is caused by insufficient model capacity, not by a bug in the loss calculation, token presentation, or data pipeline. Increasing model capacity to the AMX-level (6 layers, hybrid SWA+linear, ~3.32M active params) will resolve the collapse and enable the model to learn meaningful next-token prediction.

## Why This Hypothesis

### Evidence supporting it:

1. **Loss calculation is correct**: The loss is standard cross-entropy on the last position. The 0.5 loss at collapse means the model is very confident about one token. This is the expected behavior when a model hits its capacity ceiling.

2. **Token presentation is correct**: The tokenizer maps bytes 0-255 to tokens 0-255. Multi-byte sequences are mapped to PUA code points (0xF0000+) and clamped to [0xF0000, 0xF0000+511]. High-value tokens like `[12782]` are valid IDs that represent invalid UTF-8 byte sequences. This is expected behavior for this tokenization scheme.

3. **Model capacity is too small**: `grid-codi-base` has ~1.2M parameters (embedding + 1 encoder block + 1 decoder block + discovery head). AMX has ~3.32M active parameters (6 interleaved layers). The AMX model was trained 1,481 tokens per parameter; our model was trained ~16 tokens per parameter.

4. **AMX architecture works**: The AMX model (7.49M stored / 3.32M active, 6 layers, lin/swa/swa/lin/swa/lin) achieved 43.4% teacher-forced top-1, 93% in-context copying, and 90% positional shift after 259M tokens. Our model collapses at ~20M tokens.

### What this means

The model is not failing because of a bug. It is failing because it does not have enough capacity to learn the task. The solution is to increase capacity, not to fix the loss calculation or token presentation.

## Experiments

### Experiment 1: Baseline — `grid-codi-base` (already done)

**Purpose**: Confirm mode collapse in the current architecture.

**Configuration**:
- Model: codi, d_model=256, n_layers=1
- Architecture: 1 encoder block (SWA) + 1 decoder block (SWA) + discovery head
- Parameters: ~1.2M
- Training: 5 epochs of LittleCurriculum
- Total tokens: ~20M

**Expected result**: Mode collapse at loss ~0.5, repeating token `[12782]`.

**Status**: Done. Confirmed collapse at steps 800, 2600, 10200.

### Experiment 2: AMX Architecture — `grid-amx-base`

**Purpose**: Test if the AMX architecture (6 layers, hybrid SWA+linear) can avoid mode collapse.

**Configuration**:
- Model: codi, d_model=256, n_layers=6
- Architecture: 3 SWA encoder blocks + 3 SWA decoder blocks (or hybrid: 3 SWA + 3 linear)
- Active parameters: ~3.32M
- Training: 5 epochs of LittleCurriculum
- Total tokens: ~20M

**Hypothesis**: The 6-layer model will not collapse because it has enough capacity to learn the task.

**Validation criteria**:
- Loss decreases steadily below 2.0 by step 1000
- No single token repetition > 5 in snapshot logs
- Top-1 accuracy on last-position targets > 10%

### Experiment 3: Scaling Study — d_model vs n_layers

**Purpose**: Determine whether depth (n_layers) or width (d_model) is the bottleneck.

**Configuration**: Three models, all trained for 5 epochs:

| Model | d_model | n_layers | Active Params | Architecture |
|-------|---------|----------|---------------|-------------|
| A | 256 | 3 | ~2.0M | 1.5 encoder + 1.5 decoder |
| B | 256 | 6 | ~3.32M | 3 encoder + 3 decoder |
| C | 512 | 3 | ~3.5M | 1.5 encoder + 1.5 decoder |

**Hypothesis**:
- Model A (d=256, l=3) will partially improve over baseline but may still collapse
- Model B (d=256, l=6) will avoid collapse (matches AMX capacity)
- Model C (d=512, l=3) will avoid collapse (matches AMX capacity via width)

**Validation criteria**:
- Loss curves for all three models
- Snapshot logs showing token diversity
- Parameter count vs final loss correlation

### Experiment 4: Curriculum Learning

**Purpose**: Test if curriculum learning can help the small model avoid collapse.

**Configuration**:
- Model: grid-codi-base (d_model=256, n_layers=1)
- Training: 3-stage curriculum
  1. Stage 1: task_induct only (1 epoch) — teaches pattern induction
  2. Stage 2: task_add + task_shift (1 epoch) — teaches arithmetic
  3. Stage 3: full curriculum (3 epochs) — generalizes

**Hypothesis**: Curriculum learning will help the small model learn meaningful representations before facing the full task complexity.

**Validation criteria**:
- Loss decreases steadily through each stage
- Token diversity improves as curriculum progresses
- Final loss < 2.0

### Experiment 5: Sampled Softmax vs Exact Softmax

**Purpose**: Test if sampled softmax helps with the large vocab problem.

**Configuration**:
- Model: grid-codi-base (d_model=256, n_layers=1)
- Loss: sampled softmax with unigram negatives (K=512)
- Training: 5 epochs of LittleCurriculum

**Hypothesis**: Sampled softmax will not solve the collapse (capacity is the bottleneck, not the loss function), but it may improve training stability.

**Validation criteria**:
- Loss curves compared to exact softmax baseline
- Token diversity in snapshot logs

## Offline W&B Execution

All experiments must run with `--wandb-offline` flag:
- Pass `WANDB_MODE=offline` to the training run
- W&B data will be stored locally in `wandb/offline-run-*`
- Sync to W&B later with `wandb sync <run-dir>`

### Makefile changes needed

Add `--wandb-offline` to all training targets in the Makefile:
```makefile
train-all:
    @echo "Running train-all..."
    @python3 -m bench.runners.launch --mode train-all --wandb-offline

train-fast:
    @echo "Running train-fast..."
    @python3 -m bench.runners.launch --mode train-fast --wandb-offline

train-top:
    @echo "Running train-top..."
    @python3 -m bench.runners.launch --mode train-top --wandb-offline
```

## Execution Order

1. **Experiment 2** (AMX architecture) — highest priority, tests the main hypothesis
2. **Experiment 3** (scaling study) — confirms whether depth or width matters
3. **Experiment 4** (curriculum) — tests if we can fix the small model with better training
4. **Experiment 5** (sampled softmax) — confirms that the loss function is not the bottleneck

## Success Criteria

The hypothesis is confirmed if:
- Experiment 2 (AMX architecture) shows loss < 2.0 and no single-token collapse
- Experiment 3 shows a clear correlation between parameter count and final loss
- The AMX architecture achieves > 10% top-1 accuracy on next-token prediction

The hypothesis is invalidated if:
- Experiment 2 (AMX architecture) still collapses to mode collapse
- There is a clear bug in the loss calculation or token presentation that needs fixing

## See Also

- [[m2r-mode-collapse-analysis]] — Root cause analysis
- [[amx-reasoning-v1-instruct]] — AMX model card
- AMX paper analysis (no wiki page exists for outrageously-small-amx-lm)
- [[tiny-lm-reasoning]] — Tiny LM reasoning constraints
- [[reasoning-architecture-research-plan]] — Full research plan
