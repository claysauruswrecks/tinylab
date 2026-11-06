# Phase 5.5 Handoff — Codebase DRY Refactor

**Date:** 2026-09-25
**Plan:** `.hermes/plans/2026-09-25_191620-codebase-dry-refactor.md`
**Status:** COMPLETE
**Phase 6 (refactor impl):** skipped (review verdict CLEAN)

---

## What landed

- Characterization tests for every `--model` name (`test_build_model_variants.py`, 4 tests).
- YAML `bench: &bench` with **15** experiment names. Shared `total_tokens: 250000` (user request).
- `LAYER_VARIANTS` (14 keys) + `_variant_config` in `m2r/train.py`. V1 and sandwich blocks kept.
- `phase4_kwargs` renamed to `model_kwargs`.
- One launcher: `python -m m2r.bench.launch`. Top-level `tinylab/bench/launch.py` is an 8-line shim.
- `v0-d192` stays mixed lin/swa. `v0-allswa-2l-d128` is d_model=128, d_ff=512.

---

## Commits

```
e446f37 refactor: Phase 5.5 Task 4.1 - top-level launcher is a shim
ff0e948 refactor: Phase 5.5 Task 3.1 - LAYER_VARIANTS table, model_kwargs
45f4509 refactor: Phase 5.5 Task 2.1 - YAML bench anchors, total_tokens=250k
a31fbb4 test: Phase 5.5 Task 1.1 - pin build_model CLI variants
aac57c3 docs: Phase 5.5 Phase 0 review — PROCEED TO PHASE 1
```

Also later (plan only): `6dd1bff` 20-phase parent plan.

---

## Tests

Parent: `uv run python -m pytest m2r/tests/ -q` → **191 passed**.

Dry-run `looped-2-4-2-r12` includes `--loop-r 12` and `--total-tokens 250000`.

---

## Known issues

- Package launcher still does not forward YAML `window` / `dff` (model type encodes them). Same as before.
- Top-level `--steps` / CSV from the old 293-line launcher were dropped on purpose (YAGNI).
- Parent 15-phase param counts for B were wrong; measured B=8,524,034. Out of scope here.

---

## Next

**Phase 6 MoR** in `.hermes/plans/looping-benchmark-13-phase.md`.

Do not start Phase 16 combo until MoR and DeepLoop flags exist.

Host 250k A/B/C is Phase 20, not a sandbox job.
