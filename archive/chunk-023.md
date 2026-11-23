
# ============================================================================
# ARCHIVAL REVIEW — chunk-023.md
# Date: 2026-11-23
# Files: train_131k_all.py (and variants), train_codi_allswa_v37.py
# ============================================================================

## Files Reviewed

### train_131k_all.py (and .noyarn, .orig, .yarn variants)
- **Purpose**: Train 131k context models — multiple variants for YaRN context extension testing
- **Variants**: .orig (no YaRN), .yarn (with YaRN), .noyarn (explicit no YaRN)
- **Note**: Near-duplicates with different YaRN config toggles

### train_codi_allswa_v37.py
- **Purpose**: V37 — CODI (Co-Designed Inference) with all-SWA architecture
- **Model**: `codi-allswa`, d_model=256, n_layers=6, d_mem=16, window=64
- **Key features**: gru-sequence-loss, scheduled-sampling, banned-tokens pua-safe
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Note**: Similar pattern to other v-scripts — subprocess call to `python -m tinylab.train`

## Grounding Against Codebase (Source of Truth)

**CODI model**: Lives in `tinylab/model/` (check for `codi_allswa` model registration).
**tinylab.train**: Already integrated.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/fastsimcot-collapse-experiment-suite.md` — Documents FastSimCoT experiments
- **MISSING**: No wiki page for CODI architecture

## What can be integrated for reproduction:
- **train_131k_all.py variants**: Near-duplicates. The YaRN config toggles are useful. **Action**: Include in `tinylab/bench/suites/bench_131k_context.py` as YaRN toggle variants.
- **train_codi_allswa_v37.py**: The CODI model is a distinct architecture. **Action**: Verify CODI model is registered in `tinylab/model/`. If not, add it. Document in wiki.

**Verdict:** train_131k_all.py variants → bench suite. train_codi_allswa_v37.py → verify CODI model exists.

## Summary for Chunk 23

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `train_131k_all.py` (all variants) | YaRN toggle bench → `tinylab/bench/suites/bench_131k_context.py` | Document datasets in wiki |
| `train_codi_allswa_v37.py` | Verify CODI model registration | Add CODI wiki page |

**Action:** Move all files to `archive/` with this note as `archive/chunk-023.md`.
