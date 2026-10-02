# Phase 0 Review: Grid Compose Maxxing

**Date:** 2026-09-29
**Scope:** READ-ONLY verification of plan at `.hermes/plans/2025-09-29_grid-compose-maxxing.md`

---

## 1. Line Number Verification (grid.py: 2745 lines)

| Plan Section | Plan Line | Actual Line(s) | Match? |
|---|---|---|---|
| `_v0_cfg()` / `_v1_cfg()` | ~272-287 | Lines 272-287 | ✅ Exact |
| `_make_model()` function | ~290-328 | Lines 290-328 | ✅ Exact |
| `model_names` list (16) | ~330 | Line 330 | ✅ Exact |
| Dry-run cutoff `[:4]` | ~332-335 | Lines 332-335 | ✅ Exact |
| `_run_minimal_train()` | ~344-376 | Lines 344-376 | ✅ Exact |
| Suite 16 header | ~1410-1416 | Lines 1410-1416 | ✅ Exact |
| Suite 16 imports | ~1418-1428 | Lines 1418-1428 | ✅ Exact |
| Suite 16 components (11) | ~1442-1688 | Lines 1442-1688 | ✅ Exact |
| Suite 17 header | ~1900-1912 | Lines 1900-1912 | ✅ Exact |
| Composed specs | ~1918-1923 | Lines 1918-1923 | ✅ Exact |

---

## 2. Models Requiring `forward()` Addition

### Models with `forward()` already (can call via nn.Module.__call__):
| Model | File | Has forward()? | Notes |
|---|---|---|---|
| v0 (Model) | core.py | ✅ Yes | Has body(), tied_logits(), full_loss(), forward() |
| v2 (V2Model) | core.py | ✅ Yes | Has body(), tied_logits(), forward() |
| hybrid (HybridModel) | core.py | ✅ Yes | Has body(), tied_logits(), forward() |
| v1 (V1Model) | v1/core.py | ❌ No (has body(), loss()) | Missing forward(). `loss(idx, tgt, mask)` not `full_loss(idx, tgt, mask)` |
| sandwich (SandwichModel) | sandwich_model.py | ✅ Yes | Has body(), tied_logits(), forward() |
| lotus (LotusModel) | lotus_model.py | ✅ Yes | Has body(), tied_logits(), full_loss(), forward() |
| spec_router (SpecRouterModel) | spec_router_model.py | ✅ Yes | Has body(), tied_logits(), full_loss(), forward() |
| ultra (UltraModel) | ultra_model.py | ✅ Yes | Has body(), tied_logits(), full_loss(), forward() |

### Models missing `forward()`:
| Model | File | Has full_loss()? | Current interface | Needed forward() signature |
|---|---|---|---|---|
| coconut (CoconutModel) | coconut_model.py | ✅ Yes | `body(), tied_logits(), full_loss()` | `forward(x, mask) -> logits` |
| codi (CodiModel) | codi_model.py | ✅ Yes | `body(), tied_logits(), full_loss()` | `forward(x, mask) -> logits` |
| composition (CompositionModel) | composition_model.py | ✅ Yes | `body(), tied_logits(), full_loss()` | `forward(x, mask) -> logits` |
| simcot (SimCoTModel) | simcot_model.py | ✅ Yes | `body(), tied_logits(), full_loss()` | `forward(x, mask) -> logits` |
| rlt (RLTModel) | rlt_model.py | ✅ Yes | `body(), tied_logits(), full_loss()` | `forward(x, mask) -> logits` |
| v1 (V1Model) | v1/core.py | ❌ No (has loss()) | `body(), loss(idx, tgt, mask)` | `forward(x, mask) -> logits` via `loss()` |
| fprm (FPRMModel) | fprm_model.py | ✅ Yes (via full_loss) | `reset(), step(), body(), full_loss()` | Special: `forward()` as thin wrapper using `reset()/step()` |

**Total models needing forward(): 7** (coconut, codi, composition, simcot, rlt, v1, fprm)

---

## 3. Constructor Signatures (confirmed from source)

| Model | File | Constructor Signature | Default n_layers | Minimal n_layers |
|---|---|---|---|---|
| v0 (Model) | core.py | `__init__(self, c: ModelConfig, kind: str, moe: bool = False)` | (from c) | - |
| v2 (V2Model) | core.py | inherits Model | (from c) | - |
| hybrid (HybridModel) | core.py | inherits Model | (from c) | - |
| v1 (V1Model) | v1/core.py | `__init__(self, c: V1Config)` | (from c) | - |
| sandwich | sandwich_model.py | multi-line, complex | (from c + params) | 1 |
| composition | composition_model.py | `(c, n_rounds=3, n_experts=4, depth_scale=0.1, n_blocks=2)` | (from c) | 1 |
| rlt | rlt_model.py | `(c, encoder_layers=3, decoder_layers=3, sliding_window=256)` | (from c) | 1 |
| coconut | coconut_model.py | `(c, n_layers=6, latent_tokens=4)` | 6 | 1 |
| lotus | lotus_model.py | `(c: ModelConfig)` | (from c) | - |
| codi | codi_model.py | `(c, n_layers=6, latent_tokens=4, discovery_lambda=0.1)` | 6 | 1 |
| simcot | simcot_model.py | `(c, n_layers=6, d_mem=None)` | 6 | 1 |
| fprm | fprm_model.py | `(init_std=1.0, fp_thresh=0.1, stepsize=1.0, ...)` — no ModelConfig! | N/A | - |
| best_block | best_block_model.py | `(c: ModelConfig, eps=1e-8)` | (from c) | - |
| chain_pool | chain_pool_model.py | `(c: ModelConfig, pool_stride=4)` | (from c) | - |
| spec_router | spec_router_model.py | complex, no simple sig visible | (from c) | - |
| ultra | ultra_model.py | `(c: ModelConfig, eps=1e-8)` | (from c) | - |

**Critical finding:** FPRMModel does NOT take ModelConfig as first argument. It uses init_std, fp_thresh, etc. directly. The plan correctly notes this at line 104: `lambda: FPRMModel(**extra_kwargs)`.

**V1Model uses V1Config, not ModelConfig.** The plan correctly handles this at line 115-121 with `_min_cfg_v1()`.

---

## 4. Component Inventory (Suite 16)

### Currently tested in Suite 16 (11 components):
1. BottleneckFFN (v1/bottleneck_ffn.py)
2. QKNorm (v1/qk_norm.py)
3. CastedLinear (v1/bottleneck_ffn.py)
4. VectorizedLinearAttention (v1/vectorized_lin.py)
5. BandedSlidingWindowAttention (v1/banded_swa.py)
6. SpectralNormedLinear (v1/spectral_norm.py)
7. ScalarRMSNorm (mlp.py)
8. PoolAttention (lotus_model.py)
9. MoRRouter (mor_router.py)
10. LoopBlock (loop_block.py)
11. AdaptiveSoftmaxHead (adaptive_softmax.py)

### Plan's ALL_COMPONENTS registry vs reality:
| Plan name | Plan path | Exists? | Actual location |
|---|---|---|---|
| bottleneck_ffn | m2r.model.bottleneck_ffn | ❌ | m2r.model.v1.bottleneck_ffn |
| qk_norm | m2r.model.qk_norm | ❌ | m2r.model.v1.qk_norm |
| casted_linear | m2r.model.casted_linear | ❌ | m2r.model.v1.bottleneck_ffn |
| rmsnorm | m2r.model.rms_norm | ❌ | m2r.model.mlp (RMSNorm) |
| glu_mlp | m2r.model.mlp.GLU-MLP | ❌ | No GLU-MLP class (inline in Suite 14) |
| swa_block | m2r.model.swa.SlidingWindowAttention | ✅ | m2r.model.swa |
| linear_attention | m2r.model.swa.LinearAttention | ✅ | m2r.model.linear_attention (not swa) |
| lora | m2r.model.lora.LoraModule | ❌ | No lora.py found in model/ |
| dropout | torch.nn.Dropout | ✅ | stdlib |
| moe_mlp | m2r.model.moe.MoEMLP | ✅ | m2r.model.moe |
| spec_router | m2r.model.spec_router.SpectralRouter | ❌ | m2r.model.spec_router_model.SpecRouterModel |
| scalar_rmsnorm | m2r.model.norm.ScalarRMSNorm | ❌ | m2r.model.mlp |
| spectral_swa | m2r.model.swa._SpectralSWA | ✅ (in ultra_model.py) | m2r.model.ultra_model.py |
| loop_block | m2r.model.loop.LoopBlock | ❌ | m2r.model.loop_block |
| sandwich_block | m2r.model.sandwich.SandwichBlock | ✅ | m2r.model.sandwich_model |
| fprm | m2r.model.fprm.FPRM | ✅ | m2r.model.fprm_model |

**Key issues:**
- 8 of 16 import paths in the plan's ALL_COMPONENTS are WRONG
- LoRA module (lora.py) doesn't exist in the model/ directory
- GLU-MLP has no class — only an inline pattern (Suite 14 creates it inline)
- Many component paths are off by one directory (e.g., `m2r.model.` vs `m2r.model.v1.`)

---

## 5. Factory Dispatch Dict Assessment

The plan proposes a dispatch dict in `_make_model()` (lines 92-109 of plan). Current code has a working `_make_model()` at grid.py lines 290-328 that handles all 16 names.

**Verdict:** The proposed dispatch dict is consistent with the existing code pattern. The main additions needed:
1. `_min_cfg()` to replace separate `_v0_cfg()` / `_v1_cfg()` (minor refactor)
2. `extra_kwargs` parameter support (already partially present)
3. FPRMModel handling (no config — correctly noted in plan)

**No blocking issues with the factory approach.**

---

## 6. Plan Accuracy Summary

### ✅ Verified correct:
- All 16 model names in `model_names` list (line 330)
- Line numbers match actual file locations
- FPRMModel special case (no ModelConfig)
- V1Model uses V1Config (not ModelConfig)
- Dry-run cutoff at `[:4]` preserves 4 models: v0, v1, v2, hybrid

### ⚠️ Issues found:
1. **Model `forward()` assessment incomplete:** Plan says 7 models need forward(). However, 5 of 7 (coconut, codi, composition, simcot, rlt) already have the right interface methods but missing the thin `forward(x, mask)` wrapper. V1Model has `loss()` not `full_loss()` — different signature.
2. **`_run_minimal_train()` method diversity:** The function already has model-specific branches for v1 and sandwich (lines 361-371). Adding forward() won't eliminate this — training still needs per-model logic for loss computation.
3. **Suite 17 compose bench:** Uses `model(dummy_input)` calling forward() — models without forward() will fail because the existing test calls the model directly as a callable. This is actually a bug — 4 composed models currently have forward() (best_block, chain_pool, spec_router, ultra) but if we add more, the models without forward() will fail at Suite 17.
4. **ALL_COMPONENTS import paths:** 8 of 16 paths in the plan are incorrect. Needs correction before implementation.
5. **LoRA module doesn't exist** in the codebase — `m2r.model.lora` has no file.
6. **GLU-MLP has no class** — only an inline pattern in Suite 14.
7. **Suite 16 tests 11 components** already (plan says 3). Plan's "expand to all 16" is misleading — it's really "expand to all 16 planned components" but several don't exist.

### 🔴 Plan contradictions:
- Plan says Suite 16 tests only 3 components, but actual code tests 11.
- Plan says Suite 17 tests only 4 composed models, which is correct.
- Plan says all models need `forward()` returning `full_loss` output, but v1 uses `loss()` and fprm uses `reset()/step()`.

---

## 7. Recommendations

1. **Update ALL_COMPONENTS import paths** before implementation — 8 of 16 are wrong.
2. **Clarify forward() implementation** for v1Model (uses `loss()` not `full_loss()`) and FPRMModel (uses `reset()/step()`).
3. **Remove LoRA from ALL_COMPONENTS** — module doesn't exist.
4. **Note GLU-MLP has no class** — keep it as inline pattern in Suite 14.
5. **Verify Suite 17 will work** for all 16 models after forward() additions — current test uses `model(dummy_input)` which requires forward().
6. **Consider that Suite 4's `_run_minimal_train()`** already handles 6 different loss patterns — adding forward() wrappers won't simplify this function.
7. **Plan accuracy:** Overall plan is directionally correct but component registry needs significant correction.
