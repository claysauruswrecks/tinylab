# Repo Cleanup + README Rewrite Plan

**Date:** 2026-11-06  
**Goal:** Remove stray artifacts, reorganize, rewrite README to match actual codebase scope.

## Phase 0: Source Review ✅
Done — surveyed all items below.

## Phase 1: Remove Stray Artifacts

### Delete (not tracked as useful code/docs):
1. `wandb/` — 875 files, 171 MB. W&B local cache. Not needed in repo.
2. `wandb-data/` — 729 files, 49 MB. W&B local cache. Not needed in repo.
3. `wandb_analysis.json` — single JSON analysis file.
4. `logs/` — 3 small log files. Old training logs, not useful.
5. `research_notes/` — 3 small markdown files. Historical notes, covered in wiki.
6. `other-project/` — single `.exists` file. Empty placeholder.
7. `m2r.egg-info/` — old build artifacts from m2r namespace.
8. `schema.md` — wiki schema doc, covered in `wiki/SCHEMA.md`.
9. `bench/20261104_140139/` — empty bench run directory.
10. `bench/output/` — old bench output (redundant with `bench/` runner output).

### Keep (useful artifacts):
1. `checkpoints/` — 32 model checkpoints (2.8 GB). Keep but add `.gitkeep` + note in README.
2. `plans/` — 3 active planning docs. Keep.
3. `__init__.py` (root) — namespace package marker. Keep.
4. `test_stored_params.py` — useful test script. Keep.
5. `.env` — **DO NOT COMMIT** (has API keys). Add to `.gitignore` if not already.

### Clean up stray backup files:
- All `*.py''` files (macOS sed backup artifacts) in `tinylab/model/`, `tinylab/train/`, etc.

## Phase 2: Rewrite README.md

### Structure:
1. **Header** — name, tagline, badges (license, python, status)
2. **What this is** — tinylab is a research codebase for tiny causal LMs, built for single-core CPU training on Apple AMX hardware
3. **What it builds on** — cite amx-reasoning-v1-instruct, LittleLearner, FastSimCoT lineage
4. **How to cite** — `CITATION.cff` file + BibTeX block in README
5. **Quick start** — install, import, build a model, run a forward pass
6. **Model variants** — table of all 16+ model types with one-line descriptions
7. **Training** — overview of training pipeline, trainers (GRPO, Star, TPT, KLPO), logging
8. **Benchmarking** — how to run the bench harness
9. **Project structure** — tree of actual directories
10. **License** — MIT

### What to ground in actual code:
- ModelConfig defaults: d_model=256, n_layers=6, layer_types=(lin, swa, swa, lin, swa, lin), vocab_size=16384
- Actual model count: 16+ model types across 27 Python files in `tinylab/model/`
- Training: `tinylab/train/` (loop, eval, metrics, snapshot) + `tinylab/training/trainers/` (GRPO, Star, TPT, KLPO)
- Bench: `tinylab/bench/` with runners and 40+ suite files

## Phase 3: Create CITATION.cff

Standard Citation File Format with:
- title: tinylab
- version: 0.1.0
- authors: [0xgang]
- license: MIT
- repository-code: https://github.com/0xgang/tinylab
- abstract: Research codebase for tiny causal language models trained on single-core CPU (Apple AMX).

## Phase 4: Update .gitignore

Ensure:
- `__pycache__/`, `*.pyc`, `.ruff_cache/`, `.pytest_cache/`
- `wandb/`, `wandb-data/`, `wandb_analysis.json`
- `checkpoints/`, `models/` (large binaries)
- `.env`
- `m2r.egg-info/`
- `*.pt` (checkpoint files)
- `bench/output/`
- `logs/`

## Phase 5: Commit

Single commit with all changes.
