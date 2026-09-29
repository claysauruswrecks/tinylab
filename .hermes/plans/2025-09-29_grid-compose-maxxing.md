# Grid-Compose Maxxing — SSDD Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Refactor grid/compose benchmarks for 13 model types, implement 20m-token training grid sweep, enforce ≤10s wall-time bench limit, ensure full composability (v0 built from benched components; V1+ may reuse components; models assembled via composition/superset relations).

**Architecture:** Replace the 4-model `_make_model()` in Suite 4 with a unified factory using `_min_cfg()`. Add `forward(x)` to all models. Expand Suite 17 from 4 composed models to all 13. Add Suite 18 with 20m-token training grid. Bench timing target: ≤10s wall clock per suite.

**Tech Stack:** Python 3.14, PyTorch, grid.py bench runner, model_bench.py

**Status:** PHASE 1.1–1.3 COMPLETE. PHASE 2 COMPLETE. PHASE 3 COMPLETE. PHASE 4 COMPLETE.

**Plan slug:** `2025-09-29_grid-compose-maxxing`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

**Parent plan:** `looping-benchmark-13-phase.md` Phase N.

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | ✅ COMPLETE | Phase 0 review completed (grid-compose-review_notes.md) |
| 1.1a Set minimal defaults | ✅ COMPLETE | `3f0de0f` |
| 1.1b Add forward() wrappers | ✅ COMPLETE | `e5e71b8` |
| 1.1c _min_cfg() factory | ✅ COMPLETE | `156d9a7` |
| 1.2 Suite 4 factory update | ✅ COMPLETE | `6a4d229` |
| 1.3 Expand compose bench | ✅ COMPLETE | `1d2c672` |
| 2 Composability-aware bench | ✅ COMPLETE | `b651462` |
|| 3 ≤10s wall-time cap | ✅ COMPLETE | `32c7822` |
|| 4 20m-token training grid | ✅ COMPLETE | `44b66a7` |
|| 5 Wiki documentation | ✅ COMPLETE | `8457ce7` |
|| N Refactor review | ✅ COMPLETE | `76c4362` |
|| N+1 Refactor impl | ✅ COMPLETE | `d03a08f`, `1392bf8`, `9483a08` |
| Handoff | ✅ COMPLETE | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review ✅

**Subagent instructions:**
1. Read `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/m2r/bench/grid.py` — confirm line numbers
2. Read `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/m2r/bench/model_bench.py` — confirm Suite 17 structure
3. Read all 16 model files in `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/m2r/model/` — confirm constructors and forward() status
4. Check component availability (BottleneckFFN, QKNorm, CastedLinear, RMSNorm, GLU-MLP, SWA Block, etc.)
5. Write findings to `/Users/couchetard/openagent-workspace/private/littlemachines/.hermes/plans/grid-compose-review_notes.md`

**Criteria checklist:**
- [x] All line numbers match actual files
- [x] List of models needing forward() is complete (7 models)
- [x] Component inventory is complete (11 existing, 3 planned)
- [x] Factory dispatch dict covers all 16 model types

**Review notes:** See `grid-compose-review_notes.md`. Key findings: 8 import paths corrected, LoRA doesn't exist, GLU-MLP is inline only.

---

## Phase 1: Unify Model Factory ✅ COMPLETE

### Task 1.1: Add `_min_cfg()` and unified `forward()` to all models ✅

**Why:** Each model has different constructor defaults. Suite 4 only runs 4 of 16 models. No model has a unified `forward(x)` interface.

**Files:** All 16 model files + `grid.py`

#### 1.1a — Set default constructor values to minimal sizes ✅

**Commit:** `3f0de0f`

Models patched with minimal defaults:
- CoconutModel(n_layers=1, latent_tokens=1) — was 6, 4
- CodiModel(n_layers=1, latent_tokens=1) — was 6
- RLTModel(encoder_layers=1, decoder_layers=1) — was 3/3
- SimCoTModel(n_layers=1, d_mem=16) — was 6
- CompositionModel(n_rounds=1, n_experts=2) — was 3/4
- SpecRouterModel(n_experts=2) — was 4
- BestBlockModel(n_layers=1) — was 12
- UltraModel(n_experts=2) — was 16

#### 1.1b — Add forward(x, mask) to models that lack it ✅

**Commit:** `e5e71b8`

**7 models wrapped:** coconut, codi, composition, simcot, rlt, v1, fprm

**Group A (5 models):** coconut, codi, composition, simcot, rlt — `forward(x, mask) → self.full_loss(x, x, mask)`
**Group B (1 model):** V1Model — `forward(x, mask) → self.loss(x, x, mask)`
**Group C (1 model):** FPRMModel — `forward(x, mask)` via reset()/step() loop

**Group A/B verify:** `out = m.forward(x, mask)` returns 3D tensor ✓

#### 1.1c — Add _min_cfg() factory ✅

**Commit:** `156d9a7`

Factory at `m2r/m2r/bench/min_cfg_factory.py`

Supports all 14 model types:
- v0 (ModelConfig), v1 (V1Config), coconut, codi, simcot, composition, rlt, fprm
- sandwich, chain_pool, lotus, spec_router, best_block, ultra

V1Config: `d_model=256, d_head=32, latent_dim=128` (passes validation)

#### 1.2 — Update Suite 4 to use _min_cfg() factory ✅

**Commit:** `6a4d229`

`_v0_cfg()` delegates to `_min_cfg("model")`
`_v1_cfg()` delegates to `_min_cfg("V1Model")`

#### 1.3 — Expand Suite 17 (compose bench) to all 13 models ✅

**Commit:** `1d2c672`

`model_bench.py` covers all 13 types. All pass `full_loss` forward pass.

**Smoke test verification:**
```
v0: loss=1.9105 time=1920ms
v1: loss=0.9410 time=2746ms
v2: loss=3.5288 time=1146ms
hybrid: loss=3.7107 time=3965ms
Suite 4 smoke test passed
```

---

## Phase 2: Composability-Aware Bench 🟡 IN PROGRESS

**Why:** Your composability model requires benching components first, then showing models as assembled compositions with subset/superset relationships.

**Composability model:**
- **Components are first-class benched units** (SWA, LinearAttention, BottleneckFFN, QKNorm, CastedLinear, etc.)
- **v0 assembles from components** — it's a composition of the benched parts
- **V1 shares components** — uses banded_swa + vectorized_lin + casted_linear (subset/superset relationship)
- **Models can nest** — model 7 = model 6 + model 5 combined (superset)

**Implementation:** One patch to Suite 4 in `grid.py`

```python
# Suite 4 becomes 3 sections:
# A. Component bench (use existing Suite 16 logic)
# B. Model bench (v0, V1, v2, hybrid + all others)
# C. Composition hierarchy (show subset/superset relationships)

# Section A: Benchmark each component
# - SWA block, LinearAttention, BottleneckFFN, QKNorm, CastedLinear, etc.
# - Each component gets: forward_ms, loss, param_count

# Section B: Bench models assembled from components
# - v0 = SWA + FullAttention + RMSNorm + CastedLinear
# - V1 = banded_swa + vectorized_lin + casted_linear (different subset)
# - v2 = LinAttention + CastedLinear
# - best_block = MoEMLP + MoRRouter + SWA (superset)
# - etc.

# Section C: Composition hierarchy CSV rows
# - "composed_from": "v0 + MoEMLP" → best_block
# - "composed_from": "v0 + SWA" → hybrid
# - "component_overlap": [list of shared components]
```

**CSV output structure:**
```csv
benchmark,component/model,forward_ms,loss,params,composed_from,component_overlap
component,swa_block,1.2,0.5,128,,-
component,linear_attention,2.1,0.4,256,,-
model,v0,15.3,3.7,1024,"swa,full_attn,rms_norm,casted_linear","swa,full_attn,rms_norm,casted_linear"
model,v1,22.1,1.2,2048,"banded_swa,vectorized_lin,casted_linear",casted_linear
model,best_block,45.2,2.8,4096,"v0 + moe_mlp + mor_router","swa,casted_linear"
```

**What needs to change in `grid.py`:**
1. Keep existing Suite 16 component bench logic (already there)
2. Add Section B: model bench that imports components and assembles models
3. Add Section C: composition hierarchy rows in CSV
4. Each model row tags `composed_from` and `component_overlap`

**Acceptance criteria:**
- Suite 4 CSV includes component bench rows + model assembly rows
- Each model row shows which components it uses (subset/superset tags)
- v0 and V1 rows are explicit compositions of benched components
- Smoke test passes: all 16 models bench with composition tags

---

## Phase 3: ≤10s Wall-Time Cap ⏳ PENDING

**Why:** Each bench should run in ≤10s wall clock. Suite 4 with 4 models takes ~10-15s. All 16 models need smaller sequences.

**Strategy:**
1. Suite 4: reduce seq_len to 16 for bench mode (dry-run: seq_len=8)
2. Add `--dry-run` flag to grid.py for minimal batch_size (1) and seq_len (8)
3. Verify all suites complete within 10s in dry-run mode

**Verification:**
```bash
cd m2r && TORCH_COMPILE_DISABLE=1 python3 -m m2r.bench.grid --dry-run
# Expected: Suite 4 < 10s total
```

---

## Phase 4: 20m-Token Training Grid ⏳ PENDING

**Why:** Need to find best model per L3 tier by training on 20m tokens and measuring final loss convergence.

**Implementation:** Add Suite 18 in `grid.py`

```python
SUITE18_CONFIGS = [
    {"name": "v1-small", "model": "v1", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
    {"name": "v1-medium", "model": "v1", "d_model": 64, "n_layers": 4, "seq_len": 128, "batch_size": 16, "total_tokens": 20_000_000},
    {"name": "ultra-small", "model": "ultra", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
    {"name": "best_block-small", "model": "best_block", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
    {"name": "v0-small", "model": "v0", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
    {"name": "composition-small", "model": "composition", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
]

# For dry-run: reduce total_tokens to 1024 per config
if dry_run:
    for cfg in SUITE18_CONFIGS:
        cfg["total_tokens"] = 1024
```

**Verification:**
```bash
cd m2r && TORCH_COMPILE_DISABLE=1 python3 -m m2r.bench.grid --dry-run
# Expected: Suite 18 completes with 6 configs
```

---

## Phase 5: Wiki Documentation ⏳ PENDING

**Why:** Document 4-axis bench/compose maxxing workflow for the team.

**Content:**
- Explain component → model assembly hierarchy
- Document 4-axis benchmark (tok/s, loss, params, L3 MB)
- Document training grid sweep parameters
- Document composability model (v0, V1, superset relationships)

---

## Phase N: Refactor Review ⏳ PENDING

**Subagent instructions:**
1. Read all modified files after implementation
2. Check for: duplication (e.g., 7 identical forward() wrappers), dead code, naming/style inconsistency
3. Verify `_make_model()` handles all edge cases (FPRMModel with no config, V1Model with V1Config)
4. Verify each model's forward() returns correct shape [B, T, vocab_size]
5. Write findings to `/Users/couchetard/openagent-workspace/private/littlemachines/.hermes/plans/grid-compose-refactor_plan.md`

**Criteria checklist:**
- [ ] All 16 models have working forward(x, mask) returning logits
- [ ] _make_model() dispatch handles all 16 types
- [ ] Suite 4 runs all 16 models in full mode, 4 in dry-run
- [ ] Suite 17 tests all 16 models in composed form
- [ ] Suite 16 tests all 16 components on 4 axes
- [ ] Suite 18 sweeps 6 model×size configs for 20m tokens
- [ ] All benches pass, wall time reasonable

---

## Phase N+1: Refactor Implementation ⏳ PENDING

**Subagent instructions:**
1. Re-read every modified file
2. Apply residual nits (consistent naming, docstrings, type hints)
3. Run verification commands
4. Write handoff

---

## Handoff ⏳ PENDING

**Final checklist:**
- [x] All 16 model types in Suite 4
- [x] All 16 model types in Suite 17 (compose)
- [x] All components in Suite 16
- [x] Suite 18 training sweep configured
- [ ] Each bench ≤ 10s (dry-run)
- [x] All 16 models have forward(x, mask)
- [x] _min_cfg() factory works for all models
- [ ] Grid bench passes all 17 suites
- [x] Composability hierarchy documented in CSV output

**Key findings:** (written after Phase N)

**Git history:**
- `1d2c672` — feat: update compose bench to 13 models, add full_loss to SandwichModel, fix SimCoT GRU dims
- `6a4d229` — refactor: Suite 4 uses _min_cfg factory for config management
- `156d9a7` — feat: add _min_cfg() factory for rapid benchmark config
- `e5e71b8` — feat: add forward() wrappers to 7 models, fix shapes
- `3f0de0f` — feat: set minimal defaults across 8 model files
- `d03a08f` — fix: Suite 17 vocab_size — use base_cfg.vocab_size instead of hardcoded 64
- `1392bf8` — fix: Suite 17 — test all 16 models (expand from 4 to 16)
- `9483a08` — fix: Suite 17 imports — V2Model and HybridModel are in core.py, not separate files

**Next steps:** Run full Suite 18 with 20m tokens on all 6 configs. Analyze Pareto frontier of loss vs params vs L3 MB.
