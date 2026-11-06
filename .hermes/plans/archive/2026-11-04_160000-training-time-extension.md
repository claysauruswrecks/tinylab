# Training-Time Extension Support

## Goal

Add experimental support for applying YaRN/NoPE/NTK-by-parts extensions during training, not just inference. The extension methods can be applied in three modes:

1. **inference only** — extensions activate only in `torch.no_grad()` blocks (current behavior via config)
2. **training only** — extensions always active, regardless of `torch.no_grad()`
3. **both** — extensions always active (explicit, same as current config-driven behavior)

## Current State

- YaRN: `rope_with_ntk()` / `rope_with_ntk_by_parts()` called in `swa.py` when `c.yarn_factor > 1`. Temperature scaling via `scale /= c.yarn_temp`.
- NoPE: `NoPEAttention` used when `c.nope_layers > 0`. Built at model init time.
- NTK-by-parts: `rope_with_ntk_by_parts()` in `rope.py`, routed by `yarn_mode`.
- All extensions are **config-driven**: they activate when config fields are set, and the config is frozen at model build time.
- The `generate()` function in `infer.py` uses `torch.no_grad()` — so extensions are currently invisible during inference too (since they only change RoPE positions, not the model's ability to learn).

## Design

Add `extension_mode` field to `ModelConfig`:

```python
extension_mode: str = "auto"  # "auto" | "training" | "inference" | "both"
```

- **"auto"** (default): current behavior — extensions activate based on config fields (`yarn_factor > 1`, `nope_layers > 0`). No change.
- **"training"**: extensions always apply in `body()` calls (training forward pass). This means YaRN RoPE and NoPE layers are always active during `model.forward()` / `model.compiled_loss()`.
- **"inference"**: extensions only apply in `torch.no_grad()` blocks. This is the current implicit behavior — extensions are mainly useful at inference for extrapolation.
- **"both"**: extensions always apply, regardless of `torch.no_grad()`.

## Implementation Plan

### Task 2.1: Add `extension_mode` field to `ModelConfig`

- Add field to dataclass with default `"auto"`.
- Add to `known` fields in `model()`, `to_dict()`, `from_dict()`.
- Validate: only allow `"auto"`, `"training"`, `"inference"`, `"both"`.

### Task 2.2: Wire `extension_mode` into `SlidingWindowAttention.forward()`

- YaRN RoPE routing in `swa.py` currently checks `c.yarn_factor > 1`.
- With `extension_mode="training"`, YaRN RoPE should also apply even if `yarn_factor` is None/default.
- Create a helper `should_apply_yarn(c, in_grad_context)` that returns True when:
  - `extension_mode == "both"`, OR
  - `extension_mode == "training"` and we're in a grad context (no `torch.no_grad()`), OR
  - `extension_mode == "auto"` and `yarn_factor > 1`.

### Task 2.3: Wire `extension_mode` into `Block` constructor

- NoPE layers are built at model init time based on `c.nope_layers`.
- With `extension_mode="training"`, we can apply NoPE even when `nope_layers=0` by injecting NoPE blocks.
- Actually, simpler: when `extension_mode` is `"training"` or `"both"`, set `nope_layers` from config if not explicitly set, or treat `nope_layers=0` as "use pattern from `nope_pattern`".
- This is the more complex part. For the first pass, keep NoPE config-driven (only activates when `nope_layers > 0`). The `extension_mode` primarily controls YaRN/NTK.

### Task 2.4: Add CLI args for `extension_mode`

- Add `--extension-mode` to `train/cli.py`.
- Add to `train/config.py` overrides.

### Task 2.5: Write tests

- Test `extension_mode` field validation.
- Test YaRN RoPE applies in training mode.
- Test YaRN RoPE applies in inference mode (no_grad).
- Test YaRN RoPE applies in both modes.
- Test `extension_mode="auto"` with `yarn_factor=None` (no extension).
- Test `extension_mode="both"` with `yarn_factor=None` (extension applies with default factor).

## Files to Modify

1. `m2r/config.py` — add `extension_mode` field, update `known` fields
2. `tinylab/model/swa.py` — YaRN routing uses `extension_mode`
3. `tinylab/train/cli.py` — add `--extension-mode` arg
4. `tinylab/train/config.py` — add override for `extension_mode`
5. `m2r/tests/test_context_window_extensions.py` — add tests

## Trade-offs

- **Simplest approach**: just add `extension_mode` as a pass-through. YaRN always activates when `yarn_factor > 1` regardless of mode. Mode only changes whether NoPE blocks are injected at build time.
- **More flexible**: YaRN RoPE depends on `extension_mode` — it can activate even with `yarn_factor=None` (use default factor of 2.0). This lets you test YaRN effects without changing the config.
- **Decision**: Go with the flexible approach. When `extension_mode` is `"training"` or `"both"`, YaRN activates with a default factor of 2.0 if `yarn_factor` is None. NoPE activates with a default pattern if `nope_layers` is 0.
