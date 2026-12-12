# Composition Model Redesign Plan

**Goal:** Align CompositionModel dataflow with DeepLoop theory, simplify Hymba/KV fusion, enable Mamba-3 SSD optimizations, and fix the config-to-block wiring.

**Scope:** Changes 2, 3, 7, 8, 9, 10 + the config bug fix.

---

## Part 1: The Config Bug (Pre-requisite)

**Problem:** The YAML config has `logo: true` and `logo_local_mode: ssd`, but the model builds as `SlidingWindowAttention` (not `LoGoAttention`). The `logo` flag never reaches `CompositionModel` through the pipeline.

**Root cause:** Three separate bugs in the wiring chain:

1. **`main.py` line 153:** `_apply_experiment_config` correctly sets `config.model.logo = True` from the YAML. This part works.
2. **`config.py` line 388:** `assemble_model_kwargs` reads `config.model.logo` and passes `logo=True` to kwargs. This part works.
3. **`models.py` line 291:** `_build_composition` reads `logo = bool(kwargs.get("logo", False))` — but `kwargs.get("logo", False)` returns `False` because `kwargs` is the `ModelKwargs` dict which does NOT have a `"logo"` key. The key is passed correctly from `assemble_model_kwargs`, but the direct `build_model(cfg, model_type='composition')` call (used in tests and `make`) does not include `logo=True`.

**The fix:** The real training pipeline (`main.py` → `_apply_experiment_config` → `assemble_model_kwargs` → `build_model`) passes `logo=True` correctly. The bug is only in **direct calls** to `build_model` without `assemble_model_kwargs`. This is not a training bug — it's a test/convenience bug.

**However**, there is a second issue: `logo_local_mode` defaults to `"swa"` in `ModelConfig`, and the YAML has `logo_local_mode: ssd`. The config chain correctly passes it. But when `logo=False`, `CompositionModel` still builds `SlidingWindowAttention` blocks because `logo=False` is the default in `CompositionModel.__init__` line 113.

**Action:** Add `logo_reinject_chunk_size` to `assemble_model_kwargs` (currently missing — it was bug #4 from the earlier review). All other logo fields are already wired.

---

## Part 2: What h is (RMSNorm explanation)

In `Block._forward_impl` (core.py line 309):
```python
h = self.n1(x)    # RMSNorm of x
```

**Yes, you need to RMSNorm x.** This is pre-normalization (the transformer convention). `h` and `x` have the same shape `[B, T, d_model]` — RMSNorm scales each token's `d_model` vector to unit norm, it does not change dimensions. Every mixer (SWA, SSD, LoGo) receives `h`, not `x`.

---

## Part 3: What the global SSD sees

The global SSD receives **h = RMSNorm(x)**, where `x` is `[B, T, d_model]` and `T` is the full sequence length. The SSD processes the **entire sequence** in parallel, chunked by `global_chunk_size=512`. It is NOT limited to a window. The SSD state at the end is `[B, n_heads, n_state, d_head]` — a compressed summary of the whole sequence.

**The sliding window (128 tokens) is the local branch, not the global.** The global SSD sees all T tokens.

---

## Part 4: Sliding window vs. SSD local branch

**SWA (window=128):** Position `i` attends to positions `[i-128, i]` — a hard causal window. For T=256, position 200 attends to [72, 200] = 129 positions. Position 0 attends only to itself.

**SSD (chunk=128):** Processes all T tokens in 128-token chunks. Each chunk's state is initialized from the previous chunk's final state. The SSD effectively has **unlimited context** (bounded only by `n_state`). It is NOT a sliding window — it is a recurrent processor.

**The "sliding" metaphor** applies to how chunks move across the sequence, but the state carries full history. Unlike SWA which has a hard window of 128, the SSD state accumulates information from all previous chunks.

**For your architecture with `logo_local_mode="ssd"`:** The local SSD receives `h = RMSNorm(x)` (full sequence, `[B, T, d_model]`) and processes ALL tokens in 128-token chunks. This is NOT a sliding window — it's a recurrent processor of the full sequence.

---

## Changes

### Change 2: Fix DeepLoop scaling (alpha/beta)

**Problem:** Current `alpha=0.961` is the config default from `composition_model.py:89`. DeepLoop theory (p=1/2) requires `alpha=2.0, beta=0.125` for N=4 looped blocks.

**Files:** `tinylab/model/composition_model.py`

**Actions:**
1. Change `CompositionModel.__init__` default `alpha=0.961` → `alpha=2.0`
2. Change `CompositionModel.__init__` default `beta=1.0` → `beta=0.125`
3. Pass `alpha` and `beta` from config if present (add to `ModelConfig` defaults)
4. Ensure reinjection scaling uses these values

**Impact:** Directly affects gradient flow through looped blocks. Highest-impact change.

### Change 3: Disable Hymba blending

**Problem:** Learned per-head β1/β2 params exist but are unused. The code just adds global and local outputs directly. Dead weight.

**Files:** `tinylab/model/logo_attention.py`

**Actions:**
1. Remove `self.hymba_global` and `self.hymba_local` parameter init from `LoGoAttention.__init__`
2. In `LoGoAttention.forward`, replace Hymba blend with: `blend = global_out + local_out`
3. Remove `ContextNorm` computation (tied to Hymba blending)
4. Remove the learned gate MLP (also part of the Hymba/ContextNorm mechanism)

**Impact:** Removes ~2×d_model dead parameters. Simplifies to identity blend.

### Change 7: Disable KV augmentation projections

**Problem:** `k_proj`/`v_proj` layers create augmented KV tokens from `local_out`. These tokens are never consumed — the local SSD uses its own state update, not augmented KV.

**Files:** `tinylab/model/logo_attention.py`

**Actions:**
1. Remove `self.k_proj` and `self.v_proj` parameter init from `LoGoAttention.__init__`
2. In `LoGoAttention.forward`, remove the KV augmentation path
3. Keep the global SSD's own KV computation (`k_proj`/`v_proj` that are part of the SSD itself)

**Impact:** Removes ~2×d_model² dead parameters.

### Change 8: Blend global-SSD output with layer0 before looped blocks

**Problem:** Each LoGoAttention block independently blends its own global SSD output with its own local SSD output. The looped blocks don't see the global SSD output — they only see their own local SSD output plus reinjection.

**New dataflow:**
```
h0 = RMSNorm(x)
global_out = ssd_global(h0)          # [B, T, d_model], full sequence
local_out = _local_ssd(h0)           # [B, T, d_model], full sequence in chunks
layer0_out = x + global_out + local_out   # residual connection + blend
                                                         ↓
h1 = RMSNorm(layer0_out)
local_out1 = _local_ssd(h1, global_final_state)  # state from layer0's ssd_global
x = alpha * layer0_out + local_out1
                                                         ↓
h2 = RMSNorm(x)
local_out2 = _local_ssd(h2, global_final_state)
x = alpha * x + local_out2
                                                         ↓
reinjected = reinject_gate * reinject_output(x, layer0_out)
final = layer0_out + reinjected
```

**Files:** `tinylab/model/composition_model.py`, `tinylab/model/logo_attention.py`

**Actions:**
1. In `CompositionModel.forward`, after computing `layer0_out`, capture `ssd_global`'s final state
2. Pass `global_final_state` to each looped block's `_local_ssd` via `_ssd_local_forward(h, global_final_state)`
3. Looped blocks use `logo_mode="local"` — they already skip the global SSD pass
4. Add `global_state` parameter to `LoGoAttention.forward` (for state resumption, not for skipping)
5. The reinjection step: `final = layer0_out + reinject_gate * reinject_output`
6. Remove the reinjection MLP projections — use direct addition

**Impact:** Cleaner separation. Global SSD handles long-range context once. Local SSD handles fine-grained processing in the loop. Reinjection provides cross-layer feedback.

### Change 9: Enable Mamba-3 SSD optimizations

**Problem:** All 4 Mamba-3 features are coded in `SSD` but config values don't reach the SSD instances.

**Files:** `tinylab/model/logo_attention.py`, `tinylab/model/ssd.py`

**Actions:**
1. Verify `LogoAttention.__init__` passes `c=self._c` (full ModelConfig) to both SSD instances
2. Check `SSD.__init__` reads `self._c.mamba3_mimo_rank`, `self._c.mamba3_trapezoidal`, `self._c.mamba3_bc_norm`
3. Add defaults to `ModelConfig` if missing: `mamba3_mimo_rank=0`, `mamba3_trapezoidal=False`, `mamba3_bc_norm=False`

**Impact:** Enables faster matmuls (MIMO replaces einsum with bmm), accurate integration (trapezoidal), better normalization (BC/QK norm). All optimizations are already coded — just need config wiring.

### Change 10: Redesign layer0 "full" mode

**Problem:** The current "full" mode (used by layer0) does too much: ContextNorm, Hymba blending, learned gate, KV augmentation, AND both global SSD + local SSD. This is over-engineered.

**Your proposed architecture:**
```
h = RMSNorm(x)                     # [B, T, d_model], same shape as x
global_out = ssd_global(h)         # [B, T, d_model], full sequence, chunk=512
local_swa_out = swa(h, mask)       # [B, T, d_model], window=128, causal sliding window
layer0_out = x + global_out + local_swa_out   # residual connection + simple addition
```

**Key difference from current code:**
- **Local branch is SWA, not SSD.** The local branch uses the standard sliding window attention with window=128. This gives a hard local context window.
- **No Hymba blending.** Just `global_out + local_swa_out`.
- **No ContextNorm.** No per-head RMS normalization.
- **No learned gate.** No MLP blending.
- **No KV augmentation.** No cross-attention projections.

**Wait — you said `logo_local_mode="ssd"`.** So the local branch IS SSD, not SWA. Let me clarify:

With `logo_local_mode="ssd"`, the local branch is SSD (chunk=128), not SWA. The local SSD processes ALL tokens in 128-token chunks with state carrying forward. This is NOT a sliding window — it's a recurrent processor with full-sequence context.

If you want the local branch to be a true sliding window (hard window=128), you need `logo_local_mode="swa"`.

**Your question:** "with these changes, the local-ssd-input should be 'sliding' like the swa it takes input from?"

**Answer:** No. The local SSD does NOT have a sliding window. It processes the full sequence in chunks. The "sliding" metaphor is misleading — the state carries full history, not a window. If you want true sliding window behavior, use `logo_local_mode="swa"`.

**Proposed Change 10 (with `logo_local_mode="ssd"`):**
```
h = RMSNorm(x)                     # [B, T, d_model]
global_out = ssd_global(h)         # [B, T, d_model], chunk=512
local_out = _local_ssd(h)          # [B, T, d_model], chunk=128, full sequence
layer0_out = x + global_out + local_out   # residual + simple addition
```

**Proposed Change 10 (with `logo_local_mode="swa"`):**
```
h = RMSNorm(x)                     # [B, T, d_model]
global_out = ssd_global(h)         # [B, T, d_model], chunk=512
local_out = swa(h, mask)           # [B, T, d_model], window=128, causal sliding window
layer0_out = x + global_out + local_out   # residual + simple addition
```

**Files:** `tinylab/model/logo_attention.py`

**Actions:**
1. In `LoGoAttention.forward` for "full" mode, remove ContextNorm, Hymba blending, learned gate, KV augmentation
2. Compute `blend = global_out + local_out` (simple addition)
3. Return `x + blend` (residual connection)
4. Keep the local branch as SSD or SWA based on `logo_local_mode` config value

**Impact:** Simplifies layer0 to a clean two-branch architecture. Matches your design intent.

### Change 11: Per-layer local mode config (anchor vs looped)

**Problem:** A single `logo_local_mode` flag controls the local branch type for ALL blocks. Layer0 and looped blocks may want different local modes (e.g., layer0=SWA for hard local context, looped=SSD for recurrent full-sequence processing).

**Solution:** Two independent config params:
- `logo_anchor_local_mode` (default "swa"): local branch type for layer0 (the "anchor" block)
- `logo_looped_local_mode` (default "ssd"): local branch type for looped blocks (layers 1+)

**Dataflow with `anchor=swa, looped=ssd`:**
```
layer0 (mode="full", anchor=swa):
  global_out = ssd_global(h)       # full sequence, chunk=512
  local_out = swa(h, mask)         # window=128, causal
  blend = 0.5*global + 0.5*local
  return x + blend

looped blocks (mode="local", looped=ssd):
  local_out = _local_ssd(h)        # full sequence, chunk=128, state from global
  return x + local_out
```

**Dataflow with `anchor=ssd, looped=ssd`:**
```
layer0 (mode="full", anchor=ssd):
  global_out = ssd_global(h)       # full sequence, chunk=512
  local_out = _local_ssd(h, global_final_state)  # state resumption
  blend = 0.5*global + 0.5*local
  return x + blend

looped blocks: same as above
```

**Files:** `core.py`, `composition_model.py`, `logo_attention.py`

**Actions:**
1. Add `logo_anchor_local_mode` and `logo_looped_local_mode` to `ModelConfig` (defaults: "swa" and "ssd")
2. Add them to `ModelKwargs` dataclass in `model_kwargs.py`
3. Thread through `assemble_model_kwargs` in `config.py`
4. Add to `Block.__init__` and pass to `LoGoAttention`
5. Add to `CompositionModel.__init__` and route in block creation loop: layer 0 gets `logo_anchor_local_mode`, looped blocks get `logo_looped_local_mode`
6. In `LoGoAttention.forward`: use `logo_anchor_local_mode` for "full" mode local branch, `logo_looped_local_mode` for "local" mode
7. Update `reset_ssd_state`, `step_ssd`, and `step` to check the correct local mode based on `logo_mode`
8. Keep `logo_local_mode` as deprecated fallback for backward compat

**Impact:** Enables independent tuning of layer0 vs looped local processing. Layer0 can use SWA for hard local context while looped blocks use SSD for recurrent processing.

---

## File-by-file summary

| File | Changes |
|------|---------|
| `composition_model.py` | (2) alpha/beta defaults; (8) state flow to looped blocks; reinjection simplification; (11) `logo_anchor_local_mode`/`logo_looped_local_mode` params + block creation routing |
| `logo_attention.py` | (3) remove Hymba params + ContextNorm + gate MLP; (7) remove KV aug proj; (8) global_state param; (10) simplify "full" mode forward; (11) per-layer local mode routing in forward/reset_ssd_state/step_ssd/step |
| `ssd.py` | (9) verify config reading; add defaults if needed |
| `config.py` (ModelConfig) | (9) add mamba3_* defaults; (10) ensure logo_local_mode default matches intent |
| `train/config.py` (`assemble_model_kwargs`) | Add `logo_reinject_chunk_size` to kwargs |
| `train/model_kwargs.py` | Add `logo_reinject_chunk_size` field |
| `core.py` (`Block`) | (11) add `logo_anchor_local_mode`/`logo_looped_local_mode` params + pass to LoGoAttention |

## Risks & Trade-offs

1. **DeepLoop alpha/beta (2):** Changing from 0.961 to 2.0/0.125 is a significant hyperparameter shift. The model may need more warmup. Mitigation: keep old values as config override.

2. **Hymba/KV removal (3, 7):** Code stays in the codebase — disable via config flags (`enable_hymba_blend`, `enable_kv_aug`) instead of deleting. This preserves the ability to re-enable for experiments on other model architectures. Only the CompositionModel path is gated; the flag checks remain in LoGoAttention.

3. **Layer0 blend (8, 10):** Changing dataflow from "each block blends independently" to "global once, loop local" is structural. Mitigation: matches DeepLoop's intended architecture.

4. **Mamba-3 (9):** Enabling MIMO changes the computation graph. The bmm path may have different numerics than einsum. Mitigation: test with small models first.

5. **SSD vs SWA local branch (10):** If `logo_local_mode="ssd"`, the local branch is a recurrent processor (full-sequence context). If `logo_local_mode="swa"`, it's a true sliding window (hard window=128). Choose based on whether you want local context to be bounded (swa) or unbounded (ssd).

## Test Strategy

### Defensive tests (regression — run on existing code)

| Test | What it verifies |
|------|-----------------|
| `test_alpha_value` | `model.alpha` equals current default |
| `test_loop_input_shape` | Loop input `x` is `[B, T, d_model]` |
| `test_layer0_output_shape` | `layer0_out` is `[B, T, d_model]` |
| `test_loop_residual_formula` | `x_next = alpha * x + block_out` |
| `test_hymba_params_exist` | Hymba params exist (before removal) |
| `test_ctx_norm_params_exist` | ContextNorm params exist (before removal) |
| `test_kv_aug_params_exist` | KV aug params exist (before removal) |
| `test_logo_mode_local_skips_global` | "local" mode skips ssd_global |
| `test_logo_mode_full_runs_both` | "full" mode runs both ssd_global and _local_ssd |
| `test_ssd_config_wired` | SSD `_c` field set (may be None — bug) |
| `test_no_nan_forward` | Forward produces no NaN |
| `test_no_nan_backward` | Backward produces no NaN |
| `test_param_count_before` | Baseline param count (~1.3M) |

### Offensive tests (verify changes work)

| Test | What it verifies |
|------|-----------------|
| `test_alpha_deeploop_value` | `model.alpha == 2.0` |
| `test_no_hymba_params` | Hymba params removed |
| `test_no_ctx_norm_params` | ContextNorm params removed |
| `test_no_kv_aug_params` | KV aug params removed |
| `test_identity_blend` | "full" mode outputs `global_out + local_out` |
| `test_global_state_to_local` | Loop blocks receive `global_final_state` |
| `test_layer0_state_captured` | `ssd_global.states` has correct shape |
| `test_mamba3_mimo_active` | SSD has `mimo_B_expand` param |
| `test_mamba3_trapezoidal_active` | SSD uses trapezoidal gamma |
| `test_mamba3_bc_norm_active` | SSD has BC/QK norm RMSNorm |
| `test_param_count_after` | Param count decreased |
| `test_no_nan_after_changes` | Forward+backward still no NaN |
| `test_gradient_flow_after` | Non-zero gradients on all params |
| `test_anchor_local_mode_swa` | layer0 has local_wq when anchor=swa |
| `test_anchor_local_mode_ssd` | layer0 has _local_ssd when anchor=ssd |
| `test_looped_local_mode_ssd` | looped blocks have _local_ssd when looped=ssd |
| `test_looped_no_swa` | looped blocks have no local_wq when looped=ssd |
| `test_forward_anchor_swa_loop_ssd` | Full forward pass with anchor=swa, looped=ssd |
| `test_forward_anchor_ssd_loop_ssd` | Full forward pass with anchor=ssd, looped=ssd |

### Layer1 input tests

| Test | What it verifies |
|------|-----------------|
| `test_layer0_output_is_layer1_input` | `layer0_out` shape = first loop input shape |
| `test_loop_accumulates_residual` | Each block input = accumulated `alpha*x + block_out` |
| `test_global_state_passed_to_loop_blocks` | `ssd_global.states` exists after layer0 |
| `test_loop_state_resumption` | Loop blocks' `_local_ssd.states` seeded from global |

## Test execution order

1. Run ALL defensive tests first — some will FAIL (bug #13 confirms SSD config not wired).
2. Implement change 9 (Mamba-3 config wiring) — test 9-11.
3. Implement change 3 (Hymba removal) — test 3-5.
4. Implement change 7 (KV removal) — test 6.
5. Implement change 2 (DeepLoop alpha) — test 1-2.
6. Implement change 10 (simplify layer0 "full" mode) — test 5.
7. Implement change 8 (state flow to looped blocks) — test 7-8.
8. Run ALL offensive tests together.
9. Run `make train-composition-optimized-smoke-light`.
