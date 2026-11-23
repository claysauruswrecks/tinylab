
# ============================================================================
# ARCHIVAL REVIEW — chunk-014.md
# Date: 2026-11-23
# Files: _profile_pad.py, _profile_print.py
# ============================================================================

## Files Reviewed

### _profile_pad.py
- **Purpose**: Profile `_pad_to_fit()` overhead (pad idx + labels + loss_mask, 100x)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Key metric**: 100 _pad_to_fit calls time

### _profile_print.py
- **Purpose**: Profile print statement overhead (100 formatted print calls with flush=True)
- **Key metric**: 100 print calls time — useful for understanding logging I/O cost

## Grounding Against Codebase (Source of Truth)

**_pad_to_fit**: Lives in `tinylab/train/loop.py`. Already integrated.
**SimCoTModel**: Lives in `tinylab/model/simcot_model.py`. Already integrated.
**print/flush**: Standard Python I/O — no special code to integrate.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture

## What can be integrated for reproduction:
- **PAD TIMING**: The `_pad_to_fit` overhead measurement is useful for understanding padding cost. **Action**: Include in `tinylab/bench/suites/bench_padding_overhead.py` as a general-purpose padding profiler.
- **PRINT OVERHEAD**: The print/flush timing is useful for understanding logging I/O cost. **Action**: Include in `tinylab/bench/suites/bench_logging_overhead.py` (chunk 12's logging bench) as an I/O component.

**Verdict:** Minor code integration. Padding profiler and print overhead are useful bench additions.

## Summary for Chunk 14

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_pad.py` | Padding profiler → `tinylab/bench/suites/bench_padding_overhead.py` | No additional actions |
| `_profile_print.py` | Print/flush overhead → `tinylab/bench/suites/bench_logging_overhead.py` | No additional actions |

**Action:** Move both files to `archive/` with this note as `archive/chunk-014.md`.
