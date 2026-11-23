
# ============================================================================
# ARCHIVAL REVIEW — chunk-013.md
# Date: 2026-11-23
# Files: _profile_mask.py, _profile_opt.py
# ============================================================================

## Files Reviewed

### _profile_mask.py
- **Purpose**: Debug mask shape alignment with padded sequences
- **Key check**: `swa_mask()` shape vs `_pad_to_fit()` output
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Key finding**: Mask is [1, W, 2W] = [1, 64, 128]; padded idx shape is [1, new_T]

### _profile_opt.py
- **Purpose**: Profile optimizer step + zero_grad overhead
- **Key metric**: 100 optimizer.step() + zero_grad() calls time
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64

## Grounding Against Codebase (Source of Truth)

**swa_mask**: Lives in `tinylab/model/swa.py`. Already integrated.
**_pad_to_fit**: Lives in `tinylab/train/loop.py`. Already integrated.
**SimCoTModel**: Lives in `tinylab/model/simcot_model.py`. Already integrated.
**AdamW optimizer**: Standard PyTorch — no special code to integrate.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- `wiki/concepts/banded-swa.md` — Documents SWA masking strategy

## What can be integrated for reproduction:
- **MASK SHAPE DEBUG**: The mask/sequence alignment check is a useful debug pattern. **Action**: Include in `tinylab/bench/suites/bench_mask_alignment.py` as a debug utility.
- **OPTIMIZER OVERHEAD**: The optimizer step timing is useful for understanding training bottlenecks. **Action**: Include in `tinylab/bench/suites/bench_training_step.py` as an "opt-only" mode.

**Verdict:** Minor code integration. The mask alignment debug and optimizer-only timing are useful additions to bench suites.

## Summary for Chunk 13

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_mask.py` | Mask alignment debug → `tinylab/bench/suites/bench_mask_alignment.py` | No additional actions |
| `_profile_opt.py` | Optimizer-only timing → `tinylab/bench/suites/bench_training_step.py` | No additional actions |

**Action:** Move both files to `archive/` with this note as `archive/chunk-013.md`.
