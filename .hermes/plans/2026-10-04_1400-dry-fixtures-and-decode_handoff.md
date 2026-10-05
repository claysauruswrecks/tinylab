# Handoff: DRY Fixtures and Decode Functions

**Plan slug:** `2026-10-04_1400-dry-fixtures-and-decode`
**Status:** COMPLETE

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | complete | (manual review, no commit needed) |
| 1.1 Move config/mask/x fixtures to conftest.py | complete | `4c5d0d1` |
| 1.2 Consolidate _make_config in test_model_components.py | complete | `753752f` |
| 1.3 Import decode functions from train.py in test_pua_decoding.py | complete | `8b6058e` |
| 1.4 Extract TiedReadoutMixin for emb/flat_bias/tied_logits | complete | `e5e7c06` |
| Handoff | complete | — |

## Bugs or gaps found during verification

- **Pre-existing failure:** `test_depth_sampler.py::TestIterativeSupervisionCompatibility::test_full_loss_with_depth_sampler` fails with `Loss should be positive` (assertion `-1.2780e+14 > 0`). This was failing before our changes and is unrelated to any fixture/refactor work.
- **lotus_model.py class change missed initially:** Subagent added the import but not the `TiedReadoutMixin` to the class bases. Fixed mid-flight.
- **Type annotation fix:** `emb` return type changed from `torch.nn.Embedding` to `torch.nn.Parameter` to match actual model usage.

## Test results

- **Overall:** 190 passed, 1 pre-existing failure (depth sampler loss)
- `test_depth_sampler.py`: 39 passed, 1 pre-existing failure
- `test_loop_block.py`: 27 passed
- `test_sandwich_model.py`: 34 passed
- `test_model_components.py`: 35 passed
- `test_pua_decoding.py`: 11 passed
- `test_coconut.py`: 6 passed
- `test_snapshot_decoding.py`: 10 passed
- `test_snapshot_rendering.py`: 10 passed
- `test_training_loop.py`: 14 passed

## Out-of-scope items

- **`full_loss` duplication across 12 model files:** Noted in scan but not refactored — each model's `full_loss` body differs (different reshaping, target slicing). Not a good candidate for extraction.
- **`stored_params` duplication (14 occurrences):** Mostly identical but already on a common interface; low priority.
- **`touched` duplication (9 occurrences):** Model-specific implementations, not a good candidate.

## Net results

| Task | Files changed | Lines added | Lines removed | Net |
|------|--------------|-------------|---------------|-----|
| 1.1 Fixtures to conftest.py | 4 | 37 | -75 | -38 |
| 1.2 _make_config consolidation | 1 | 42 | -95 | -53 |
| 1.3 Decode function dedup | 2 | 21 | -66 | -45 |
| 1.4 TiedReadoutMixin | 5 | 41 | -80 | -39 |
| **Total** | **12** | **141** | **-316** | **-175** |

## Next steps

No further tasks in this plan. The codebase is cleaner with 175 fewer lines of duplicate code.
