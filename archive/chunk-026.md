
# ============================================================================
# ARCHIVAL REVIEW — chunk-026.md
# Date: 2026-11-23
# Files: train_hybrid_v41.py, train_nemotron_pretrain.py, train_nemotron_sft.py,
#        inspect_nemotron_oc.py, inspect_nemotron_pretrain.py, inspect_nemotron_sft.py
# ============================================================================

## Files Reviewed

### train_hybrid_v41.py
- **Purpose**: V41 hybrid-allswa — Mixed SWA/Lin architecture with SimCoT structured memory
- **Model**: `hybrid`, layer_types="swa,lin,swa,lin,swa,lin", GRU memory
- **Key insight**: Mixed SWA/Lin breaks autoregressive repetition loop

### train_nemotron_pretrain.py
- **Purpose**: Train AMX V0 on NVIDIA Nemotron Pretraining-Specialized-v1.1
- **Model**: `v0`, tokenizer `amx_bpe`
- **Dataset**: `NemotronPretrainDataset` (4 configs, round-robin)
- **Note**: Uses `NemotronPretrainDataset` wrapper around `TokenizedDataset`

### train_nemotron_sft.py
- **Purpose**: Train on Nemotron SFT datasets (math, code)
- **Model**: Likely `v0` or `fastsimcot`
- **Dataset**: Nemotron SFT datasets

### inspect_nemotron_oc.py, inspect_nemotron_pretrain.py, inspect_nemotron_sft.py
- **Purpose**: Inspect/analyze Nemotron datasets (pretrain, SFT, OpenCodeReasoning)
- **Note**: Data inspection scripts — useful for understanding dataset properties

## Grounding Against Codebase (Source of Truth)

**NemotronPretrainDataset**: Lives in `tinylab/data/nemotron_datasets.py`. Already integrated.
**Hybrid model**: Lives in `tinylab/model/` (check for `hybrid` registration).

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/nemotron-datasets.md` — Documents Nemotron datasets
- **MISSING**: No wiki page for Nemotron SFT datasets (math, code)
- **MISSING**: No wiki page for `inspect_nemotron_*.py` methodology

## What can be integrated for reproduction:
- **train_hybrid_v41.py**: The hybrid architecture is a distinct model variant. **Action**: Verify `hybrid` model is registered in `tinylab/model/`. Document in wiki.
- **train_nemotron_pretrain.py**: The `NemotronPretrainDataset` wrapper is useful. **Action**: Already integrated in `tinylab/data/nemotron_datasets.py`. Document in wiki.
- **train_nemotron_sft.py**: SFT training on Nemotron data. **Action**: Document in wiki.
- **inspect_nemotron_*.py**: Data inspection scripts. **Action**: Move to `tinylab/data/inspect_*.py` as data analysis utilities.

**Verdict:** Minor code integration. Hybrid model verification needed. Data inspection scripts → `tinylab/data/`.

## Summary for Chunk 26

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `train_hybrid_v41.py` | Verify hybrid model registration | Document hybrid in wiki |
| `train_nemotron_pretrain.py` | None (NemotronPretrainDataset already integrated) | Document Nemotron datasets in wiki |
| `train_nemotron_sft.py` | None (CLI wrapper) | Document Nemotron SFT in wiki |
| `inspect_nemotron_*.py` (3 files) | Data inspection → `tinylab/data/inspect_*.py` | — |

**Action:** Move all files to `archive/` with this note as `archive/chunk-026.md`.
