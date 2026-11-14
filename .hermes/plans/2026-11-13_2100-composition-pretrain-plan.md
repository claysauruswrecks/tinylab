# Composition Model Pretrain Plan — l3 r3 w128 d128

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.
> **Subagents:** DOWN — execute manually via patch/write_file/terminal.

**Goal:** Train CompositionModel (d128, l3, r3, w128) on Nemotron pretrain datasets in a staged pipeline: pretrain → SFT math → SFT code.

**Architecture:** CompositionModel with layer-0 anchor + 2 looped blocks × 3 rounds = 6 effective depth. MoRRouter assigns per-token recursion depth once. DeepLoop with alpha=sqrt(2N), beta=1/sqrt(8N). SWA window=128 keeps attention O(n×w).

**Tech Stack:** PyTorch CPU, torch.compile, NVIDIA Model-Optimizer SDK, UnicodeTokenizer + PUA special tokens, HuggingFace datasets (offline), YAML dataset config

**Status:** PENDING

**Plan slug:** `2026-11-13_2100-composition-pretrain-plan`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | DONE | 6574c49 |
| 1.1 Verify catalog wiring | DONE | 6574c49 |
| 1.2 Verify CLI args wiring | DONE | 6574c49 |
| 1.3 Add YAML experiment config | DONE | 6574c49 |
| 1.4 Smoke test — build and train | DONE | 6574c49 |
| 2.1 Run pretrain: Formal-Logic (2.1B tokens) | pending | |
| 2.2 Run pretrain: Economics (2.1B tokens) | pending | |
| 2.3 Run pretrain: Multiple-Choice (2.1B tokens) | pending | |
| 2.4 Run pretrain: Unconditional-Algorithmic (2.1B tokens) | pending | |
| 3.1 Run SFT: Nemotron-SFT-Math-v4 (250M tokens) | pending | |
| 3.2 Run SFT: OpenCodeReasoning (250M tokens) | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Current State (as of 2026-11-13 21:00)

### What is DONE:
- **Data pipeline**: YAML dataset config with 9 datasets, lazy loader, `datasets_config.py`
- **Reasoning trace separation**: NVIDIA `prepare_messages_for_chat_template` integrated, 4 modes (native/strip/inline/parse), PUA token wrapping for loss masking
- **Tokenizer**: UnicodeTokenizer with PUA special tokens (14 tokens, U+F0000–U+F000F)
- **HF integration tests**: `test_hf_dataset_integration.py` — 10 tests, all passing offline
- **Reasoning integration tests**: `test_reasoning_integration.py` — 49 tests, all passing
- **CompositionModel**: Fully implemented (296 lines), supports n_rounds/n_experts/re_inject/nope_layers
- **Model registry**: `composition` already registered in `models.py` and `catalog.py`

### Verified model config (d128, l3, r3, w128):
- d_model=128, n_layers=3, n_rounds=3, n_experts=3, window=128
- stored_params: 2,909,572 (2.9M)
- unrolled depth N = 2 × 3 = 6
- alpha = sqrt(12) = 3.4641
- beta = 1/sqrt(48) = 0.1443
- bf16 storage: 5.8 MB, fp32: 11.6 MB

### What is NOT done:
- No explicit d128/l3/r3/w128 layer variant in `LAYER_VARIANTS`
- No training run has executed with CompositionModel + Nemotron datasets
- No experiment YAML config for the staged pipeline
- DataConfig defaults still point to old pretrain settings

---

## Phase 0: Plan Review

**Before any implementation starts**, verify:
1. All file paths exist
2. Line numbers match source
3. No two tasks modify the same file without merge instructions
4. Verification commands work in this environment
5. Code snippets parse
6. Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Code Changes

### Task 1.1: Verify composition model is catalog-wired

**Objective:** Confirm `composition` is in FAMILIES, ARCH_BUILDERS, and MODEL_REGISTRY. No code changes needed.

**Files:**
- Read-only: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/catalog.py`
- Read-only: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/models.py`

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.catalog import trainable_names, family_by_name, ARCH_BUILDERS
assert 'composition' in trainable_names()
f = family_by_name('composition')
assert f.tokenizer == 'unicode'
assert ('composition', 'composition') in ARCH_BUILDERS
print('Composition model already wired in catalog — OK')
"
```

Expected: `Composition model already wired in catalog — OK`

**Constraints:**
- No code changes — just verify

---

### Task 1.2: Verify CLI args wire composition params

**Objective:** Confirm `--n-rounds`, `--n-experts`, `--re-inject` are parsed and threaded through `assemble_model_kwargs`.

**Files:**
- Read-only: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/cli.py`
- Read-only: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/config.py`

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.train.config import assemble_model_kwargs
from tinylab.config import Config
import argparse

args = argparse.Namespace(
    n_rounds=3, n_experts=3, re_inject=True,
    depth_mu=None, depth_sigma=None, depth_lambda=None,
    early_exit=False, exit_threshold=1e-4, exit_patience=2, max_r=64,
    prelude_layers=2, core_blocks=4, loop_r=4, coda_layers=2,
    moe_routing=False, moe_routes=None,
    fp_thresh=1e-4, max_iter=64, training_mode='det',
    stepsize=0.01, stepsize_decay=0.99, decay_patience=3,
    init_std=0.02, fixed_init=False,
    d_model=128, n_layers=3, encoder_layers=None, decoder_layers=None,
    sliding_window=None, readout='tied',
    adaptive_softmax=False, dff=None, window=128,
)
cfg = Config()
kwargs = assemble_model_kwargs(args, cfg)
assert kwargs['n_rounds'] == 3
assert kwargs['n_experts'] == 3
assert kwargs['re_inject'] == True
assert kwargs['d_model'] == 128
assert kwargs['n_layers'] == 3
print('CLI args wire through assemble_model_kwargs — OK')
"
```

Expected: `CLI args wire through assemble_model_kwargs — OK`

**Constraints:**
- No code changes — just verify

---

### Task 1.3: Add YAML experiment config

**Objective:** Create a YAML experiment config that declares the full staged training pipeline (pretrain → SFT math → SFT code).

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d128-l3-r3-w128.yaml`

**Code:**

```yaml
# Experiment: CompositionModel d128 l3 r3 w128
# Pretrain on Nemotron-Specialized-v1.1, then SFT on math + code

model:
  type: composition
  d_model: 128
  n_layers: 3
  n_rounds: 3
  n_experts: 3
  window: 128
  q_heads: 2
  d_head: 64
  kv_heads: 1
  d_state: 32
  d_ff: 512
  vocab_size: 16384
  rms_eps: 1e-6
  rope_base: 10000.0
  readout: tied
  act: relu2

train:
  total_tokens: 8_589_934_592  # 8B tokens (1 epoch pretrain)
  tokens_per_step: 16384
  lr: 0.003
  warmup_steps: 200
  weight_decay: 0.1
  beta1: 0.9
  beta2: 0.95
  grad_clip: 1.0
  dtype: bfloat16
  seed: 0
  log_every: 100
  ckpt_every: 1000
  val_every: 500
  compile: true

data:
  sequence_length: 16384
  data_source: local
  tokenizer: unicode

# Staged pipeline: run in order
pipeline:
  - name: pretrain-formal-logic
    dataset: nemotron-pretrain-formal-logic
    total_tokens: 2_147_483_648  # ~2.1B
    lr: 0.003

  - name: pretrain-economics
    dataset: nemotron-pretrain-economics
    total_tokens: 2_147_483_648
    lr: 0.003

  - name: pretrain-multiple-choice
    dataset: nemotron-pretrain-multiple-choice
    total_tokens: 2_147_483_648
    lr: 0.003

  - name: pretrain-algorithmic
    dataset: nemotron-pretrain-unconditional-algorithmic
    total_tokens: 2_147_483_648
    lr: 0.003

  - name: sft-math
    dataset: nemotron-sft-math-v4
    total_tokens: 268_435_456  # 250M
    lr: 0.0001
    warmup_steps: 100
    weight_decay: 0.0

  - name: sft-code
    dataset: nemotron-sft-math-v4-opencode
    total_tokens: 268_435_456  # 250M
    lr: 0.0001
    warmup_steps: 100
    weight_decay: 0.0
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
import yaml
data = yaml.safe_load(open('experiments/composition-d128-l3-r3-w128.yaml'))
assert data['model']['d_model'] == 128
assert data['model']['n_layers'] == 3
assert data['model']['n_rounds'] == 3
assert data['model']['window'] == 128
assert len(data['pipeline']) == 6
print('YAML experiment config valid — 6 pipeline stages')
"
```

Expected: `YAML experiment config valid — 6 pipeline stages`

**Constraints:**
- Do NOT modify any other file
- Do NOT commit

---

### Task 1.5: Smoke test — build and train

**Objective:** Verify the model builds, forward passes, and a single training step completes without errors.

**Files:**
- Test via terminal command (no file changes)

**Code:** Run a smoke test:

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.config import Config
from tinylab.train.models import build_model, count_params

cfg = Config()
mc = cfg.model.model('composition-d128-l3-r3-w128')
model = build_model(cfg, 'composition', n_rounds=3, n_experts=3, re_inject=True)
stored, trainable = count_params(model)
print(f'Stored: {stored:,}, Trainable: {trainable:,}')

import torch
idx = torch.randint(0, 16384, (1, 256))
mask = torch.ones(1, 256, dtype=torch.bool)
out = model(idx, mask)
print(f'Forward output shape: {out.shape}')
loss = model.full_loss(idx, idx, mask)
print(f'Loss: {loss.item():.4f}')
loss.backward()
print('Backward pass OK')
print('Smoke test passed')
"
```

Expected:
- `Stored: 2,909,572, Trainable: 2,909,572`
- `Forward output shape: torch.Size([1, 256, 16384])` or last-position only
- `Loss: <some float>`
- `Backward pass OK`
- `Smoke test passed`

**Constraints:**
- Do NOT modify any file
- Must complete in under 60 seconds

---

## Phase 2: Training Runs

### Task 2.1: Pretrain — Formal-Logic

**Objective:** Run 2.1B tokens on Nemotron-Pretraining-Specialized-v1.1 / Formal-Logic config.

**Files:**
- No file changes — training via CLI

**Command:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -m tinylab.train.main \
  --model composition \
  --model-type composition-d128-l3-r3-w128 \
  --n-rounds 3 \
  --n-experts 3 \
  --d-model 128 \
  --n-layers 3 \
  --window 128 \
  --seq-len 16384 \
  --total-tokens 2147483648 \
  --lr 0.003 \
  --warmup 200 \
  --dtype bf16 \
  --compile \
  --data-source huggingface \
  --dataset-name nvidia/Nemotron-Pretraining-Specialized-v1.1 \
  --dataset-config Nemotron-Pretraining-Formal-Logic \
  --wandb-offline \
  --log-every 100 \
  --ckpt-every 1000
```

**Verification:** Check wandb offline dir or console output for:
- Loss trending down
- Throughput > 50k tok/s
- No NaN loss

**Constraints:**
- Monitor for mode collapse (top-1 > 90% for 100 steps)
- Save checkpoint every 1000 steps

---

### Task 2.2: Pretrain — Economics

**Objective:** Continue from Formal-Logic checkpoint, train 2.1B tokens on Economics config.

**Command:** Same as 2.1, change `--dataset-config` to `Nemotron-Pretraining-Economics`, add `--resume-from` pointing to last Formal-Logic checkpoint.

---

### Task 2.3: Pretrain — Multiple-Choice

**Objective:** Continue from Economics checkpoint, train 2.1B tokens on Multiple-Choice config.

**Command:** Same as 2.2, change config to `Nemotron-Pretraining-Multiple-Choice`.

---

### Task 2.4: Pretrain — Unconditional-Algorithmic

**Objective:** Continue from Multiple-Choice checkpoint, train 2.1B tokens on Unconditional-Algorithmic config.

**Command:** Same as 2.3, change config to `Nemotron-Pretraining-Unconditional-Algorithmic`.

---

## Phase 3: SFT Pipeline

### Task 3.1: SFT — Nemotron-SFT-Math-v4

**Objective:** Train 250M tokens on math SFT data. Lower LR, no weight decay.

**Command:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -m tinylab.train.main \
  --model composition \
  --model-type composition-d128-l3-r3-w128 \
  --n-rounds 3 \
  --n-experts 3 \
  --d-model 128 \
  --n-layers 3 \
  --window 128 \
  --seq-len 16384 \
  --total-tokens 268435456 \
  --lr 0.0001 \
  --warmup 100 \
  --weight-decay 0.0 \
  --dtype bf16 \
  --compile \
  --data-source huggingface \
  --dataset-name nvidia/Nemotron-SFT-Math-v4 \
  --wandb-offline \
  --log-every 100 \
  --ckpt-every 1000
```

---

### Task 3.2: SFT — OpenCodeReasoning

**Objective:** Train 250M tokens on code reasoning data.

**Command:** Same as 3.1, change `--dataset-name` to `nvidia/OpenCodeReasoning`.

---

## Handoff

After all training runs complete:

1. Collect validation loss curves from W&B
2. Record throughput for each stage
3. Save best checkpoint from each stage
4. Write evaluation script for held-out test data
5. Update wiki with training results
6. Archive this plan to `.hermes/plans/archive/`

---

## Trade-offs

| Choice | Rationale | Risk |
|--------|-----------|------|
| d_model=128 (vs AMX 256) | Smaller = faster training, CompositionModel compensates with recursion depth | May not have enough capacity for 64k context |
| n_layers=3 (vs AMX 6) | Minimum for CompositionModel, 6 effective depths from recursion | Fewer physical layers = less sequential processing |
| Standard CE loss (vs sampled softmax) | 2-3x faster training, sufficient at 1B tokens | May not form copy circuits as well |
| Tied readout throughout | Copy circuits form readily, simpler pipeline | Factorized was used in AMX training |
| 8.5B pretrain tokens (vs AMX 4.91B) | Full dataset, no subsampling | Longer training time |
| No MoE | Eliminates router overhead, simpler | AMX used MoE on linear-attention layers |
| seq_len=16384 (vs 64k target) | Current data pipeline supports 16k reliably | 64k context extension not yet tested |
