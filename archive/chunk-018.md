
# ============================================================================
# ARCHIVAL REVIEW — chunk-018.md
# Date: 2026-11-23
# Files: _profile_training_loop.py, _profile_wandb.py
# ============================================================================

## Files Reviewed

### _profile_training_loop.py
- **Purpose**: Profile full training loop (24 steps with W&B init + dataloader)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Key metric**: 24-step avg time + throughput
- **Note**: Near-duplicate of `_profile_full_step.py` (chunk 10) — same methodology

### _profile_wandb.py
- **Purpose**: Profile W&B logging overhead (100 wandb.log calls with 15 metrics)
- **Key metric**: 100 wandb.log calls time
- **Note**: W&B logging overhead is useful for understanding training I/O cost

## Grounding Against Codebase (Source of Truth)

**training_loop**: Lives in `tinylab/train/loop.py`. Already integrated.
**create_dataloader**: Lives in `tinylab/data/dataset.py`. Already integrated.
**SimCoTModel/full_loss/swa_mask/AdamW**: All already integrated.
**wandb**: Standard W&B library — no special code to integrate.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset

## What can be integrated for reproduction:
- **W&B LOGGING BENCHMARK**: The wandb.log overhead measurement is useful. **Action**: Include in `tinylab/bench/suites/bench_logging_overhead.py` (chunk 12's logging bench) as a W&B component.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file needs documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md`.

**Verdict:** Minor code integration. W&B logging overhead is a useful bench addition. Document LittleCurriculum-Chat in the wiki.

## Summary for Chunk 18

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_training_loop.py` | None (near-duplicate of chunk 10) | No action |
| `_profile_wandb.py` | W&B logging overhead → `tinylab/bench/suites/bench_logging_overhead.py` | Document LittleCurriculum-Chat in wiki |

**Action:** Move both files to `archive/` with this note as `archive/chunk-018.md`.
