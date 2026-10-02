# Phase 5 Handoff — Looped vs Stacked Harness

**Date:** 2026-09-25
**Plan:** `.hermes/plans/2026-09-25_184749-phase5-looped-vs-stacked.md`
**Status:** COMPLETE
**Phase 8:** skipped (Phase 7 verdict CLEAN)

---

## What landed

Harness so A/B/C can run from CLI and YAML. No 30-step training in this phase.

| ID | Experiment | Unique SWA | R | Effective depth | Params (numel) |
|----|------------|------------|---|-----------------|----------------|
| A | existing `allswa-6l` (`v0-allswa`) | 6 | 1 | 6 | 7,441,664 |
| B | `looped-2-4-2-r12` | 8 | 12 | 52 | 8,524,034 |
| C | `looped-2-2-2-r24` | 6 | 24 | 52 | 7,441,666 |

Matched param budget is **A vs C** (C = A + 2 LoopBlock scalars). B has more unique blocks, so more params. Parent-plan 4.0M / 2.7M / ≈24 depth numbers are wrong.

Effective depth = `prelude + core_blocks * R + coda`.

---

## Commits

```
692ad38 test: Phase 5 Task 6.1 - looped vs stacked harness tests
eb8b191 feat: Phase 5 Task 5.1 - looping vs stacked param table helper
c82ea31 feat: Phase 5 Task 4.1 - top-level launcher forwards sandwich flags
69299c4 feat: Phase 5 Task 3.1 - package launcher forwards sandwich flags
1ddf900 feat: Phase 5 Task 2.1 - YAML experiments B/C for looped sandwich
61472eb docs: Phase 5 SSDD plan + Phase 0 review notes
f87f0ff feat: Phase 5 Task 1.1 - sandwich CLI flags and build_model kwargs
```

Range vs Phase 4: `2b46f56..692ad38`.

---

## How to run (host, later)

```bash
cd m2r
uv run python bench/looping_benchmark.py
uv run python -m m2r.bench.launch --config bench/experiments.yaml --name looped-2-4-2-r12 --dry-run
# 30-step (host, serial, L3 protocol):
uv run python -m m2r.bench.launch --config bench/experiments.yaml --name allswa-6l
uv run python -m m2r.bench.launch --config bench/experiments.yaml --name looped-2-4-2-r12
uv run python -m m2r.bench.launch --config bench/experiments.yaml --name looped-2-2-2-r24
```

CLI flags: `--prelude-layers --core-blocks --loop-r --coda-layers`.

---

## Tests

187 passed (`pytest m2r/tests/ -q`). 11 new in `test_looping_benchmark.py`.

---

## Known issues (deferred to Phase 5.5 DRY)

- Two launchers still exist. Sandwich flags forwarded in both.
- `phase4_kwargs` also carries sandwich shape. Phase 7 said do not rename in Phase 5. Phase 5.5 will rename to `model_kwargs`.
- `build_model` still has 14 all-SWA elif clones.

---

## Next

**Do not start Phase 6 MoR yet.**

Phase 5.5 DRY plan: `.hermes/plans/2026-09-25_191620-codebase-dry-refactor.md` (DRAFT). Inserted in `looping-benchmark-13-phase.md` between Phase 5 and Phase 6.

SSDD next step: Phase 0 review of the DRY plan, then implement.
