# Handoff: 2026-11-02_0950-plan-fixes

**Status:** COMPLETE

## What was done

### Task 1.1: Restore total_tokens to 100M
- **File:** `m2r/config.py` line 467
- **Change:** `total_tokens: int = 50_000_000` → `total_tokens: int = 100_000_000`
- `min_tok_s` left unchanged (intentional in train-all-fixes)

### Task 1.2: Create bench_compile.py
- **File:** `tinylab/bench/suites/bench_compile.py` (created)
- Benchmarks torch.compile vs no-compile for 6 components (SWA, LinearAttention, BottleneckFFN, CastedLinear, RMSNorm, QKNorm) and full model families
- Uses corrected import paths matching actual package structure

### Task 1.3: Create bench_seq_scaling.py
- **File:** `tinylab/bench/suites/bench_seq_scaling.py` (created)
- Measures forward/backward latency at seq lengths [64..4096] for v0, v1, composition, simcot, coconut, rlt models
- Uses local `_build_*` functions (not non-existent `build_model` from `model/__init__.py`)

### Task 1.4: Create bench_window_sweep.py
- **File:** `tinylab/bench/suites/bench_window_sweep.py` (created)
- Sweeps window sizes [32..2048] × depths [1,2,4,6,12] × seq_lens [256,512,1024]
- Uses `_build_v0_model` with `Model` class directly

## Issues found in the original plan

The plan code had several bugs that were corrected:

1. **`SUITE_SPECS`** → `SUITES` (catalog exports `SUITES`, not `SUITE_SPECS`)
2. **`from ...model import build_model`** → local `_build_*` functions (no `build_model` in `model/__init__.py`)
3. **`ModelConfig(model="v0", ...)`** → removed (no `model` field on ModelConfig; use `.model()` method or direct field construction)
4. **`ModelConfig(n_heads=4, dtype="float32")`** → `ModelConfig(q_heads=4)` (no `n_heads` or `dtype` fields)
5. **`SWABlock`** → `SlidingWindowAttention` (class is `SlidingWindowAttention` in `model/swa.py`)
6. **`from ...model.swa_block`** → `from ...model.swa` (module is `swa.py`)
7. **`from ...model.linear_attention`** → `from ...model.lin_attn` (module is `lin_attn.py`)
8. **`from ...model.ffn`** → `from ...model.v1.bottleneck_ffn` (BottleneckFFN/CastedLinear are in `v1/bottleneck_ffn.py`)
9. **`RMSNorm(config.d_model)`** → `RMSNorm(config.d_model, eps=1e-6)` (eps is required)
10. **`SimcotModel`** → `SimCoTModel` (actual class name)

## Post-review fixes (after subagent completion)

The subagent completed Phase 1 but the review found additional issues:

1. **`act="gelu"`** → `act="relu2"` in bench_compile.py and bench_seq_scaling.py (gelu is not a valid act option)
2. **Missing kwargs for model constructors**: CompositionModel needs `n_rounds`, SimCoT needs `n_layers`, Coconut needs `n_layers+latent_tokens`, RLT needs `encoder_layers+decoder_layers+sliding_window`
3. **Unused `from ...catalog import SUITES`** removed from all 3 scripts (no script uses SUITES)
4. **bench_compile.py**: no backward timing — only measures forward pass latency
5. **bench_window_sweep.py**: backward timing logic is broken (appends to fwd_times instead of bwd_times)

## Verification

- All 4 files pass `ast.parse()` ✅
- `total_tokens` confirmed as `100_000_000` ✅
- All import paths match actual package structure ✅
- No invalid ModelConfig parameters (`n_heads`, `dtype`, `model`) ✅
- Plan status table updated to `complete` ✅
