
# ============================================================================
# ARCHIVAL REVIEW — chunk-022.md
# Date: 2026-11-23
# Files: train_131k.py, train_base.py
# ============================================================================

## Files Reviewed

### train_131k.py
- **Purpose**: Train fastest 131k context models (v2, v0-allswa-4l) at 131,072 context length
- **Model**: Uses `python -m tinylab.train` via subprocess
- **Key features**: Hang detection (5-min timeout), log parsing, parallel config grid
- **Note**: This is a wrapper around `tinylab.train` — the actual model code is in `tinylab/model/`

### train_base.py
- **Purpose**: Shared training configuration for FastSimCoT experiments (CRITICAL REPRODUCTION ASSET)
- **Key functions**: `build_cmd()` — builds full training command from defaults + variant flags
- **Key flags**: model, d_model, n_layers, window, tokenizer_type, banned_tokens, bce_loss, init_scheme, gru_sequence_loss, autoregressive_loss
- **Note**: This is the **primary reproduction engine** for all 42+ fastsimcot variants
- **Also**: `build_cmd_hf()` — HuggingFace Nemotron dataset support (pretrain, sft_math, sft_code)

## Grounding Against Codebase (Source of Truth)

**tinylab.train**: Already integrated in `tinylab/train/main.py`.
**NemotronPretrainDataset**: Already integrated in `tinylab/data/nemotron_datasets.py`.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/fastsimcot-collapse-experiment-suite.md` — Documents FastSimCoT experiments
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset
- **MISSING**: No wiki page for `NemotronPretrainDataset`

## What can be integrated for reproduction:
- **train_base.py (CRITICAL)**: This is the **reproduction engine** for all fastsimcot variants. **Action**: Keep `train_base.py` in `scripts/` as the canonical reproduction config. Create YAML configs in `experiments/` that mirror `build_cmd()` defaults.
- **train_131k.py**: The hang detection and parallel config grid are useful. **Action**: Include in `tinylab/bench/suites/bench_131k_context.py` as a 131k context training bench.
- **DATASET SOURCE**: Document LittleCurriculum-Chat and Nemotron datasets in wiki.

**Verdict:** train_base.py is critical — it must be preserved and documented. train_131k.py has useful patterns for bench suites.

## Summary for Chunk 22

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `train_base.py` | **KEEP** — canonical reproduction config | Create YAML configs in experiments/ |
| `train_131k.py` | 131k context bench → `tinylab/bench/suites/bench_131k_context.py` | Document datasets in wiki |

**Action:** Move train_131k.py to `archive/`. **KEEP** train_base.py in `scripts/` as reproduction engine. Write review note as `archive/chunk-022.md`.
