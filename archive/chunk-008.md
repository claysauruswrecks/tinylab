
# ============================================================================
# ARCHIVAL REVIEW — chunk-008.md
# Date: 2026-11-23
# Files: _profile_dataloader.py, _profile_dtype.py
# ============================================================================

## Files Reviewed

### _profile_dataloader.py
- **Purpose**: Full training step profiling (data → forward + backward → optimizer step)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Data source**: `LittleCurriculum-Chat/math.parquet` (HuggingFace snapshot `16eaf62`)
- **Key metric**: Step timing breakdown (data/fwd+bwd/opt/other) + avg throughput
- **Key functions**: `create_dataloader()`, `model.full_loss()`, `optimizer.step()`

### _profile_dtype.py
- **Purpose**: Quick dtype check for model parameters
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Key check**: `param.dtype` for first parameter

## Grounding Against Codebase (Source of Truth)

**SimCoTModel**: Lives in `tinylab/model/simcot_model.py`. Both scripts use the same model.
**ModelConfig**: Lives in `tinylab/config.py`. Both scripts use the same config.
**swa_mask**: Lives in `tinylab/model/swa.py`. Used in `_profile_dataloader.py`.
**create_dataloader**: Lives in `tinylab/data/dataset.py`. Used in `_profile_dataloader.py`.
**_profile_dtype.py** is trivially simple — just a dtype check. No code to integrate.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- `wiki/concepts/banded-swa.md` — Documents SWA masking strategy
- **MISSING**: No wiki page for the full training step profiling methodology

## What can be integrated for reproduction:
- **FULL STEP PROFILING METHODOLOGY**: The 4-phase timing breakdown (data → fwd+bwd → opt → other) is a useful template for understanding training bottlenecks. **Action**: Move to `tinylab/bench/suites/bench_training_step.py` as a general-purpose training step profiler.
- **MODEL CONFIG**: The SimCoT config (d=128, l=3, w=64, v=16384) needs a YAML config file for reproducible re-runs. **Action needed**: Add to `bench/yaml_configs/simcot-d128-l3-w64.yaml`.
- **REPRODUCTION PACKAGE**: The wiki has architecture docs but not the exact config + profiling methodology. **Action**: Create YAML config + bench suite for reproducible full-step profiling.

**Verdict:** Partial integration needed. Move the 4-step training profiler to `tinylab/bench/`. Create YAML config for the SimCoT model. No code to integrate from `_profile_dtype.py` (trivial dtype check).

## Summary for Chunk 8

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_dataloader.py` | 4-phase profiler → `tinylab/bench/suites/bench_training_step.py` | YAML config for SimCoT d=128/l=3/w=64 |
| `_profile_dtype.py` | None (trivial dtype check) | No action needed |

**Action:** Move both files to `archive/` with this note as `archive/chunk-008.md`.
