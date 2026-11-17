# Fix train-composition-vsl-ramp Config and Code

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Fix the composition VSL ramp config and training code to address optimizer state loading, warmup consistency, dataset variety, smoke test token reduction, and code bugs.

**Architecture:** The VSL ramp runs 18 pipeline stages (16 pretrain + 2 SFT) across 4 sequence lengths (8k→16k→32k→64k) with hard jumps. The config lives in `experiments/composition-d256-l3-r3-w128-ramp.yaml`. The training code lives in `tinylab/train/main.py`. Key issues: SFT uses absolute warmup_steps instead of warmup_pct, weight_decay=0.0 is suspicious, datasets are the same 4 subsets repeated 4x (once per seq length), and token count needs a 10x reduction for a smoke test.

**Tech Stack:** Python, YAML, PyTorch

**Status:** PENDING

**Plan slug:** `2026-11-17_1700-train-composition-vsl-ramp-fixes`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab`

**Parent plan:** none

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Fix warmup_pct for SFT stages | pending | |
| 1.2 Fix SFT weight_decay | pending | |
| 1.3 Fix token count comment | pending | |
| 1.4 Reduce tokens for smoke test | pending | |
| 1.5 Switch datasets to varied subsets | pending | |
| 2.0 Code bug fixes in main.py | pending | |
| 3.0 Verify | pending | |

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/2026-11-17_1700-train-composition-vsl-ramp-fixes_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Config Fixes

### Task 1.1: Fix warmup_pct for SFT stages

**Objective:** Change SFT stages 17-18 from absolute `warmup_steps: 100` to `warmup_pct: 0.05` for consistent calculation across all stages.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`

**Code (complete, copy-paste):**

Replace in YAML:
```yaml
      warmup_steps: 100
```
→
```yaml
      warmup_pct: 0.05
```

(Both stage 17 and stage 18 SFT entries)

**Verification:** `grep -n 'warmup' experiments/composition-d256-l3-r3-w128-ramp.yaml` — all warmup lines should use `warmup_pct`, none should use `warmup_steps`.

**Constraints:** Do not change pretrain stage warmup. Only change SFT stages 17 and 18.

---

### Task 1.2: Fix SFT weight_decay

**Objective:** Set SFT weight_decay to `0.01` instead of `0.0`. Research shows SFT typically uses weight_decay between 0.01-0.1 to prevent catastrophic forgetting during fine-tuning. Setting it to 0.0 with no regularization at 64k context over 100M tokens risks overfitting.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`

**Code (complete, copy-paste):**

Replace in YAML:
```yaml
      weight_decay: 0.0
```
→
```yaml
      weight_decay: 0.01
```

(Both stage 17 and stage 18 SFT entries)

**Verification:** `grep -n 'weight_decay' experiments/composition-d256-l3-r3-w128-ramp.yaml` — pretrain stages should have 0.1, SFT stages should have 0.01.

**Constraints:** Do not change pretrain stage weight_decay (keep at 0.1).

---

### Task 1.3: Fix token count comment

**Objective:** Fix the YAML comment that says "630M tokens" to say "600M tokens" (16×25M + 2×100M = 600M).

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`

**Code (complete, copy-paste):**

Replace:
```yaml
# VSL ramp: 18 stages, 8k→16k→32k→64k, 4 datasets per level (630M tokens)
```
→
```yaml
# VSL ramp: 18 stages, 8k→16k→32k→64k, 4 datasets per level (600M tokens)
```

**Verification:** `head -1 experiments/composition-d256-l3-r3-w128-ramp.yaml` should say 600M.

---

### Task 1.4: Reduce tokens for smoke test

**Objective:** Reduce total tokens by 10x so the full 18-stage pipeline can run through quickly, verifying checkpoint loading between stages. Pretrain stages: 2.5M tokens each (was 25M). SFT stages: 10M tokens each (was 100M). Total: 60M tokens.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`

**Code (complete, copy-paste):**

Replace all `total_tokens: 25000000` → `total_tokens: 2500000`
Replace all `total_tokens: 100000000` → `total_tokens: 10000000`

Update the comment:
```yaml
# VSL ramp: 18 stages, 8k→16k→32k→64k, 4 datasets per level (600M tokens)
```
→
```yaml
# VSL ramp: 18 stages, 8k→16k→32k→64k, 4 datasets per level (60M tokens — smoke test)
```

**Verification:** `grep 'total_tokens' experiments/composition-d256-l3-r3-w128-ramp.yaml` — should show 2500000 (x16) and 10000000 (x2).

**Constraints:** This is a smoke test config. If the user wants the full 600M version, we should create a separate file or add a Makefile target override. For now, modify in place.

---

### Task 1.5: Switch datasets to varied subsets

**Objective:** Instead of training the same 4 Nemotron subsets at all 4 sequence lengths (repeating each 4x), use distinct dataset subsets per phase. This follows the ProLong finding that "only-long-data hurts" — each phase should see fresh data, not recycled data.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml`

**Current structure:** Each pretrain phase uses the same 4 dataset keys (nemotron-pretrain-formal-logic-v4, nemotron-pretrain-quantitative-reasoning-v4, nemotron-pretrain-science-v4, nemotron-pretrain-symbolic-manipulation-v4) at all 4 sequence lengths.

**Proposed structure:** Assign unique dataset subsets per phase group. The Nemotron datasets have 4 subsets each. Instead of 4x reuse, use a rotation pattern:

| Phase group | Seq len | Datasets used |
|---|---|---|
| 1 (stages 1-4) | 8,192 | formal-logic-v4, quantitative-reasoning-v4 |
| 2 (stages 5-8) | 16,384 | science-v4, symbolic-manipulation-v4 |
| 3 (stages 9-12) | 32,768 | formal-logic-v4 + science-v4 |
| 4 (stages 13-16) | 65,536 | quantitative-reasoning-v4 + symbolic-manipulation-v4 |
| SFT 17 | 65,536 | nemotron-sft-math-v4 |
| SFT 18 | 65,536 | nemotron-sft-math-v4-opencode |

Each dataset key gets used exactly twice across the 16 pretrain stages. The SFT stages remain unchanged (they need the full SFT datasets).

**Code (complete, copy-paste):**

Replace the pretrain dataset assignments in the pipeline section. For stages 1-4 (8k), replace the dataset key with:
```yaml
      dataset: nemotron-pretrain-formal-logic-v4
```

For stages 5-8 (16k):
```yaml
      dataset: nemotron-pretrain-science-v4
```

For stages 9-12 (32k):
```yaml
      dataset: nemotron-pretrain-formal-logic-v4
```

For stages 13-16 (64k):
```yaml
      dataset: nemotron-pretrain-quantitative-reasoning-v4
```

**Verification:** Each dataset key should appear exactly twice in the pretrain section.

**Constraints:** Do not change SFT dataset assignments. Keep the same dataset keys, just rotate which one is used per phase group.

---

## Phase 2: Code Bug Fixes

### Task 2.0: Verify optimizer state loading in _train_stage

**Objective:** Confirm the optimizer state loading mechanism works correctly for the VSL ramp.

**Findings from source review (main.py):**

1. **Lines 782-803:** The code reads `resume_step`, `resume_tokens_seen`, `resume_best_val_loss` from the checkpoint but does NOT load the optimizer state here. The actual optimizer state load happens at lines 924-933, which is AFTER the optimizer is instantiated (line 917-922).

2. **Lines 924-933:** The optimizer state is loaded AFTER the optimizer is created: `optimizer.load_state_dict(ckpt["optimizer_state"])`. This is correct — AdamW needs to exist before `load_state_dict()` can be called.

3. **Lines 940-944:** The scheduler is created fresh with `warmup_steps=config.optim.warmup_steps` and `total_steps=total_steps`. This is the CORRECT behavior for stage-boundary LR reset — each stage gets its own fresh cosine schedule.

4. **Lines 799-803:** The `resume_step` and `resume_tokens_seen` are extracted but only used for logging. They are NOT passed to the scheduler. This is by design for the VSL ramp — each stage has its own W&B run and fresh scheduler.

**Verdict:** The optimizer state loading works correctly for the VSL ramp use case. Each stage:
- Loads the model weights from the previous stage's checkpoint (line 791)
- Loads the optimizer state (line 930) — so AdamW momentum buffers are preserved
- Creates a FRESH scheduler for the new stage (lines 940-944) — correct for LR reset

No code changes needed in main.py. The wiki guidance on "reset LR schedule at stage boundaries" (line 99) is already implemented. The optimizer state IS loaded from the checkpoint (line 930).

**Files:** No changes needed.

**Verification:** Run `grep -A5 'optimizer.load_state_dict' tinylab/train/main.py` to confirm optimizer state loading.

**Constraints:** Document this finding in the review notes so the user knows the mechanism works.

---

## Phase 3: Verify

### Task 3.0: Verify YAML syntax and Makefile target

**Objective:** Verify the modified YAML file is valid and the Makefile target still references the correct config.

**Verification commands:**
```bash
python -c "import yaml; yaml.safe_load(open('experiments/composition-d256-l3-r3-w128-ramp.yaml'))" && echo "YAML OK"
grep 'composition-vsl-ramp' Makefile | head -5
```

**Constraints:** Do not run training. Only verify YAML syntax and Makefile references.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies YAML syntax then commits.
