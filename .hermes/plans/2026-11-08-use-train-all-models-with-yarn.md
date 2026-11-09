---
title: "Use make train-all model classes in 131k/64k run with YaRN optionality"
phase: "Phase 0"
created: "2026-11-08"
updated: "2026-11-08"
---

# Use make train-all model classes in 131k/64k run with YaRN optionality

## Goal

Replace the slow global-mixing models (v0, v0-allswa, v2, hybrid, chain-pool, composition) in the 131k/64k training script with the fast models from `make train-all` (simcot, codi, lotus, v0-coconut, v0-rlt). Add YaRN context extension flags as optional CLI arguments. No changes to `core.py`, `loop.py`, or any model files.

## Approach

### Step 1: Replace models in `TRAIN_131K_MODELS` and `MODEL_CONFIGS`

**File**: `scripts/train_131k_all.py`

Replace the current `TRAIN_131K_MODELS` list and `MODEL_CONFIGS` dict with the fast models:

```python
TRAIN_131K_MODELS = [
    "simcot",
    "codi",
    "lotus",
    "v0-coconut",
    "v0-rlt",
]
```

Add corresponding configs for each model (matching the `make train-all` parameter ranges):

```python
MODEL_CONFIGS = {
    "simcot": [(TRAIN_CTX, 128, nl) for nl in N_LAYERS],
    "codi": [(TRAIN_CTX, 128, nl) for nl in N_LAYERS],
    "lotus": [(TRAIN_CTX, 128, nl) for nl in N_LAYERS],
    "v0-coconut": [(TRAIN_CTX, 128, nl) for nl in N_LAYERS],
    "v0-rlt": [(TRAIN_CTX, 128, nl) for nl in N_LAYERS],
}
```

### Step 2: Add YaRN context extension flags to `build_command`

**File**: `scripts/train_131k_all.py`

Add YaRN parameters to `build_command()`:

```python
def build_command(
    model: str,
    total_tokens: int,
    seq_len: int,
    d_model: int,
    n_layers: int,
    dtype: str = "bf16",
    lr: float = 3e-4,
    warmup: int = 2000,
    wandb_project: str | None = None,
    data_file: str | None = None,
    compile: bool = False,
    experiment_idx: int = 0,
    min_tok_s: float | None = None,
    wandb_offline: bool = False,
    # YaRN context extension (optional)
    yarn_factor: float | None = None,
    yarn_temp: float | None = None,
    yarn_mode: str | None = None,
) -> list[str]:
```

Add YaRN flags to the command when provided:

```python
if yarn_factor is not None:
    cmd.extend(["--yarn-factor", str(yarn_factor)])
if yarn_temp is not None:
    cmd.extend(["--yarn-temp", str(yarn_temp)])
if yarn_mode is not None:
    cmd.extend(["--yarn-mode", yarn_mode])
```

### Step 3: Update the experiment loop to pass YaRN args

**File**: `scripts/train_131k_all.py`

Add YaRN parameters as optional CLI args to the script's argument parser, then pass them through when calling `build_command()`.

## Verification

1. Run with YaRN disabled (default): `python scripts/train_131k_all.py` — should use raw 4096 context
2. Run with YaRN enabled: `python scripts/train_131k_all.py --yarn-factor 8.0 --yarn-mode ntk_by_parts` — should apply context extension
3. Verify throughput is in the 50k-600k tok/s range for simcot/codi/lotus (vs 200-1800 for old models)
4. Verify losses are reasonable

## Risks

1. **Model registration**: Need to verify all 5 models (simcot, codi, lotus, v0-coconut, v0-rlt) are registered in `models.py` and `catalog.py`
2. **YaRN + model compatibility**: Some models may not support YaRN context extension; need to verify
3. **Tokenizer differences**: simcot/codi/lotus use `unicode` tokenizer; v0-coconut/v0-rlt use `amx_bpe`

## Timeline

- Step 1: Replace models (0.25 day)
- Step 2: Add YaRN flags to build_command (0.25 day)
- Step 3: Update experiment loop (0.25 day)
- Step 4: Verify and test (0.25 day)
- Total: 1 day
