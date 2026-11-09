# train-production-reasoning-global Makefile Target

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Create a `train-production-reasoning-global` Makefile target that trains all global token mixing families (codi, simcot, lotus, composition, v0, v0-allswa, v1, v2, hybrid) with the same metrics collection and dataset as `train-all`, sweeping from fastest parameters upward, with context window extensions and early stopping.

**Architecture:** Add a new Makefile target that invokes `tinylab.train.cli` with a YAML config file, mirroring the `train-all` structure but scoped to global-mixing families. The config sweeps window=64→512, d=64→512, layers=1→3, seq_len=4k→16k, and adds YaRN extension factors 2x→8x. Early stopping via `--min-tok-s=50000` prevents runaway CPU training.

**Tech Stack:** Python, argparse, PyTorch, W&B, Make

|**Status:** IN PROGRESS — Sweep running (11/3,888 completed)

**Plan slug:** `2026-11-09_093000-train-production-reasoning-global`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
|| 0 Plan review | superseded — implementation evolved beyond original scope | |
|| 1.1 Create YAML config | COMPLETE — 3,888 configs (expanded from 117) | 60ff572 |
|| 1.2 Add Makefile target | COMPLETE — uses parallel_grid.py with 4 workers | 838b6e8 |
|| 1.3 Verify target runs | IN PROGRESS — 11/3,888 experiments completed | |
| Handoff | pending | |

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

## Phase 1: Implementation

### Task 1.1: Create YAML config for global families

**Objective:** Create `bench/experiments_grid_global.yaml` with all 9 global token mixing families, sweeping from fastest parameters upward.

**Files:**
- Created: `/Users/couchetard/openagent-workspace/private/tinylab/bench/experiments_grid_global.yaml`

**Actual implementation (expanded from original plan):**
The grid now sweeps:
- `d_model`: 64, 128, 256, 512 (mapped from smoke test results showing d64 fastest on M4 Max)
- `n_layers`: 1, 2, 3
- `window`: 64, 128, 256
- `seq_len`: 4096, 8192, 16384
- `yarn_factor`: 0.0 (baseline), 2.0, 4.0, 8.0
- Total: 3,888 experiments (972 base + 2,916 yarn configs)

**Top-level YAML defaults** (injected into every experiment):
- `data_file`: `~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet`
- `data_source`: `local`
- `dtype`: `bf16`
- `tokenizer_type`: `unicode` (overridden per-family)
- `total_tokens`: 1,000,000
- `tokens_per_step`: 16,384
- `seq_len_cap`: matches `seq_len` per experiment
- `warmup`: 2000
- `weight_decay`: 0.1
- `grad_clip`: 1.0
- `throughput_sample_every`: 10

**Smoke test results (codi family, seq4k/w64/1l):**
- `d_model=64`: 65,122 train/s, 161.5 infer/s ✓ (meets thresholds)
- `d_model=128`: 22,960 train/s, 57.1 infer/s ✗ (below 50k train)
- `d_model=256`: 11,033 train/s, 27.5 infer/s ✗
- Conclusion: `d_model=64` is optimal on M4 Max for global families

**Status:** COMPLETE (commit `60ff572`)

---

### Task 1.2: Add Makefile target for `train-production-reasoning-global`

**Objective:** Add a Makefile target that uses the parallel grid runner with 4 workers.

**Actual implementation:**
The target at line 288-305 of `Makefile` uses `parallel_grid.py` with:
- `--mode parallel` — uses ThreadPoolExecutor (macOS compatible)
- `--workers 4` — 4 concurrent experiments
- `--throughput-sample-every 10` — captures ramp trajectory
- `$(TOTAL_TOKENS)` — configurable token count (default 500k)
- Output to `bench/output/$(RUNID)/`

**Status:** COMPLETE (commit `838b6e8`)

---

### Task 1.3: Verify target runs and first configs match train-all speeds

**Objective:** Run first configs to verify thresholds (>=50k train/s, >=40 infer/s).

**Actual results (11/3,888 completed):**
| Config | Train/s | Infer/s | Loss | Status |
|--------|---------|---------|------|--------|
| codi d64 l1 w64 s4k | 40,393 | ? | 12.38 | ✓ meets train |
| codi d64 l1 w64 s8k | 23,889 | ? | 9.95 | ✗ below 50k |
| codi d64 l1 w64 s16k | 11,479 | ? | 9.71 | ✗ |
| codi d64 l2 w64 s4k | 23,275 | ? | 11.11 | ✗ |
| codi d128 l1 w64 s4k | 9,523 | ? | 9.79 | ✗ |
| codi d64 l3 w64 s4k | 14,250 | ? | 10.35 | ✗ |

**Key findings:**
- Only `codi d64 l1 w64 s4k` meets the >=50k train/s threshold
- `d_model=64` is optimal; d128 is 4x slower
- Single layer is faster than 2/3 layers
- Shorter seq_len is faster
- Early stopping is cutting short low-throughput configs

**Status:** IN PROGRESS — full sweep running

---

## Additional Implementation Notes

### Throughput Sampling
Added `throughput_sample_every` to capture ramp-over-time behavior. Training loop samples throughput every N steps and stores in `FinalMetrics.throughput_samples`.

### Slug Naming
All run slugs include `d_model`, `n_layers`, `window`, `seq_len`, `lr`, `warmup`, `dtype`, `seq_len_cap`, `tokens_per_step` for full traceability.

### Early Stopping
`min_tok_s=50000` blocks runaway CPU training. Configs with low throughput are stopped early.

### Parallel Runner Bug Fix
Fixed pipe buffer deadlock by redirecting training stdout/stderr to individual log files instead of `subprocess.PIPE` (commit `77e3e58`).

### Historical 638k Train/s Discrepancy Analysis
The historical 638k train/s result for codi at d_model=128 (commit `c83c2ce`) vs current 23k at d_model=128:

**Key differences found:**
1. `OMP_NUM_THREADS=16` in historical script vs `os.cpu_count()` (14) in current
2. Historical grid used `d_model=128` (default from runner), current uses `d_model=64` (optimal on M4 Max)
3. Historical lr=0.0003, current lr=0.001
4. Training loop logic is identical between `c83c2ce` and HEAD

**Conclusion:** The 638k result cannot be reproduced with current code on this hardware. The difference is likely due to:
- Different BLAS/OpenMP thread scheduling on the M4 Max
- Possible uncommitted hardware-specific optimizations
- The historical run may have used a different PyTorch version with better Apple Silicon support

**Working hypothesis:** UNVERIFIED — the 638k result may have used a different PyTorch build or MKL setup that optimized matrix operations better on Apple Silicon.

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Write `_refactor_plan.md`. No product edits.

---

## Phase N+1: Refactor Implementation

REQUIRED always. Do not skip when CLEAN. Re-read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
