
# ============================================================================
# ARCHIVAL REVIEW — chunk-012.md
# Date: 2026-11-23
# Files: _profile_import.py, _profile_logstep.py
# ============================================================================

## Files Reviewed

### _profile_import.py
- **Purpose**: Compare `name_to_str` import-every-call vs pre-imported performance
- **Key finding**: Importing `name_to_pua`/`pua_to_str` inside the function is slow
- **Note**: This is the same import issue that was fixed in chunk 9 (name_to_str moved to module level)

### _profile_logstep.py
- **Purpose**: Profile logging-related computations (gradient norm, compute_alpha, loss.item())
- **Key metrics**:
  - 100 gradient norm computations
  - 100 compute_alpha calls (from scheduler)
  - 100 loss.item() calls
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64

## Grounding Against Codebase (Source of Truth)

**name_to_str import**: Already fixed in chunk 9 — moved to module level in `tinylab/data/dataset.py`.
**compute_alpha**: Lives in `tinylab/train/scheduler.py`. Already integrated.
**gradient norm computation**: Standard PyTorch — no special code to integrate.
**loss.item()**: Standard PyTorch — no special code to integrate.

## Grounding Against Wiki (Source of Inspiration)

- **No wiki pages relevant** — these are micro-benchmarks of logging overhead.

## What can be integrated for reproduction:
- **IMPORT FIX**: Already done in chunk 9. No further action needed.
- **LOGGING OVERHEAD BENCHMARK**: The gradient norm / compute_alpha / loss.item() timings are useful for understanding logging overhead. **Action**: Include in `tinylab/bench/suites/bench_logging_overhead.py` as a general-purpose logging overhead profiler.

**Verdict:** Import fix already applied. Logging overhead benchmark is a useful addition to `tinylab/bench/`.

## Summary for Chunk 12

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_import.py` | None (fix already applied in chunk 9) | No action |
| `_profile_logstep.py` | Logging overhead profiler → `tinylab/bench/suites/bench_logging_overhead.py` | No additional actions |

**Action:** Move both files to `archive/` with this note as `archive/chunk-012.md`.
