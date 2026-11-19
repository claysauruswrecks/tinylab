# Plan: Fix Config Values Not Making It Into Final Model Artifact

## Problem

The final checkpoint `final_composition__d256__3l256__lr0p0001__uni__65536__20261118_1553.pt` is missing config fields that were used during training. This creates a mismatch between what the model was trained with and what is available for inference. The config pipeline has three failure modes:

1. **`Config.to_dict()` is a manual whitelist** — it only includes ~33 model fields out of 47 available, and drops most data/optim/train fields.
2. **`_apply_experiment_config()` writes to `config.model` directly** but some fields go to `args` first (e.g. `n_rounds`, `n_experts`) and never reach `config.to_dict()`.
3. **Inference doesn't read checkpoint config** — `api_server.py` builds a fresh `Config()` and only overrides a handful of fields from CLI args.

## Root Cause Analysis

### 1. `Config.to_dict()` is incomplete (config.py:592-610)

`Config.to_dict()` manually lists only these fields:

**model (33/47 fields):** d_model, n_layers, layer_types, q_heads, d_head, kv_heads, window, d_state, d_ff, d_ff_override, rope_window, vocab_size, rms_eps, rope_base, readout, logit_bias, act, n_experts, n_shared, yarn_factor, yarn_temp, yarn_mode, nope_layers, nope_pattern, nope_log_a, extension_mode, depth_sampler_mu/sigma/lam, early_exit, exit_threshold, exit_patience, max_r

**DROPPED from model:** `adaptive_softmax`, `chunks`, `k_experts`, `d_ff_e`, `route_block`, `moe_layers`, `balance_coef`, `gate`, `route_stat`, `gate_margin`, `e_start`, `grow_by`, `router_noise`, `freeze_moe_norm`

**data (3 fields):** sequence_length, seq_len_cap, tokenizer

**DROPPED from data:** `data_source`, `data_file`, `dataset_name`, `dataset_config`, `num_epochs`, `datasets`

**optim (3 fields):** lr, weight_decay, grad_clip

**DROPPED from optim:** `min_lr_ratio`, `warmup_steps`, `beta1`, `beta2`, `decay_norms`

**train (3 fields):** tokens_per_step, total_tokens, dtype

**DROPPED from train:** `seed`, `log_every`, `ckpt_every`, `val_every`, `val_tokens`, `warmup_pct`, `wandb_project`, `loss`, `full_positions`, `n_negatives`, `negatives`, `min_tok_s`, `throughput_sample_every`, `num_epochs`

### 2. Composition-specific args bypass config (main.py:122-126)

`_apply_experiment_config()` writes `n_rounds` and `n_experts` to `args`, not to `config.model`. These values are passed to `build_model()` via `model_kwargs` but never make it into the config dict saved in the checkpoint. The checkpoint shows `n_experts: 0` even though the model was built with `n_experts=3`.

### 3. Inference doesn't use checkpoint config (api_server.py:127-148)

`M2RChatModel.__init__()` creates a fresh `Config()` with defaults, then only overrides `d_model`, `n_layers`, `d_ff`, and composition-specific `n_rounds`/`n_experts` from CLI args. It does NOT load the checkpoint config to fill in other fields. This means inference uses wrong defaults for: `window`, `act`, `readout`, `q_heads`, `d_head`, `kv_heads`, `d_state`, `rms_eps`, `rope_base`, `vocab_size`, etc.

### 4. Tokenizer name is wrong in checkpoint

Checkpoint config says `tokenizer: "nvidia/NVIDIA-Nemotron-Nano-9B-v2"` but the actual training used a unicode tokenizer with 16k vocab. The YAML config says `tokenizer: unicode` but `_apply_experiment_config()` never writes `tokenizer` to `config.data.tokenizer` — it only sets `args.tokenizer_type` which is handled separately.

## Fix Strategy

### Phase 0: Source Review (before any code changes)

Read and verify the following files:
- `tinylab/config.py` — the `to_dict()` method, `from_dict()` method, and all Config subclasses
- `tinylab/train/main.py` — `_apply_experiment_config()` and `_train_stage()`
- `tinylab/train/loop.py` — `save_checkpoint()` at line 447
- `tinylab/api_server.py` — `M2RChatModel.__init__()` checkpoint loading logic

### Phase 1: Fix `Config.to_dict()` to include all fields

**File:** `tinylab/config.py`

**Changes:**
- Update `Config.to_dict()` to include ALL fields from all four config sections
- Update `ModelConfig.to_dict()` to include ALL 47 fields (or switch to `self.model_dump()` which already includes all fields)
- Update `Config.from_dict()` to handle all new fields

**Approach:** Use `self.model_dump()` for ModelConfig (it already produces all 47 fields). For Config.to_dict(), explicitly list all fields from DataConfig, OptimConfig, and TrainConfig.

### Phase 2: Fix `_apply_experiment_config()` to save composition args to config

**File:** `tinylab/train/main.py`

**Changes:**
- After setting `args.n_rounds` and `args.n_experts`, also write them to `config.model`:
  ```python
  object.__setattr__(config.model, "n_rounds", args.n_rounds)
  object.__setattr__(config.model, "n_experts", args.n_experts)
  ```
- Add `n_rounds` field to `ModelConfig` (it's missing from the Pydantic model)
- Write `config.data.tokenizer = args.tokenizer_type` after tokenizer resolution in both `train()` and `_train_stage()`

### Phase 3: Fix inference to load and use checkpoint config

**File:** `tinylab/api_server.py`

**Changes:**
- After loading checkpoint, extract `ckpt_config = ckpt.get("config", {})`
- Load checkpoint config into a Config object: `ckpt_cfg = Config.from_dict(ckpt_config)`
- Apply checkpoint config values to the inference Config, with CLI args as overrides
- For model fields: apply all fields from checkpoint config.model, not just d_model/n_layers/d_ff
- Handle the tokenizer field: if checkpoint says `unicode`, use unicode tokenizer; if it says HF tokenizer name, use amx_bpe

### Phase 4: Fix tokenizer propagation

**File:** `tinylab/train/main.py`

**Changes:**
- After tokenizer is resolved in `_train_stage()`, set `config.data.tokenizer = args.tokenizer_type`
- This ensures the checkpoint config has the correct tokenizer name

## Files to Modify

1. `tinylab/config.py` — Fix `ModelConfig.to_dict()`, `Config.to_dict()`, `Config.from_dict()`
2. `tinylab/train/main.py` — Fix `_apply_experiment_config()` and `_train_stage()` to persist composition args and tokenizer
3. `tinylab/api_server.py` — Fix `M2RChatModel.__init__()` to load and apply checkpoint config

## Test Plan

1. Save a new checkpoint and verify `config.to_dict()` includes all expected fields
2. Load the checkpoint in inference and verify all model params match training config
3. Verify tokenizer name in checkpoint matches actual tokenizer used
4. Verify composition-specific args (n_rounds, n_experts) are in checkpoint config
5. Run a generation test to verify the model produces coherent output

## Risk Assessment

- **Low risk:** Using `model_dump()` instead of manual `to_dict()` is a straightforward replacement
- **Medium risk:** Adding `n_rounds` to `ModelConfig` requires Pydantic model changes
- **Low risk:** Inference config loading is additive — checkpoint config fills in missing values
- **No breaking changes:** All changes are backward compatible — old checkpoints without new fields will use defaults

### Task E: Refactor and consolidate inference code

**Files:** `tinylab/infer.py`, `tinylab/api_server.py`

**Problems identified:**
1. **Duplicate prompt building** — `build_prompt()` in `infer.py:73-91` duplicates logic in `M2RChatModel._encode()` in `api_server.py:190-198`. Both hardcode `<|atom:tinylab:v0:turn:user:start|>` markers.
2. **Duplicate decode logic** — `decode_generation()` in `infer.py:94-105` duplicates `M2RChatModel._decode()` in `api_server.py:200-206`.
3. **Duplicate top-p sampling** — The top-p sampling code is copied verbatim in the `generate()` function for both 2D-body and 3D-body paths (lines 208-218 and 234-243). This is a 10-line block duplicated.
4. **SWA window detection is fragile** — `_get_swa_window()` (lines 113-131) uses `getattr` chain on `model.c` which may not exist on all model types.
5. **`_pad_sequence()` has a potentially infinite loop** — The `while True` loop with `continue` statements could spin forever if constraints conflict (e.g., linear attention chunk size vs SWA window).
6. **`generate()` toggles `model.train()` at end** — Line 254 calls `model.train()` which mutates state. If generation fails mid-loop, the model stays in train mode.
7. **Inference entry points are scattered** — `infer.py` has its own CLI + model loading, `api_server.py` has its own CLI + model loading. Both duplicate Config construction, tokenizer loading, and checkpoint loading logic.
8. **`inference/api.py` is a stub** — FastAPI placeholder that does nothing. Should either be implemented or removed.

**Consolidation plan:**
1. Create `tinylab/inference/common.py` with shared helpers: `build_prompt()`, `decode_generation()`, `sample_top_p()`, `load_tokenizer()`, `pad_sequence()`
2. Update `infer.py` to import from `common.py` — remove duplicate functions
3. Update `api_server.py` to import from `common.py` — remove duplicate functions
4. Implement or remove `inference/api.py` (FastAPI stub)
5. Add `n_rounds` field to `ModelConfig` (needed for Task B)
6. Add safety guard to `_pad_sequence()` — max iterations cap
7. Fix `generate()` to use `with model._inference_mode():` or save/restore train state

**Files to create:**
- `tinylab/inference/common.py` — shared inference helpers

**Files to modify:**
- `tinylab/infer.py` — replace duplicates with imports
- `tinylab/api_server.py` — replace duplicates with imports
- `tinylab/inference/api.py` — implement or remove
- `tinylab/config.py` — add `n_rounds` field to ModelConfig

## Implementation Order

1. **Task A:** Fix `Config.to_dict()` — add missing fields to all four sections
2. **Task B:** Fix `_apply_experiment_config()` — persist n_rounds/n_experts/tokenizer to config
3. **Task C:** Fix inference — load and apply checkpoint config in api_server.py
4. **Task D:** Verify with a new checkpoint and generation test
5. **Task E:** Refactor and consolidate inference code — extract shared helpers, remove duplicates

## Completion Status

| Task | Status | Changes |
|------|--------|---------|
| A | ✓ DONE | `config.py`: `ModelConfig.to_dict()` uses `model_dump()`. `Config.to_dict()` includes all 82 fields. |
| B | ✓ DONE | `config.py`: Added `n_rounds` to `ModelConfig`. `main.py`: persist `n_rounds`/`n_experts`/`tokenizer` to config. |
| C | ✓ DONE | `api_server.py`: Load checkpoint config, apply all fields, auto-detect tokenizer. |
| D | PENDING | Needs new training run to verify checkpoint has complete config. |
| E | ✓ DONE | Created `inference/common.py` with 8 shared helpers. Updated `infer.py` and `api_server.py` to import from it. Removed duplicate top-p sampling (20 lines), duplicate prompt building, duplicate decode logic. Added safety cap to `_pad_sequence()` infinite loop. Fixed `generate()` to not mutate model state. Implemented `inference/api.py` as re-export stub. |
