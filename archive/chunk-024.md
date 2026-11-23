
# ============================================================================
# ARCHIVAL REVIEW — chunk-024.md
# Date: 2026-11-23
# Files: train_fastsimcot_*.py (42 files, batch review)
# ============================================================================

## Files Reviewed

42 FastSimCoT training scripts (v3 through v43), covering:
- **v3-v9**: Baseline fastsimcot experiments (different seq lengths, windows, init)
- **v10-v12**: BPE tokenizer experiments (bpe, banned, ascii-only, large capacity)
- **v13-v14**: GRU sequence loss, mixed training
- **v15-v17**: Xavier init variants
- **v18**: Orthogonal init
- **v19-v23**: PUA-safe ban modes (safe, banned, safe+wired, unicode)
- **v24-v26**: BPE + BCE loss variants
- **v27-v30**: Unicode baseline, continuation, larger, lower lr
- **v32-v37**: Various fastsimcot configs (AR loss, AR window, etc.)
- **v33_ar_loss, v34_ar_short, v42_ar**: Autoregressive loss variants
- **v43**: Final fastsimcot config

## Grounding Against Codebase (Source of Truth)

**fastsimcot model**: Lives in `tinylab/model/` as `fastsimcot` registration.
**train_base.py**: The reproduction engine — all 42 scripts import from this or use similar `build_cmd()` patterns.
**consolidated_experiments.py**: Documents all 42 experiments with their configs and outcomes.
**fastsimcot-banned255.json**: Ban list used by v20, v21, v22, v23, v26.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/fastsimcot-collapse-experiment-suite.md` — Documents FastSimCoT experiments
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset
- **MISSING**: No wiki page for `NemotronPretrainDataset`

## What can be integrated for reproduction:
- **train_base.py (CRITICAL)**: Already identified in chunk 22 as the reproduction engine. All 42 scripts derive from it.
- **consolidated_experiments.py**: Documents all 42 experiments. **Action**: Keep in `scripts/` as reference. Create YAML configs in `experiments/` that mirror `build_cmd()` defaults.
- **fastsimcot-banned255.json**: Used by multiple scripts. **Action**: Keep in `models/` as canonical ban list.
- **YAML configs**: The 42 fastsimcot variants need YAML configs in `experiments/` for reproducibility. **Action**: Create YAML configs for each unique experiment.

**Verdict:** These 42 scripts are CLI wrappers around `python -m tinylab.train`. The actual reproduction is via `train_base.py` + `consolidated_experiments.py` + `fastsimcot-banned255.json`. Move all 42 to `archive/` with this note.

## Summary for Chunk 24

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `train_fastsimcot_*.py` (42 files) | None (CLI wrappers) | Create YAML configs in experiments/ |
| `train_base.py` | **KEEP** — reproduction engine | Document in wiki |
| `consolidated_experiments.py` | **KEEP** — experiment reference | Document in wiki |
| `fastsimcot-banned255.json` | **KEEP** — canonical ban list | Document in wiki |

**Action:** Move all 42 fastsimcot scripts to `archive/`. Keep `train_base.py`, `consolidated_experiments.py`, `fastsimcot-banned255.json`. Write review note as `archive/chunk-024.md`.
