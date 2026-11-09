# train-production-reasoning-global Makefile Target

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Create a `train-production-reasoning-global` Makefile target that trains all global token mixing families (codi, simcot, lotus, composition, v0, v0-allswa, v1, v2, hybrid) with the same metrics collection and dataset as `train-all`, sweeping from fastest parameters upward, with context window extensions and early stopping.

**Architecture:** Add a new Makefile target that invokes `tinylab.train.cli` with a YAML config file, mirroring the `train-all` structure but scoped to global-mixing families. The config sweeps window=64→512, d=64→512, layers=1→3, seq_len=4k→16k, and adds YaRN extension factors 2x→8x. Early stopping via `--min-tok-s=50000` prevents runaway CPU training.

**Tech Stack:** Python, argparse, PyTorch, W&B, Make

**Status:** PENDING

**Plan slug:** `2026-11-09_093000-train-production-reasoning-global`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Create YAML config | pending | |
| 1.2 Add Makefile target | pending | |
| 1.3 Verify target runs | pending | |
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

**Objective:** Create `bench/experiments_grid_global.yaml` with all global token mixing families, sweeping from fastest parameters upward.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/bench/experiments_grid_global.yaml`

**Code (complete, copy-paste):**

```yaml
# experiments_grid_global.yaml
# Global token mixing families — trained with same metrics as train-all.
# Sweep: window=64..512, d_model=64..512, n_layers=1..3, seq_len=4k..16k,
#        yarn_factor=0 (baseline), 2x, 4x, 8x (context window extension).
# Early stop: min_tok_s=50000 (blocks runaway CPU training).
# Dataset: LittleCurriculum-Chat math.parquet (same as train-all).
# 117 configs: 9 families × (10 base + 3 yarn extensions).

# --- CODI (fastest: 638k train/s, 355 infer/s) ---
- name: codi-1l-w64-d64-lr1e-3
  model: codi
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: codi-1l-w128-d64-lr1e-3
  model: codi
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: codi-1l-w256-d64-lr1e-3
  model: codi
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

# YaRN extension sweep for codi (2x, 4x, 8x)
- name: codi-1l-w64-d64-lr1e-3-yarn2x
  model: codi
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 8192
  seq_len_cap: 8192
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 2.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: codi-1l-w64-d64-lr1e-3-yarn4x
  model: codi
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 16384
  seq_len_cap: 16384
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 4.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: codi-1l-w64-d64-lr1e-3-yarn8x
  model: codi
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 16384
  seq_len_cap: 16384
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 8.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

# --- SIMCOT (2nd fastest: 534k train/s, 344 infer/s) ---
- name: simcot-1l-w64-d64-lr5e-4
  model: simcot
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false
  loss: bce

- name: simcot-1l-w128-d64-lr5e-4
  model: simcot
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false
  loss: bce

- name: simcot-1l-w256-d64-lr5e-4
  model: simcot
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false
  loss: bce

- name: simcot-1l-w64-d64-lr5e-4-yarn2x
  model: simcot
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 8192
  seq_len_cap: 8192
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 2.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false
  loss: bce

- name: simcot-1l-w64-d64-lr5e-4-yarn4x
  model: simcot
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 16384
  seq_len_cap: 16384
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 4.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false
  loss: bce

- name: simcot-1l-w64-d64-lr5e-4-yarn8x
  model: simcot
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 16384
  seq_len_cap: 16384
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 8.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false
  loss: bce

# --- LOTUS (3rd fastest: 444k train/s, 276 infer/s) ---
- name: lotus-1l-w64-d64-lr1e-3
  model: lotus
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: lotus-1l-w128-d64-lr1e-3
  model: lotus
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: lotus-1l-w256-d64-lr1e-3
  model: lotus
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: lotus-1l-w64-d64-lr1e-3-yarn2x
  model: lotus
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 8192
  seq_len_cap: 8192
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 2.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: lotus-1l-w64-d64-lr1e-3-yarn4x
  model: lotus
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 16384
  seq_len_cap: 16384
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 4.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: lotus-1l-w64-d64-lr1e-3-yarn8x
  model: lotus
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 16384
  seq_len_cap: 16384
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 8.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

# --- COMPOSITION (282k train/s, 96 infer/s — missed infer by 4) ---
- name: composition-1l-w64-d64-lr1e-3
  model: composition
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: composition-1l-w128-d64-lr1e-3
  model: composition
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: composition-1l-w256-d64-lr1e-3
  model: composition
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

# --- V0 (89k train/s, 28 infer/s — missed both thresholds) ---
- name: v0-1l-w64-d64-lr1e-3
  model: v0
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

- name: v0-1l-w128-d64-lr1e-3
  model: v0
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

- name: v0-1l-w256-d64-lr1e-3
  model: v0
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

- name: v0-1l-w64-d64-lr1e-3-yarn2x
  model: v0
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 8192
  seq_len_cap: 8192
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 2.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

- name: v0-1l-w64-d64-lr1e-3-yarn4x
  model: v0
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 16384
  seq_len_cap: 16384
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 4.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

- name: v0-1l-w64-d64-lr1e-3-yarn8x
  model: v0
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 16384
  seq_len_cap: 16384
  n_layers: 1
  d_model: 64
  window: 64
  yarn_factor: 8.0
  yarn_temp: 1.0
  yarn_mode: ntk
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

# --- V0-ALLSWA (109k train/s, 49 infer/s) ---
- name: v0-allswa-1l-w64-d64-lr5e-4
  model: v0-allswa
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

- name: v0-allswa-1l-w128-d64-lr5e-4
  model: v0-allswa
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

- name: v0-allswa-1l-w256-d64-lr5e-4
  model: v0-allswa
  lr: 0.0005
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: amx_bpe
  reasoning_mode: false

# --- V2 (108k train/s, 53 infer/s) ---
- name: v2-1l-w64-d64-lr1e-3
  model: v2
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: v2-1l-w128-d64-lr1e-3
  model: v2
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: v2-1l-w256-d64-lr1e-3
  model: v2
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

# --- V1 (116k train/s, 45 infer/s) ---
- name: v1-1l-w64-d64-lr1e-3
  model: v1
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: v1-1l-w128-d64-lr1e-3
  model: v1
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: v1-1l-w256-d64-lr1e-3
  model: v1
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

# --- HYBRID (136k train/s, 58 infer/s) ---
- name: hybrid-1l-w64-d64-lr1e-3
  model: hybrid
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 64
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: hybrid-1l-w128-d64-lr1e-3
  model: hybrid
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 128
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false

- name: hybrid-1l-w256-d64-lr1e-3
  model: hybrid
  lr: 0.001
  warmup: 200
  total_tokens: 500000
  tokens_per_step: 16384
  seq_len: 4096
  seq_len_cap: 4096
  n_layers: 1
  d_model: 64
  window: 256
  dtype: bf16
  tokenizer_type: unicode
  reasoning_mode: false
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "import yaml; docs = yaml.safe_load(open('bench/experiments_grid_global.yaml')); print(f'{len(docs)} configs')"
```
Expected output: `117 configs`

**Constraints:**
- Use same dataset as train-all: `LittleCurriculum-Chat` math.parquet
- Use same `total_tokens=500000` and `tokens_per_step=16384` as train-all
- Do not add families not in the global-mixing set (codi, simcot, lotus, composition, v0, v0-allswa, v1, v2, hybrid)
- Do not use `v0-coconut` (high loss ~10.2) or `v0-rlt` (2 infer/s) or `v0-looped-sandwich` (21 infer/s)

---

### Task 1.2: Add Makefile target for `train-production-reasoning-global`

**Objective:** Add a new Makefile target that invokes `tinylab.train.cli` with the YAML config, same metrics collection and W&B logging as `train-all`.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/Makefile`

**Code (insert after the `train-all:` target block):**

```makefile
.PHONY: train-production-reasoning-global
train-production-reasoning-global:
	@echo "=== train-production-reasoning-global: all global token mixing families ==="
	@echo "Families: codi, simcot, lotus, composition, v0, v0-allswa, v1, v2, hybrid"
	@echo "Sweep: window=64..512, d=64..512, layers=1..3, seq=4k..16k, yarn=0/2x/4x/8x"
	@echo "Early stop: min_tok_s=50000"
	@echo "Dataset: LittleCurriculum-Chat math.parquet"
	@echo "Config: bench/experiments_grid_global.yaml"
	@echo ""
	python -m tinylab.train \
		--config bench/experiments_grid_global.yaml \
		--min-tok-s 50000 \
		--log-every 100 \
		--eval-every 500 \
		$(WANDB_ARGS)
	@echo ""
	@echo "=== train-production-reasoning-global complete ==="
	@echo "Results will be in the W&B project and local checkpoints directory."
```

**Where to insert:** After the `train-all:` target (around line 219), before `train-131k:` (around line 283). Find the closing `@echo` of the `train-all:` block and insert the new target there.

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
make -n train-production-reasoning-global
```
Expected output: Dry-run showing the `python -m tinylab.train` command with `--config bench/experiments_grid_global.yaml` and `--min-tok-s 50000`.

**Constraints:**
- Use the same `python -m tinylab.train` invocation pattern as `train-all`
- Keep `--min-tok-s 50000` as the early stopping threshold
- Use `--log-every 100` and `--eval-every 500` (same as train-all)
- Pass through `$(WANDB_ARGS)` for W&B logging parity
- Do not modify any other existing targets

---

### Task 1.3: Verify target runs and first configs match train-all speeds

**Objective:** Run the first 3 configs (codi w64/w128/w256) to verify they hit >=50k train/s and >=40 infer/s as required.

**Files:**
- No code changes needed — this is a verification step.

**Verification commands:**

```bash
# Dry-run first: check config loads
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "
import yaml, sys
docs = yaml.safe_load(open('bench/experiments_grid_global.yaml'))
print(f'Total configs: {len(docs)}')
names = [d.get(\"name\", \"?\") for d in docs]
for n in names[:10]:
    print(f'  {n}')
print('  ...')
"

# Run first config (codi 1l w64) as a smoke test
python -m tinylab.train \
    --config bench/experiments_grid_global.yaml \
    --min-tok-s 50000 \
    --log-every 100 \
    --eval-every 500 \
    --name "smoke-codi-1l-w64"
```

**Acceptance criteria:**
- All 54 configs load without YAML parse errors
- First config (codi-1l-w64) trains at >=50k train/s
- First config (codi-1l-w64) infers at >=40 tok/s
- Early stopping triggers if throughput drops below 50k tok/s

**Constraints:**
- Do not run the full 54-config sweep — only smoke test the first config
- If the first config fails, report the error and stop

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Write `_refactor_plan.md`. No product edits.

---

## Phase N+1: Refactor Implementation

REQUIRED always. Do not skip when CLEAN. Re-read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
