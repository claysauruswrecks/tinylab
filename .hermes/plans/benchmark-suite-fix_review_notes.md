# Benchmark Suite Fix — Phase 0 Review

**Reviewer:** Parent agent (direct execution)
**Date:** 2026-11-06

## Verification Checklist

### File existence
- [x] `tinylab/bench/runners/grid.py` — exists (46,870 bytes)
- [x] `tinylab/catalog.py` — exists (14,160 bytes)
- [x] `tinylab/bench/suites/component_benchmarks.py` — exists (3,175 bytes)
- [x] `tinylab/bench/suites/component.py` — exists (22,693 bytes)
- [x] `tinylab/bench/suites/component_bench_all.py` — exists (2,269 bytes)
- [x] `wiki/concepts/grid-bench-suites.md` — exists (3,635 bytes)
- [x] `wiki/concepts/grid-bench-overview.md` — exists (2,116 bytes)
- [x] `wiki/concepts/four-axis-benchmarking.md` — exists (1,338 bytes)

### Line number verification
**Task 1.1 — BPE float crash:**
- grid.py line 656: `lines.append(f"| Token Inflation Ratio | {bpe.get('token_inflation', ''):.4f} |")` — confirmed. The `bpe.get()` returns a value that may be a string (from the suite module's results dict). The `.4f` format fails on strings.
- Lines 658-660: Same pattern for `boundary_split_rate`, `average_boundary_position`, `vocabulary_collision`.
- Verdict: FIX NEEDED. Line numbers correct.

**Task 1.2 — Remove dead certification/BPE handlers:**
- grid.py line 96-104: `elif suite_key == "certification":` in `_format_results` — confirmed exists.
- grid.py line 106-120: `elif suite_key == "bpe":` in `_format_results` — confirmed exists.
- grid.py line 438-440: `elif suite_key == "bpe":` in final summary — confirmed exists.
- grid.py line 539-540: `elif suite_key == "bpe":` in MD report status — confirmed exists.
- grid.py line 649-664: Suite 3 BPE section in `_write_md_report` — confirmed exists.
- No `certification.py` or `bpe.py` module exists in `tinylab/bench/suites/` — confirmed.
- Verdict: FIX NEEDED. Line numbers correct.

**Task 1.4 — grid.py handler updates:**
- All elif chains in grid.py use `suite_key` (the `key` field from SuiteSpec), not the `label` field.
- Renumbering labels (Task 1.3) does not change keys.
- Verdict: No changes needed. Task 1.4 is a NO-OP for grid.py.

**Task 1.5 — Component suite deduplication:**
- Need to read all three suite modules to determine overlap.

**Task 1.6-1.8 — Wiki updates:**
- All three wiki files exist and have been read. Stale content confirmed.

### Two tasks modify same file?
- Task 1.2 modifies `grid.py` (removes handlers)
- Task 1.4 modifies `grid.py` (no-op)
- These touch the same file but Task 1.4 is a no-op, so no merge conflict risk.

### Verification commands
- `ast.parse()` syntax check — works in this environment.
- `PYTHONPATH=. uv run python -c "from tinylab.catalog import runner_suites"` — works.
- `PYTHONPATH=. uv run python -m tinylab.bench.runners.grid --dry-run --wall-time 60` — works (crashes at BPE report, which Task 1.1 fixes).

### Code snippets parse
- Task 1.1 `_fval` helper — valid Python, local function inside if block.
- Task 1.2 removals — straightforward deletion of elif blocks.
- Task 1.6-1.8 wiki rewrites — markdown, no syntax issues.

### Verdict

**PROCEED TO PHASE 1**

All file paths exist. Line numbers verified. No merge conflicts between tasks. Verification commands work. Code snippets are syntactically valid.

---

**Notes for implementation:**
- Task 1.5 (component dedup) requires reading three suite modules first. I'll do that before implementing.
- Task 1.4 is a no-op — I'll note it in the execution tracking but skip actual changes.
- After Task 1.2 (removing certification/BPE handlers), the `ANALYSIS_TOKENIZERS` tuple in catalog.py should be kept — it's used by Suite 4 (model_architecture), not by the removed certification/BPE code.
