# Composition VSL Ramp Config Fixes

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Fix the `composition-d256-l3-r3-w128-ramp.yaml` config and `main.py` pipeline handling so the VSL ramp training uses the correct tokenizer, capped learning rate, percentage-based warmup, recompiled graphs per phase, and sensible validation frequency.

**Architecture:** One YAML config change (`experiments/composition-d256-l3-r3-w128-ramp.yaml`) and two code changes in `tinylab/train/main.py` (warmup-percentage logic in `_train_pipeline` and compile-recompile per seq_len phase).

**Tech Stack:** Python, PyYAML (config format), torch.compile

|**Status:** IN PROGRESS (Phases 0-4 done, Phase 5 pending)

**Plan slug:** `2026-11-17_120000-composition-vsl-ramp-fixes`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | done | |
| 0.1 Ensure unicode tokenizer in config | done | |
| 1 Cap max LR to 0.001 | done | |
| 2 Warmup as percentage of total_steps | done | |
| 3 Recompile torch.compile per seq_len phase | done | |
| 4 Fix val_every and comments | done | |
| 5 Verification | pending | |

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/[PLAN_SLUG]_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Task 0.1 — Ensure unicode tokenizer in config

**Objective:** Add `tokenizer: unicode` to the data section of the ramp config so it matches the non-ramp config and is explicit.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`

**Code (complete, copy-paste):**

Find the data section in the YAML (lines 40-41):
```yaml
data:
  sequence_length: 8192
  data_source: huggingface
```

Replace with:
```yaml
data:
  sequence_length: 8192
  data_source: huggingface
  tokenizer: unicode
```

**Verification:** `grep -n tokenizer experiments/composition-d256-l3-r3-w128-ramp.yaml` should show line with `tokenizer: unicode`

**Constraints:** Do not change any other config values in this task.

---

## Phase 2: Task 1 — Cap max LR to 0.001

**Objective:** Change all pretrain pipeline stages from `lr: 0.003` to `lr: 0.001`. The train-level `lr: 0.001` is already correct; only the stage overrides need fixing.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`

**Code (complete, copy-paste):**

Use a global replace: change every `lr: 0.003` to `lr: 0.001` in the pipeline section. The SFT stages already use `lr: 0.0001` and must not be affected.

The pretrain stages (lines 48-93) each have `lr: 0.003`. Replace all 16 occurrences.

**Verification:** `grep 'lr:' experiments/composition-d256-l3-r3-w128-ramp.yaml` should show `lr: 0.001` for all pretrain stages, `lr: 0.0001` for SFT stages, and `lr: 0.001` in the train section.

**Constraints:** Do not change SFT stage lr values (0.0001). Do not change train-level lr.

---

## Phase 3: Task 2 — Warmup as percentage of total_steps

**Objective:** Replace the absolute `warmup_steps: 200` with percentage-based warmup. The code must compute warmup_steps as a percentage of total_steps at runtime. This fixes the issue where 200 steps = 52% of training at 64k seq_len (381 steps).

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/main.py`
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`

**Approach:** Add a new config field `warmup_pct` (float, e.g. 0.05 = 5%) to the train section. In `_train_pipeline`, after computing `total_steps`, compute `warmup_steps = max(1, int(warmup_pct * total_steps))`. Keep `warmup_steps` as fallback for backward compatibility.

**Step 2a — YAML change:**

In the train section of the ramp config, replace `warmup_steps: 200` with `warmup_pct: 0.05` (5% warmup). For SFT stages, keep `warmup_pct: 0.05` as well (will compute to ~76 steps at 64k/100M).

**Step 2b — Code change in `_train_pipeline` (around line 668):**

Add warmup_pct handling after the existing stage-level overrides. After line 673 (warmup_steps override), add:

```python
# Percentage-based warmup: overrides warmup_steps if both are set
if "warmup_pct" in stage:
    pct = stage["warmup_pct"]
    total_steps = stage_config.train.total_tokens // stage_config.data.sequence_length
    pct_warmup = max(1, int(pct * total_steps))
    object.__setattr__(stage_config.optim, "warmup_steps", pct_warmup)
elif "warmup_pct" in exp.get("train", {}):
    pct = exp["train"]["warmup_pct"]
    total_steps = stage_config.train.total_tokens // stage_config.data.sequence_length
    pct_warmup = max(1, int(pct * total_steps))
    object.__setattr__(stage_config.optim, "warmup_steps", pct_warmup)
```

This logic goes after the existing `warmup_steps` override (line 672-673) but before the sequence_length override, so warmup_pct can override warmup_steps when both are present.

**Verification:** At 64k seq_len, 25M tokens: total_steps = 381, warmup_pct=0.05 → warmup_steps=19 (5% instead of 200 = 52%).

**Constraints:** Keep backward compatibility — if only `warmup_steps` is set (no `warmup_pct`), use the absolute value as before. Do not change the CosineWarmupScheduler class.

---

## Phase 4: Task 3 — Recompile torch.compile per seq_len phase

**Objective:** When `--compile` is active, recompile the torch.compile graph at the beginning of each pipeline stage. The current code compiles with a 256-token warmup input, which is fixed at `dynamic=False`. At 64k seq_len, this means the compiled graph was built for 256 tokens, not the actual training length.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/main.py`

**Code:**

In `_train_stage`, find the torch.compile warmup block (lines 987-995). Replace the fixed 256-token warmup with a seq_len-aware warmup:

```python
# torch.compile
if args.compile:
    print("torch.compile: ON (mode=reduce-overhead)")
    model.enable_compile(mode="reduce-overhead")
    # Warmup uses the training sequence length so the compiled graph
    # is correct for the actual training context size.
    warmup_seq = config.data.sequence_length
    warmup_input = torch.randint(0, model_vocab_size, (1, warmup_seq), device=device)
    warmup_target = torch.randint(0, model_vocab_size, (1, warmup_seq), device=device)
    with torch.autocast(device_type="cpu", dtype=amp_dtype) if use_amp else contextlib.nullcontext():
        loss = model.compiled_loss(warmup_input, warmup_target, None, use_checkpointing=use_cp)
        loss.backward()
    print(f"torch.compile warmup: done (seq_len={warmup_seq})")
```

**Verification:** The log output should show `torch.compile warmup: done (seq_len=8192)` for phase 1, `(seq_len=16384)` for phase 2, etc.

**Constraints:** Do not change `dynamic=False` in the compile call. The recompilation happens naturally because `_train_stage` calls `enable_compile()` fresh each stage (which creates new compiled functions).

---

## Phase 5: Task 4 — Fix val_every and comments

**Objective:** Fix the validation frequency for the 64k pretrain stages (381 total steps, val_every=200 means only 1-2 validation runs). Also fix the total tokens comment in the Makefile echo.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/Makefile`

**Step 4a — YAML change:**

In the train section, change `val_every: 200` to `val_every: 50`. This gives ~6 validation runs per 8k stage (3056 steps), ~3 per 16k stage (1528 steps), ~1 per 32k stage (764 steps), and ~1 per 64k stage (381 steps). Better than 1-2 at val_every=200 for the 64k stages.

**Step 4b — Makefile change:**

In the `train-composition-vsl-ramp` target echo (around line 912), change:
```
@echo "=== Running composition VSL ramp: 4-phase seq_len sweep (8k -> 64k) ==="
@echo "=== Total: 630M tokens ==="
```
to:
```
@echo "=== Running composition VSL ramp: 4-phase seq_len sweep (8k -> 64k) ==="
@echo "=== Total: 600M tokens (16 pretrain x 25M + 2 SFT x 100M) ==="
```

**Verification:** `grep -A2 'train-composition-vsl-ramp' Makefile` should show the corrected total.

**Constraints:** Do not change any other Makefile targets.

---

## Phase 6: Verification

**Objective:** Run pytest to verify no regressions, then verify the config parses correctly.

**Commands:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "
import yaml, sys
cfg = yaml.safe_load(open('experiments/composition-d256-l3-r3-w128-ramp.yaml'))
train = cfg['train']
pipeline = cfg['pipeline']
print(f'train.lr = {train[\"lr\"]}')
print(f'train.warmup_pct = {train.get(\"warmup_pct\", \"NOT SET\")}')
print(f'train.val_every = {train[\"val_every\"]}')
print(f'train.tokenizer in data = {\"tokenizer\" in cfg[\"data\"]}')
print(f'Pipeline stages: {len(pipeline)}')
pretrain_lr = set()
sft_lr = set()
for s in pipeline:
    if 'pretrain' in s['name']:
        pretrain_lr.add(s['lr'])
    elif 'sft' in s['name']:
        sft_lr.add(s['lr'])
print(f'Pretrain LR values: {pretrain_lr}')
print(f'SFT LR values: {sft_lr}')
print('Config parses OK')
"
```

**Expected output:**
```
train.lr = 0.001
train.warmup_pct = 0.05
train.val_every = 50
train.tokenizer in data = True
Pipeline stages: 18
Pretrain LR values: {0.001}
SFT LR values: {0.0001}
Config parses OK
```

**Constraints:** Do not run training — only verify config correctness and that the code paths exist.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
