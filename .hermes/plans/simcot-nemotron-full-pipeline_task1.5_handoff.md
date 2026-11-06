# Task 1.5 Handoff: Update API Server for SimCoT Model

## Status: completed

## Files Modified

### `/private/tinylab/m2r/api_server.py`

**Changes made:**

1. **Updated docstring** (line 8): Added usage example for simcot model type.

2. **Added `supported_model_types` to `ChatModelConfig.__slots__`** (line 62): Added `"supported_model_types"` as a slot to fix Pyright type error.

3. **Added `supported_model_types` tuple to `ChatModelConfig.__init__`** (lines 85-90): Lists all 12 supported model types including `simcot`:
   - `v0`, `v1`, `v2`, `hybrid`, `simcot`, `lotus`, `codi`, `composition`, `v0-coconut`, `v0-fprm`, `v0-rlt`, `v0-looped-sandwich`

4. **Added model type validation in `M2RChatModel.__init__`** (lines 107-114): Stores `model_type` and validates it against `supported_model_types`, raising `ValueError` for unknown types.

5. **Added model-type-specific chat templates in `M2RChatModel.chat()`** (lines 195-210): SimCoT uses `<|atom:m2rlab:simcot:turn:user|>` and `<|atom:m2rlab:simcot:turn:assistant|>` markers; all other model types continue using the v0 markers.

6. **Added `m2r-simcot` to `/v1/models` endpoint** (lines 304-309): The GET `/v1/models` now returns both `m2r-v0` and `m2r-simcot` model entries.

7. **Expanded `--model-type` CLI argument choices** (lines 349-353): Added all 12 model types as argparse choices, with `simcot` included.

## Verification Results

### Syntax Check
```
python -c "import ast; ast.parse(open('m2r/api_server.py').read())"
→ SYNTAX OK
```

### Pyright Type Check
- After adding `"supported_model_types"` to `__slots__`, no type errors remain.

### Module Import & Config Validation
- `ChatModelConfig(model_type="simcot")` loads successfully.
- `ChatModelConfig(model_type="nonexistent")` → `ValueError` with clear message listing supported types.
- `simcot in supported_model_types` → `True`.
- `v0 in supported_model_types` → `True`.

### Model Building (SimCoTModel)
- `build_model(cfg, "simcot")` → `SimCoTModel` instance.
- Forward pass: `model(idx, mask)` → logits `[1, 16384]` ✓
- Body output: 2D tensor `[1, 256]` (confirmed 2D-body model) ✓
- Has `body`, `tied_logits`, `encode` methods ✓

### API Server CLI
- `python -m m2r.api_server --help` shows `--model-type` with `simcot` in choices.
- `python -m m2r.api_server --checkpoint /tmp/fake.pt --model-type simcot` → starts server, fails at checkpoint load (expected).

### Inference Compatibility
- The existing `generate()` function in `infer.py` already handles 2D-body models (SimCoT) — it detects whether `model.body()` returns 2D or 3D output and adjusts accordingly.
- No changes needed to `infer.py` or `simcot_model.py`.

## Architecture Notes

- **SimCoT is a 2D-body model**: `body()` returns `[B, d_model]` (not `[B, T, d_model]`), so the `generate()` function's 2D-body path is used.
- **Tokenizer unchanged**: SimCoT uses the same AMX BPE tokenizer as v0 models (unicode byte-level).
- **Chat template**: SimCoT uses its own turn markers (`simcot` variant) to differentiate from v0 prompts.
- **No checkpoint exists yet**: The server successfully builds and loads a SimCoTModel, but no trained checkpoint exists. Once a SimCoT checkpoint is available, the API server will serve it with:
  ```
  python -m m2r.api_server --checkpoint checkpoints/simcot_best.pt --model-type simcot
  ```

## No Files Changed (read-only, verified compatible)
- `tinylab/model/simcot_model.py` — already has `tied_logits`, `body`, `forward` methods needed by the API server.
- `tinylab/train/models.py` — already has `@register_model("simcot")` registered.
- `m2r/infer.py` — already handles 2D-body models in `generate()`.
