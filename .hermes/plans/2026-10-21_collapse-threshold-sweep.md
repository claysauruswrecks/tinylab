# Collapse Threshold Sweep

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Find the collapse threshold for Codi and v0 AMX architectures by sweeping 3 vs 6 layers at d_model=256, running to 100M tokens with early stopping if throughput drops below 10k tok/s.

**Architecture:** Run 4 training experiments serially (Codi 3L, Codi 6L, v0 3L, v0 6L) at d_model=256, d_state=32, window=256, seq_len=4096. Each runs 100M tokens (~61K steps). Monitor throughput every 5 minutes during the first 5 minutes of each run; if avg throughput < 10k tok/s, kill the run. Compare validation loss at the 20M checkpoint (already known) and 100M checkpoint to determine if the 3L→6L gap widens or stabilizes.

**Tech Stack:** Python, uv, m2r training pipeline, wandb offline

**Status:** PENDING

**Plan slug:** `collapse-threshold-sweep`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Create sweep config | pending | |
| 1.2 Build monitoring script | pending | |
| 1.3 Run Codi 3L (100M) | pending | |
| 1.4 Run Codi 6L (100M) | pending | |
| 1.5 Run v0 3L (100M) | pending | |
| 1.6 Run v0 6L (100M) | pending | |
| 2 Results compilation | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual training command format from the most recent AMX runs (check `m2r/bench/output/amx_run.log` and `m2r/bench/output/grid_run.log`)
2. Verify the monitoring script logic against the training process output format
3. Confirm the early stopping threshold logic is sound
4. Write `.hermes/plans/collapse-threshold-sweep_review_notes.md`

**Review criteria:**
- [ ] Training command format matches recent successful runs
- [ ] Monitoring script can parse actual log output
- [ ] Early stopping kills the correct process
- [ ] Config format matches existing grid configs
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Implementation

### Task 1.1: Create sweep config

**Objective:** Add 4 new experiment configs to a focused YAML file for the collapse threshold sweep.

**Files:**
- Create: `m2r/bench/experiments_collapse_sweep.yaml`

**Config details (4 experiments):**

| Name | Model | Layers | d_model | d_state | window | seq_len | total_tokens | lr | warmup |
|------|-------|--------|---------|---------|--------|---------|--------------|-----|--------|
| codi-3l-256d-100m | codi | 3 | 256 | 32 | 256 | 4096 | 100000000 | 0.0003 | 2000 |
| codi-6l-256d-100m | codi | 6 | 256 | 32 | 256 | 4096 | 100000000 | 0.0003 | 2000 |
| v0-3l-256d-100m | v0 | 3 | 256 | 32 | 256 | 4096 | 100000000 | 0.0003 | 2000 |
| v0-6l-256d-100m | v0 | 6 | 256 | 32 | 256 | 4096 | 100000000 | 0.0003 | 2000 |

All configs use the same data source: `~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet`

Use `wandb_offline: true`, `grad_clip: 1.0`, `weight_decay: 0.1`.

**Verification:** `python -c "import yaml; yaml.safe_load(open('m2r/bench/experiments_collapse_sweep.yaml'))"` — no exception.

**Constraints:** Do not modify `experiments_grid_all.yaml`. Use a separate file. Match the exact field names from existing configs.

---

### Task 1.2: Build monitoring script

**Objective:** Create a script that monitors a running training process and checks average throughput over the first 5 minutes. If avg < 10k tok/s, kill the process.

**Files:**
- Create: `m2r/bench/run_sweep.sh` — wrapper script that:
  1. Launches each experiment from the sweep config serially
  2. For each experiment, starts the training process
  3. Spawns a background monitor that:
     - Reads the training log every 30 seconds
     - Extracts tokens/s from loss lines (format: `[loss=X.XXXX]` followed by throughput info, or parse from `tok/s` in log output)
     - After 5 minutes, calculates average throughput
     - If avg < 10000 tok/s, sends `kill` signal to the training process
     - Logs the decision (early stop vs normal completion)
  4. Captures full log to `bench/output/collapse_sweep/{exp_name}/run.log`
  5. Writes a results JSON with: status (success/early_stop/failed), steps, final_loss, avg_throughput_5min, total_tokens

**Monitoring approach:**
- Parse the training stdout for throughput numbers. The training script outputs lines like:
  `[loss=2.7670]` followed by `[total_input_tokens=... | ...]`
- Also check for any `tok/s` or `throughput` mentions in the output
- If no throughput metric is found in the output, use step count × seq_len / elapsed_time as a fallback
- The monitor should run for 5 minutes then exit (no further monitoring after that)

**Verification:** Run the script in dry-run mode (no actual training) to verify it parses log format correctly.

**Constraints:** The monitor must not interfere with the training process. Use non-blocking reads. Kill with SIGTERM first, then SIGKILL after 10s if needed.

---

### Task 1.3: Run Codi 3L (100M tokens)

**Objective:** Launch the first experiment and monitor it.

**Command:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r
PYTHONPATH=.. uv run -m m2r.train \
  --wandb-offline \
  --seq-len 4096 \
  --total-tokens 100000000 \
  --lr 0.0003 \
  --warmup 2000 \
  --weight-decay 0.1 \
  --grad-clip 1.0 \
  --tokenizer-type unicode \
  --model codi \
  --wandb-project m2r-collapse-sweep-20261021 \
  --wandb-dir wandb-data \
  --wandb-run-name codi-3l-256d-100m \
  --data-source local \
  --data-file ~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet \
  --d-model 256 \
  --d-state 32 \
  --n-layers 3 \
  --window 256 \
  2>&1 | tee bench/output/collapse_sweep/codi-3l-256d-100m/run.log
```

**Monitoring:** Start the monitor in parallel. After 5 minutes, check avg throughput. If < 10k tok/s, kill.

**Verification:** Process exits cleanly. Check for checkpoint file in `m2r/checkpoints/`.

---

### Task 1.4: Run Codi 6L (100M tokens)

**Objective:** Launch the second experiment. Same config as 1.3 but `--n-layers 6`.

**Verification:** Same as 1.3.

---

### Task 1.5: Run v0 3L (100M tokens)

**Objective:** Launch the third experiment. Use `--model v0 --n-layers 3`.

**Verification:** Same as 1.3.

---

### Task 1.6: Run v0 6L (100M tokens)

**Objective:** Launch the fourth experiment. Use `--model v0 --n-layers 6`.

**Verification:** Same as 1.3.

---

## Phase 2: Results Compilation

**Objective:** Compile all 4 results into a comparison table and update the wiki log.

**Files:**
- Update: `wiki/log.md` — append collapse threshold sweep results
- Create: `wiki/concepts/collapse-threshold-results.md` — detailed analysis

**Analysis to include:**
1. Val loss at 20M (from previous runs) vs val loss at 100M
2. Is the 3L→6L gap widening, stable, or narrowing?
3. Does v0 AMX show the same pattern as Codi?
4. Throughput comparison across architectures
5. Early stop events (if any)
6. Estimated collapse threshold per architecture

**Verification:** Read back the wiki page to confirm it renders correctly.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Verify all 4 experiments completed or were early-stopped with clear logs.
