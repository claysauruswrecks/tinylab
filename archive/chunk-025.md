
# ============================================================================
# ARCHIVAL REVIEW — chunk-025.md
# Date: 2026-11-23
# Files: train_simcot_*.py (5 files), train_simv1_fast.py, train_v0_unicode.py,
#        train_v1_bpe.py, train_v1_comparison.sh, train_v1_pure_lin.py,
#        train_v1_unicode.py
# ============================================================================

## Files Reviewed

### train_simcot_*.py (5 files)
- **train_simcot_allswa_v36.py**: V36 simcot-allswa — single-path all-SWA with GRU memory
- **train_simcot_allswa_v38.py**: V38 simcot-allswa — mixed SWA/Lin architecture
- **train_simcot_allswa_v39.py**: V39 simcot-allswa — larger capacity variant
- **train_simcot_allswa_v40.py**: V40 simcot-allswa — larger window variant
- **train_simcot_math.py**: SimCoT trained on math data

### train_simv1_fast.py
- **Purpose**: SimV1 fast training (likely early SimCoT variant)

### train_v0_unicode.py, train_v1_bpe.py, train_v1_unicode.py
- **Purpose**: V0 and V1 experiments — early model architecture tests
- **v0**: Likely the AMX V0 model (from `train_nemotron_pretrain.py` context)
- **v1**: BPE and unicode tokenizer experiments

### train_v1_pure_lin.py
- **Purpose**: V1 with pure Linear Attention (no SWA)

### train_v1_comparison.sh
- **Purpose**: Shell script comparing V1 training variants

## Grounding Against Codebase (Source of Truth)

**SimCoT model**: Lives in `tinylab/model/simcot_model.py`.
**Composition model**: Lives in `tinylab/model/composition_model.py`.
**tinylab.train**: Already integrated.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- `wiki/concepts/fastsimcot-collapse-experiment-suite.md` — Documents FastSimCoT experiments
- **MISSING**: No wiki page for SimV1 architecture
- **MISSING**: No wiki page for V0/V1 architecture

## What can be integrated for reproduction:
- **train_simcot_allswa_v36-40**: These are distinct experiments. **Action**: Include in `consolidated_experiments.py` (already documented). Create YAML configs.
- **train_simv1_fast.py, train_v0_unicode.py, train_v1_*.py**: Early experiments. **Action**: Verify V0/V1 models are registered in `tinylab/model/`. Document in wiki.
- **train_v1_comparison.sh**: Shell script comparing variants. **Action**: Convert to bench suite if useful.

**Verdict:** All files are CLI wrappers around `python -m tinylab.train`. Move to `archive/`. Document in wiki.

## Summary for Chunk 25

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `train_simcot_*.py` (5 files) | None (CLI wrappers) | Create YAML configs |
| `train_simv1_fast.py` | None (CLI wrapper) | Document SimV1 in wiki |
| `train_v0_unicode.py`, `train_v1_*.py` | None (CLI wrappers) | Document V0/V1 in wiki |
| `train_v1_comparison.sh` | Convert to bench suite if useful | — |

**Action:** Move all files to `archive/` with this note as `archive/chunk-025.md`.
