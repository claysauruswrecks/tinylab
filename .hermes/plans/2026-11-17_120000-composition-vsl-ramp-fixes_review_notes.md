# Composition VSL Ramp Fixes — Review Notes

**Plan:** `.hermes/plans/2026-11-17_120000-composition-vsl-ramp-fixes.md`
**Date:** 2026-11-17
**Reviewer:** Parent (direct execution)

## Verification Results

### File paths exist
- [x] `/Users/couchetard/openagent-workspace/private/tinylab/experiments/composition-d256-l3-r3-w128-ramp.yaml` — confirmed, 114 lines
- [x] `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/main.py` — confirmed, 1049 lines
- [x] `/Users/couchetard/openagent-workspace/private/tinylab/Makefile` — confirmed, 925 lines

### Line numbers match source
- [x] `warmup_steps` stage override: `main.py` line 672 — confirmed (`if "warmup_steps" in stage:`)
- [x] torch.compile warmup block: `main.py` lines 986-995 — confirmed (256-token fixed warmup)
- [x] "630M tokens" in Makefile: line 111 (help text) and line 901 (comment block) — confirmed

### No two tasks modify the same file without merge instructions
- [x] Task 0.1, 1, 4a modify `ramp.yaml` — sequential, no conflicts (different sections)
- [x] Task 2 modifies `main.py` (pipeline warmup_pct logic) — independent
- [x] Task 3 modifies `main.py` (compile warmup) — independent
- [x] Task 4b modifies `Makefile` — independent

### Code snippets parse
- [x] Python patches use `object.__setattr__` pattern consistent with existing code
- [x] YAML additions are valid YAML syntax
- [x] No new imports needed

### Constraints feasible
- [x] `warmup_pct` is a new optional field; backward compatible with existing `warmup_steps`
- [x] torch.compile recompilation per stage is natural since `_train_stage` calls `enable_compile()` each time
- [x] Tokenizer is enforced by catalog (`tokenizer_for("composition")` → `"unicode"`)

## Verdict: PROCEED TO PHASE 1

All checks pass. The plan is sound.
