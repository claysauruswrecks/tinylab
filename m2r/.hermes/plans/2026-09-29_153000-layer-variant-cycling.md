# Layer Variant Cycling Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Add layer variant cycling for v1 and v2 models, and architecture sweeps for specialized models (lotus, codi, simcot, composition) to the training grid.

**Architecture:** Extend `experiments_grid_all.yaml` with new experiments that sweep v1/v2 hyperparameters (d_model, n_layers, d_state, window, act) and specialized model variants (n_layers, d_model, d_ff). The `build_train_args` in `launch.py` already passes arbitrary override fields, so no code changes needed for the grid.

**Tech Stack:** Python, YAML, m2r training pipeline

---

## Task 1: Add v1 layer variant experiments

**Objective:** Create experiments that sweep v1's configurable parameters (d_model, n_layers, d_state, window, act, d_ff).

**Files:**
- Modify: `m2r/bench/experiments_grid_all.yaml`
- Test: `m2r/m2r/config.py`, `m2r/m2r/model/v1/core.py`

**Step 1: Identify v1's tunable parameters**

Read `m2r/m2r/model/v1/core.py` to confirm V1Config fields:
- `d_model`: hidden dimension (default 256)
- `n_layers`: number of layers (default 6)
- `d_state`: state dimension for linear attention (default 16)
- `window`: sliding window size (default 512)
- `d_ff`: feed-forward dimension (default 1024)
- `act`: activation function (default "silu")
- `q_heads`, `kv_heads`: attention heads
- `layer_types`: layer type sequence

**Step 2: Add v1 experiments to grid**

Add these v1 experiments to `experiments_grid_all.yaml`:

```yaml
# V1 variants - layer/architecture sweeps
- name: v1-small
  model: v1
  d_model: 128
  n_layers: 4
  d_state: 16
  window: 256
  d_ff: 512

- name: v1-medium
  model: v1
  d_model: 256
  n_layers: 6
  d_state: 32
  window: 512
  d_ff: 1024

- name: v1-large
  model: v1
  d_model: 512
  n_layers: 8
  d_state: 64
  window: 512
  d_ff: 2048

- name: v1-swa-only
  model: v1
  d_model: 256
  n_layers: 6
  layer_types: [swa, swa, swa, swa, swa, swa]

- name: v1-lin-only
  model: v1
  d_model: 256
  n_layers: 6
  layer_types: [lin, lin, lin, lin, lin, lin]

- name: v1-act-gelu
  model: v1
  d_model: 256
  n_layers: 6
  act: gelu

- name: v1-act-relu
  model: v1
  d_model: 256
  n_layers: 6
  act: relu
```

**Step 3: Verify**

Run: `make dry-run` and confirm all v1 experiments appear with correct model name and override fields.

**Step 4: Commit**

```bash
git add m2r/bench/experiments_grid_all.yaml
git commit -m "feat: add v1 layer variant experiments to training grid"
```

---

## Task 2: Add v2 layer variant experiments

**Objective:** Create experiments that sweep v2's configurable parameters (d_model, n_layers, d_state).

**Files:**
- Modify: `m2r/bench/experiments_grid_all.yaml`
- Test: `m2r/m2r/model/core.py` (V2Model class at line 626)

**Step 1: Identify v2's tunable parameters**

Read `m2r/m2r/model/core.py` lines 626-650 to confirm V2Model:
- Uses `LinearAttentionBlock` for all layers (no SWA option)
- `d_model`: hidden dimension (default 256)
- `n_layers`: number of layers (default 6)
- `d_state`: state dimension for linear attention (from ModelConfig, default 16)
- `q_heads`: attention heads (from ModelConfig)
- `d_ff`: feed-forward dimension (from ModelConfig, default 1024)

**Step 2: Add v2 experiments to grid**

Add these v2 experiments to `experiments_grid_all.yaml`:

```yaml
# V2 variants - all-linear attention, layer/dim sweeps
- name: v2-small
  model: v2
  d_model: 128
  n_layers: 4
  d_state: 16
  d_ff: 512

- name: v2-medium
  model: v2
  d_model: 256
  n_layers: 6
  d_state: 32
  d_ff: 1024

- name: v2-large
  model: v2
  d_model: 512
  n_layers: 8
  d_state: 64
  d_ff: 2048

- name: v2-deep
  model: v2
  d_model: 256
  n_layers: 12
  d_state: 32
  d_ff: 1024
```

**Step 3: Verify**

Run: `make dry-run` and confirm all v2 experiments appear with correct model name and override fields.

**Step 4: Commit**

```bash
git add m2r/bench/experiments_grid_all.yaml
git commit -m "feat: add v2 layer variant experiments to training grid"
```

---

## Task 3: Add specialized model architecture sweeps

**Objective:** Create experiments that sweep specialized model (lotus, codi, simcot, composition) hyperparameters.

**Files:**
- Modify: `m2r/bench/experiments_grid_all.yaml`
- Test: `m2r/m2r/model/lotus_model.py`, `m2r/m2r/model/codi_model.py`, `m2r/m2r/model/simcot_model.py`, `m2r/m2r/model/composition_model.py`

**Step 1: Identify specialized model tunable parameters**

Read each specialized model's `__init__` to confirm their parameters:
- **lotus**: `d_model`, `n_layers`, `n_heads`, `d_ff`, `max_seq_len` — SWA-based chain architecture
- **codi**: `d_model`, `n_layers`, `n_heads`, `d_ff`, `max_seq_len` — SWA encoder/decoder
- **simcot**: `d_model`, `n_layers`, `n_heads`, `d_ff`, `max_seq_len` — SWA with memory
- **composition**: `d_model`, `n_layers`, `n_heads`, `d_ff`, `max_seq_len` — SWA with expert routing

**Step 2: Add specialized experiments to grid**

Add these experiments to `experiments_grid_all.yaml`:

```yaml
# Specialized model variants - architecture sweeps
- name: lotus-small
  model: lotus
  d_model: 128
  n_layers: 4
  n_heads: 4
  d_ff: 512

- name: lotus-medium
  model: lotus
  d_model: 256
  n_layers: 6
  n_heads: 8
  d_ff: 1024

- name: codi-small
  model: codi
  d_model: 128
  n_layers: 4
  n_heads: 4
  d_ff: 512

- name: codi-medium
  model: codi
  d_model: 256
  n_layers: 6
  n_heads: 8
  d_ff: 1024

- name: simcot-small
  model: simcot
  d_model: 128
  n_layers: 4
  n_heads: 4
  d_ff: 512

- name: simcot-medium
  model: simcot
  d_model: 256
  n_layers: 6
  n_heads: 8
  d_ff: 1024

- name: composition-small
  model: composition
  d_model: 128
  n_layers: 4
  n_heads: 4
  d_ff: 512

- name: composition-medium
  model: composition
  d_model: 256
  n_layers: 6
  n_heads: 8
  d_ff: 1024
```

**Step 3: Verify**

Run: `make dry-run` and confirm all specialized experiments appear.

**Step 4: Commit**

```bash
git add m2r/bench/experiments_grid_all.yaml
git commit -m "feat: add specialized model architecture sweeps to training grid"
```

---

## Task 4: Update wiki TODO

**Objective:** Update the wiki TODO to reflect completed work and remaining open questions.

**Files:**
- Modify: `wiki/concepts/layer-variant-cycling.md`

**Step 1: Update status**

Change status from "TODO: Not yet implemented" to:

```markdown
## Status

**Partially implemented.** Layer variants for v1, v2, and specialized models added to grid.
```

**Step 2: Add completed items**

Add to the TODO section:

```markdown
## Completed

1. ✅ Add all 14 v0 layer variants to the training grid (v0-allswa, v0-allswa-4l, etc.)
2. ✅ Add v1 layer variant experiments (small/medium/large, swa-only, lin-only, act variants)
3. ✅ Add v2 layer variant experiments (small/medium/large/deep)
4. ✅ Add specialized model architecture sweeps (lotus, codi, simcot, composition)

## Remaining Open Questions

1. Should v1 get its own layer type cycling like v0? (Currently uses `layer_types` override)
2. Should specialized models get deeper architecture sweeps (e.g., different SWA window sizes, memory sizes for simcot)?
3. Should we add ablation experiments (e.g., v1 with 0 SWA layers, v1 with 0 lin layers)?
4. Consider adding `max_seq_len` sweeps for specialized models that use learned positional embeddings.
```

**Step 3: Commit**

```bash
git add wiki/concepts/layer-variant-cycling.md
git commit -m "docs: update layer-variant-cycling TODO with completed work"
```

---

## Verification

After all tasks complete:

1. Run `make dry-run` from `m2r/` directory
2. Confirm total experiment count matches expected: 26 (original) + 7 (v1) + 4 (v2) + 8 (specialized) = **45 experiments**
3. Verify each model type has at least one experiment
4. Check that override fields (d_model, n_layers, etc.) are present for all variant experiments

---

## Risks & Tradeoffs

- **Risk:** Some override fields may not be recognized by `build_train_args` in `launch.py`. The function passes all non-None fields as `--key value` CLI args. If a field like `act` or `layer_types` is not a valid `train.py` argument, the command will fail at runtime.
- **Tradeoff:** Adding more experiments increases total training time. Use `TOTAL_TOKENS=100000` for quick validation before full 20M runs.
- **Risk:** V2Model uses `LinearAttentionBlock` which requires `max_seq_len` for positional embeddings. The grid doesn't pass this — may need to add it to experiments.

---

## Files Likely to Change

1. `m2r/bench/experiments_grid_all.yaml` — add ~19 new experiments
2. `wiki/concepts/layer-variant-cycling.md` — update status
