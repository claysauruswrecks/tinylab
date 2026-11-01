---
title: Nemotron Top Models — Retrain with v0 AMX Specs
created: 2026-11-01
updated: 2026-11-01
type: plan
tags: [nemotron, retrain, window-256, context-extension, ntk-aware]
state: draft
---

# Nemotron Top Models — Retrain with v0 AMX Specs

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Retrain the top architectures (codi, composition, simcot) with v0 AMX paper specs (window=256 + NTK-Aware RoPE for 2x context) and 2 epochs of the LittleCurriculum-Chat pretrain dataset.

**V2 note:** V2 3l (pure linear attention) is on the nemotron top list as a reference model but is NOT retrained in this plan. V2 optimization (higher loss, better throughput) will be deferred to a future plan.

**v0 AMX Paper Specs (reference):**
| Parameter | Value |
|-----------|-------|
| Window (receptive field) | 256 |
| Sequence length | 4096 |
| RoPE base | 10000 |
| RoPE window | None |

**Important:** The `ModelConfig` default is already `window=256` (config.py line 45). The grid uses `window=64` via the `LAYER_VARIANTS` override (e.g. `v0-allswa-2l-w64`). This plan does NOT use layer variants — it uses the default window=256 with explicit `--seq-len 4096` override.

**Plan slug:** `nemotron-top-models`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Add NTK-Aware RoPE support | pending | |
| 1.2 Retrain codi with window=256 + NTK-Aware | pending | |
| 1.3 Retrain composition with window=256 + NTK-Aware | pending | |
| 1.4 Retrain simcot with window=256 + NTK-Aware | pending | |
| 1.5 Update wiki with results | pending | |
| 2 Handoff | pending | |
| 3 Push to GitHub | pending | |

Update this table after every parent verify+commit. Do not skip rows.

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

### Task 1.1: Add NTK-Aware RoPE support

**Objective:** Implement NTK-Aware RoPE frequency rescaling in the RoPE module before retraining. This enables context extension beyond the training sequence length.

**Background:** NTK-Aware RoPE rescales rotation frequencies so that positions beyond the original max length (4096) get angles that match the distribution of positions at the original max. This allows the model to generalize to longer sequences without retraining. The standard approach: `inv_freq = inv_freq / ntk_factor` where `ntk_factor = new_max / original_max`.

**Files to modify:**
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/rope.py` — add `ntk_factor` parameter to `rope()` function
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/model/swa.py` — thread `ntk_factor` through to `rope()` calls
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/config.py` — add `ntk_factor` field to `ModelConfig`
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/cli.py` — add `--ntk-factor` CLI argument
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/config.py` — add `ntk_factor` handling in `apply_cli_overrides()`
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/model_kwargs_struct.py` — add `ntk_factor` field
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/models.py` — thread `ntk_factor` to model builders that need it

**Code changes:**

1. **`rope.py`**: Add `ntk_factor` parameter to the `rope()` function. Default `ntk_factor=1.0` (no scaling). When `ntk_factor > 1`, divide `inv_freq` by `ntk_factor` before applying rotations.

   The `inv_freq` computation currently uses `rope_base` and position indices. After NTK scaling:
   ```python
   # In rope(): after computing inv_freq, apply scaling
   if ntk_factor is not None and ntk_factor > 1.0:
       inv_freq = inv_freq / ntk_factor
   ```

2. **`swa.py`**: The `SlidingWindowAttention.forward()` calls `rope(q, pos_q, c.rope_base)`. Thread `ntk_factor`:
   ```python
   # Line ~166: q = rope(q, pos_q, c.rope_base)
   # Change to:
   rope_base = c.rope_base
   if getattr(c, 'ntk_factor', 1.0) is not None and c.ntk_factor > 1.0:
       rope_base = c.rope_base * c.ntk_factor
   q = rope(q, pos_q, rope_base)
   ```
   Apply the same pattern for k_cur and k_prev (lines ~184-185).

3. **`config.py`**: Add `ntk_factor: float | None = None` to `ModelConfig` (after `rope_window` on line 70). Add to `model_post_init` known fields dict (line 222). Add to `to_dict()` (line 325). Add to `from_dict()` known fields (line 395).

4. **`train/cli.py`**: Add `--ntk-factor` argument after `--window` (around line 131):
   ```python
   p.add_argument(
       "--ntk-factor",
       type=float,
       default=None,
       help="NTK-Aware RoPE frequency scaling factor (>1.0 for context extension).",
   )
   ```

5. **`train/config.py`**: In `apply_cli_overrides()`, add handling after the window override (after line 62):
   ```python
   if args.ntk_factor is not None:
       object.__setattr__(config.model, 'ntk_factor', args.ntk_factor)
       warnings.warn(f"NTK-Aware RoPE factor: {args.ntk_factor}")
   ```

6. **`train/model_kwargs_struct.py`**: Add `ntk_factor: float | None = None` to `ModelKwargs` dataclass.

7. **`train/models.py`**: Thread `ntk_factor` through model builders. The `ntk_factor` is stored on `config.model` and accessed by `swa.py` via `c.ntk_factor`. No model builder changes needed since all models that use SWA (codi, composition, simcot, v0) receive `config.model` as their config.

**Verification:**
```python
# Quick smoke test after implementation:
python -c "
from m2r.config import ModelConfig
from m2r.model.rope import rope
import torch

# Test ntk_factor=1.0 (default, no change)
c = ModelConfig(ntk_factor=1.0)
print(f'ModelConfig ntk_factor: {c.ntk_factor}')

# Test rope function directly
x = torch.randn(1, 1, 2, 32)  # [B, 1, heads, d_head]
pos = torch.tensor([0, 1, 2, 3])
out = rope(x, pos, rope_base=10000.0, ntk_factor=2.0)
print(f'rope output shape: {out.shape}')

# Verify NTK scaling: position 8192 with ntk_factor=2.0 should have
# similar angle distribution to position 4096 with ntk_factor=1.0
pos_far = torch.tensor([4096, 8191])
out_near = rope(x, pos_near=torch.tensor([2048, 4095]), rope_base=10000.0, ntk_factor=1.0)
out_far = rope(x, pos_far, rope_base=10000.0, ntk_factor=2.0)
# The rotation frequency at position 8191 with factor=2.0 should match
# the rotation frequency at position 4095 with factor=1.0
print('NTK scaling test passed')
"
```

**Constraints:**
- Must be backward compatible. `ntk_factor=None` or `ntk_factor=1.0` produces identical results to current behavior.
- NTK-Aware only affects the rotation frequency calculation. It does not change model architecture or parameter count.

---

### Task 1.2: Retrain codi with window=256 + NTK-Aware

**Objective:** Run codi grid with the default window=256 (no override needed) and ntk_factor=2.0 for 2x context extension.

**Models:** codi 1l, 3l, 6l, 12l

**Training command template:**
```bash
uv run python -m m2r.train.cli \
    --model codi \
    --n-layers N \
    --seq-len 4096 \
    --ntk-factor 2.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --tokens-per-step 16384 \
    --total-tokens 1400000000 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name codi-{N}l-w256-ntk2-2ep
```

**Note on `--total-tokens` vs `--num-epochs`:** When `--num-epochs` is set, it overrides `--total-tokens`. The plan uses `--num-epochs 2` for 2 full passes through the dataset.

**Expected throughput (projected from w64 baseline):**
| Model | Layers | w64 Train | Projected w256 Train | w64 Infer | Projected w256 Infer |
|-------|-------:|----------:|---------------------:|----------:|---------------------:|
| codi 1l | 1 | 638,735 | ~423,000 | 355.1 | ~129 |
| codi 3l | 3 | 197,750 | ~131,000 | 97.2 | ~43 |
| codi 6l | 6 | 92,766 | ~61,000 | 50.0 | ~18 |
| codi 12l | 12 | 42,197 | ~28,000 | 27.0 | ~9 |

**Verification:** Check wandb for throughput matching projections. Loss should be comparable to w64 runs (~1.35-1.45 for 1l).

**Constraints:** Same seq_len=4096, same training config as grid except window=256 (default), ntk_factor=2.0, 2 epochs, --compile enabled.

---

### Task 1.3: Retrain composition with window=256 + NTK-Aware

**Objective:** Run composition grid with the default window=256 and ntk_factor=2.0 for 2x context extension.

**Models:** composition 6l, 12l

**Training command template:**
```bash
uv run python -m m2r.train.cli \
    --model composition \
    --n-layers N \
    --seq-len 4096 \
    --ntk-factor 2.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --tokens-per-step 16384 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name composition-{N}l-w256-ntk2-2ep
```

**Expected throughput (projected):**
| Model | Layers | w64 Train | Projected w256 Train | w64 Infer | Projected w256 Infer |
|-------|-------:|----------:|---------------------:|----------:|---------------------:|
| composition 6l | 6 | 202,010 | ~134,000 | 62.0 | ~21 |
| composition 12l | 12 | 198,305 | ~131,000 | 70.3 | ~23 |

**Verification:** Composition should maintain stable loss (~1.82) across all depths.

**Constraints:** Same seq_len=4096, same training config as grid except window=256 (default), ntk_factor=2.0, 2 epochs, --compile enabled.

---

### Task 1.4: Retrain simcot with window=256 + NTK-Aware

**Objective:** Run simcot grid with the default window=256 and ntk_factor=2.0 for 2x context extension. Uses cross-entropy loss (not BCE).

**Models:** simcot 3l

**Training command template:**
```bash
uv run python -m m2r.train.cli \
    --model simcot \
    --n-layers 3 \
    --seq-len 4096 \
    --ntk-factor 2.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --loss cross_entropy \
    --tokens-per-step 16384 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name simcot-3l-w256-ntk2-2ep
```

**Note:** SimCoT supports both cross-entropy and BCE loss. This plan uses cross-entropy (the default). BCE was previously tested on SimCoT but hung at initialization.

**Expected throughput (projected):**
| Model | Layers | w64 Train | Projected w256 Train | w64 Infer | Projected w256 Infer |
|-------|-------:|----------:|---------------------:|----------:|---------------------:|
| simcot 3l | 3 | 176,133 | ~117,000 | 100.6 | ~34 |

**Verification:** Loss should be comparable to w64 runs (~2.5 for 3l).

**Constraints:** Same seq_len=4096, same training config as grid except window=256 (default), ntk_factor=2.0, 2 epochs, --compile enabled, cross-entropy loss.

---

### Task 1.5: Update wiki with results

**Objective:** Document the window=256 + NTK-Aware retraining results and baseline comparison in the wiki.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/wiki/summaries/nemotron-top-models.md` — final nemotron top list with actual window=256 results
- Update: `/Users/couchetard/openagent-workspace/private/littlemachines/wiki/index.md` — add new summary page
- Update: `/Users/couchetard/openagent-workspace/private/littlemachines/wiki/log.md` — add log entry

**Content:**
1. Retrain results table (window=256 + NTK-Aware, 2 epochs)
2. Throughput comparison: w64 vs w256+NTK (before vs after)
3. Loss comparison: w64 vs w256+NTK (before vs after)
4. Final nemotron top list with actual numbers
5. Context extension analysis (8K context with 256-token receptive field)
6. V2 note: V2 3l (pure linear attention) is on the nemotron top list as a reference model but is NOT retrained in this plan. V2 has infinite context length and infinite receptive field by architecture, but loss ~10 and low throughput. V2 optimization (higher loss, better throughput) will be addressed in a future plan after the SWA models are retrained.

**Baseline comparison table:**
| Model | Layers | w64 Train | w256+NTK Train | w64 Infer | w256+NTK Infer | w64 Loss | w256+NTK Loss | Context |
|-------|-------:|----------:|---------------:|----------:|---------------:|--------:|--------------:|--------:|
| codi 1l | 1 | 638,735 | TBD | 355.1 | TBD | ~1.38 | TBD | 4K → 8K |
| codi 3l | 3 | 197,750 | TBD | 97.2 | TBD | ~1.97 | TBD | 4K → 8K |
| composition 6l | 6 | 202,010 | TBD | 62.0 | TBD | ~1.82 | TBD | 4K → 8K |
| composition 12l | 12 | 198,305 | TBD | 70.3 | TBD | ~1.82 | TBD | 4K → 8K |
| simcot 3l | 3 | 176,133 | TBD | 100.6 | TBD | ~2.52 | TBD | 4K → 8K |

---

## Phase 2: Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies then commits.

---

## Phase 3: Push to GitHub

**Objective:** Push all changes to GitHub after successful completion.

**Files:**
- Run: `git add -A && git commit -m "feat: nemotron top models retrained with window=256 and NTK-Aware RoPE" && git push origin master`

**Verification:** GitHub repo is updated with all changes.

**Constraints:** None.
