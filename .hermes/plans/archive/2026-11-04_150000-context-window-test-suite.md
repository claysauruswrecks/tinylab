---
title: "Test suite for YaRN/NoPE/NTK-by-parts coverage gaps"
status: planning
created: 2026-11-04
---

# Test Suite for YaRN/NoPE/NTK-by-parts Coverage Gaps

## Goal
Write and run unit tests to fill all 8 gap categories identified in the coverage audit. No subagents.

## Gap Categories

1. **rope.py** — `rope_with_ntk()` and `rope_with_ntk_by_parts()` direct unit tests
2. **swa.py** — `yarn_temp`, `yarn_factor`, `yarn_mode` routing, SDPA scale
3. **codi_model.py** — `nope_layers` wiring, backward compat, mixed blocks
4. **composition_model.py** — same as codi
5. **simcot_model.py** — same as codi
6. **nope_attention.py** — unit tests (currently only benchmark timing)
7. **config.py** — `yarn_mode`, `yarn_factor`, `yarn_temp`, `nope_layers` fields, roundtrip
8. **cli.py** — `--yarn-mode`, `--yarn-factor`, `--yarn-temp`, `--nope-layers` args

## Strategy
One new test file: `m2r/tests/test_context_window_extensions.py`

Organized into classes matching each gap category. Each test is small, focused, and uses the existing `_make_config` helper pattern from `test_model_components.py`.

## Test Plan

### Class TestNTKRoPE
- `test_rope_with_ntk_output_shape` — shape matches input
- `test_rope_with_ntk_nonlinear` — ntk_factor > 1 changes output vs base rope
- `test_rope_with_ntk_by_parts_output_shape` — shape matches input
- `test_rope_with_ntk_by_parts_nonlinear` — ntk_factor > 1 changes output
- `test_rope_with_ntk_by_parts_identity` — ntk_factor=1.0 equals rope()
- `test_rope_with_ntk_by_parts_gradient_flow` — backward works

### Class TestYaRNSWA
- `test_swa_yarn_temp_forward` — yarn_temp doesn't break forward
- `test_swa_yarn_temp_gradient_flow` — backward works with yarn_temp
- `test_swa_yarn_factor_forward` — yarn_factor doesn't break forward
- `test_swa_yarn_factor_gradient_flow` — backward works with yarn_factor
- `test_swa_yarn_mode_ntk` — yarn_mode="ntk" routes to rope_with_ntk
- `test_swa_yarn_mode_ntk_by_parts` — yarn_mode="ntk_by_parts" routes to rope_with_ntk_by_parts
- `test_swa_yarn_temp_affects_scale` — verify scale /= yarn_temp numerically

### Class TestCodiNoPE
- `test_codi_nope_layers_zero` — backward compat, all SWA blocks
- `test_codi_nope_layers_one` — first block is NoPE
- `test_codi_nope_layers_mixed_sequence` — correct [nope, swa, ...] order
- `test_codi_nope_forward` — forward pass works
- `test_codi_nope_gradient_flow` — backward works
- `test_codi_nope_loss_finite` — loss is finite and positive

### Class TestCompositionNoPE
- `test_composition_nope_layers_zero` — backward compat, all SWA blocks
- `test_composition_nope_layers_one` — first block is NoPE
- `test_composition_nope_layers_mixed_sequence` — correct [nope, swa, ...] order
- `test_composition_nope_forward` — forward pass works
- `test_composition_nope_gradient_flow` — backward works
- `test_composition_nope_loss_finite` — loss is finite and positive

### Class TestSimCoTNoPE
- `test_simcot_nope_layers_zero` — backward compat, all SWA blocks
- `test_simcot_nope_layers_one` — first block is NoPE
- `test_simcot_nope_layers_mixed_sequence` — correct [nope, swa, ...] order
- `test_simcot_nope_forward` — forward pass works
- `test_simcot_nope_gradient_flow` — backward works
- `test_simcot_nope_loss_finite` — loss is finite and positive

### Class TestNoPEAttention
- `test_nope_attn_init` — NoPEAttention initializes
- `test_nope_attn_forward_shape` — output shape matches expected
- `test_nope_attn_forward_finite` — output is finite
- `test_nope_attn_gradient_flow` — backward works
- `test_nope_attn_log_a` — log_a parameter is used (different values → different outputs)

### Class TestConfigFields
- `test_config_yarn_mode_default` — default is "ntk"
- `test_config_yarn_mode_ntk_by_parts` — accepts "ntk_by_parts"
- `test_config_yarn_factor` — accepts float
- `test_config_yarn_temp` — accepts float
- `test_config_nope_layers` — accepts int
- `test_config_nope_pattern` — accepts string
- `test_config_roundtrip` — to_dict → from_dict preserves all fields

### Class TestCLIArgs
- `test_cli_yarn_mode_arg` — --yarn-mode is accepted
- `test_cli_yarn_factor_arg` — --yarn-factor is accepted
- `test_cli_yarn_temp_arg` — --yarn-temp is accepted
- `test_cli_nope_layers_arg` — --nope-layers is accepted

## File Structure
```
m2r/tests/test_context_window_extensions.py
├── _make_config() helper
├── TestNTKRoPE
├── TestYaRNSWA
├── TestCodiNoPE
├── TestCompositionNoPE
├── TestSimCoTNoPE
├── TestNoPEAttention
├── TestConfigFields
└── TestCLIArgs
```

## Execution Order
1. Write the test file
2. Run all tests
3. Fix any failures
4. Commit
