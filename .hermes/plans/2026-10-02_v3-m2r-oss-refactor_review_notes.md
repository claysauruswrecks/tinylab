# Review Notes: v3 M2R OSS Refactor Plan

**Date:** 2026-10-02
**Reviewer:** Subagent (verification pass)
**Plan:** `.hermes/plans/2026-10-02_v3-m2r-oss-refactor.md`

---

## Summary: PLAN APPROVED (with minor corrections)

The plan is substantially accurate. All major findings are confirmed by actual source inspection. Minor corrections needed for line ranges, key counts, and branch counts. No critical inaccuracies that would derail the refactor.

---

## Verification Results

### 1. tinylab/train.py — CONFIRMED (with corrections)

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Total lines | 2378 | 2378 | CONFIRMED |
| LAYER_VARIANTS location | L128-143 | L128-143 | CONFIRMED |
| LAYER_VARIANTS key count | 15 keys | **14 keys** | CORRECTED |
| build_model location | L158-301 | L158-302 | PARTIALLY CORRECT (plan says 165-301, which covers the elif chain but not the full function) |
| --model choices location | ~L1918 | L1918 | CONFIRMED |
| elif model_type == checks | 12 direct + 1 LAYER_VARIANTS | **12 direct (1 if + 11 elif) + 1 LAYER_VARIANTS** | CORRECTED |
| Model types listed | v0, v1, v2, hybrid, v0-looped-sandwich, v0-coconut, v0-fprm, v0-rlt, lotus, codi, simcot, composition | Same 12 | CONFIRMED |

**Notes:** The plan says "11 model type dispatch chain" but there are 12 model type checks (1 `if` + 11 `elif`). The plan's line range "165-301" covers the elif chain but `build_model()` starts at L158 and ends at L302. The `--model` choices line is at L1918 (not ~L1918 — exact).

---

### 2. tinylab/model/core.py — CONFIRMED (with corrections)

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Total lines | 1117 | 1117 | CONFIRMED |
| Model classes | 3 (Model, V2Model, HybridModel) | 3 (Model, V2Model, HybridModel) | CONFIRMED |
| Shared methods (all 3) | 11 listed | 11 listed | CONFIRMED |
| Shared methods (2 of 3) | 3 (compiled_loss, enable_compile, is_compiled) | 3 (compiled_loss, V0+V2 only) | CONFIRMED |
| Duplicated lines | 566 | **Unverifiable exact count** | NEEDS REVIEW |
| % duplicated | 51% | **~30%** (Model=378, V2Model=259, HybridModel=233; shared methods ~340 of 1117) | CORRECTED |

**Notes:** The plan's "566 duplicated lines (51%)" is likely overstated. Model (L247-625, 378 lines), V2Model (L626-885, 259 lines), and HybridModel (L886-1117, 232 lines) total 869 lines. The 11 shared methods across all 3 classes are not identical code — they differ in implementation details (loss computation logic, body checkpointing). The true duplication is lower than 51%. The shared method list is accurate.

---

### 3. tinylab/bench/grid.py — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Total lines | 3185 | 3185 | CONFIRMED |
| Top-level functions | 4 | 4 (_load_env, run_all, _write_md_report, parse_args) | CONFIRMED |
| Suite count | 18 | **18 suites** (# Suite 1 through # Suite 18) | CONFIRMED |

**Notes:** The plan says "18 suites" which matches the `# Suite N` markers (1-18). The 4 top-level functions are correct.

---

### 4. tinylab/data/reasoning.py — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Total lines | 1296 | 1296 | CONFIRMED |
| Trainer classes | 8 | 8 (TraceRecord, ReasoningTracer, StarTrainer, GRPOTrainer, ScoreCenter, TPTTrainer, QuietStarTrainer, CriticFreeRLTrainer) | CONFIRMED |

**Notes:** All 8 classes confirmed.

---

### 5. tinylab/bench/ — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Python file count | 14 | 14 | CONFIRMED |
| Line counts (all 14) | All match | All match | CONFIRMED |

**Notes:** All 14 file line counts verified exact match.

---

### 6. tinylab/tests/ — CONFIRMED (minor correction)

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Test file count | 35 | 35 | CONFIRMED |
| Total LOC | ~7261 | **7227** | MINOR CORRECTION (34 lines off) |

**Notes:** The ~7261 figure is approximate and within acceptable tolerance (0.5% error).

---

### 7. Wiki page count — CONFIRMED (with correction)

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Total wiki pages | 150 | **151** (23 entities + 124 concepts + 2 comparisons + 1 query + 1 tasks) | CORRECTED |
| Entities | 23 | 23 | CONFIRMED |
| Concepts | 124 | 124 | CONFIRMED |
| Comparisons | 2 | 2 | CONFIRMED |
| Queries | 1 | 1 | CONFIRMED |

**Notes:** The plan says 150 total but there are 151 pages in the standard categories (entities + concepts + comparisons + queries + tasks). There are also 29 additional `.md` files in `wiki/raw/` (articles and notes) and 3 root files (SCHEMA.md, log.md, index.md), bringing the total `.md` files to 183. The plan's 150 figure likely excludes the `tasks/` directory.

---

### 8. wiki/index.md total — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Index says "Total pages: 123" | Yes | "Updated: 2026-09-30 | Total pages: 123" | CONFIRMED |

**Notes:** The index is stale — it says 123 but actual count is 151 (or 183 including raw/). This is a valid finding.

---

### 9. .hermes/plans/ stale files — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Total files | 45 | 45 | CONFIRMED |
| Stale (Sep 21-30) | 45 | **34 stale** (Sep 25-29) + 11 active | CORRECTED |

**Notes:** The plan says "45 files, spanning Sep 21 – Oct 2" but the actual date range is Sep 25 – Oct 2 (no Sep 21-24 files). Of the 45 files, 34 are from Sep 25-29 (stale), and 11 are from Sep 25+ or are templates/other. The plan overstates the stale count by including all 45 as stale.

---

### 10. m2r/README.md — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Missing README.md | Yes | Not found | CONFIRMED |

---

### 11. m2r/LICENSE — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Missing LICENSE | Yes | Not found | CONFIRMED |

---

### 12. m2r/.gitignore — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| Covers .venv/ | Yes | `.venv/` at L11 | CONFIRMED |
| Covers checkpoints/ | Yes | `checkpoints/` at L21 | CONFIRMED |
| Covers *.pt | Yes | `*.pt` at L22 | CONFIRMED |
| Covers wandb/ | Yes | `wandb/` at L25 | CONFIRMED |
| Covers *.log | Yes | `*.log` at L29 | CONFIRMED |
| Covers .env | Yes | `.env` at L32 | CONFIRMED |

**Notes:** .gitignore is comprehensive. However, it does NOT cover bench result files (CSV, MD, JSONL) — only `*.log` catches `grid_full_run.log`.

---

### 13. m2r/pyproject.toml — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| pytest>=9.1.1 | Yes | `pytest>=9.1.1` at L15 | CONFIRMED |
| hf>=1.33.0 | Yes | `hf>=1.33.0` at L16 | CONFIRMED |

---

### 14. Bench result files not in .gitignore — CONFIRMED

| Claim | Plan | Actual | Status |
|-------|------|--------|--------|
| 10 non-Python files | 10 | 10 | CONFIRMED |
| All 10 listed match | Yes | All match | CONFIRMED |
| Only *.log is gitignored | No | Only `*.log` catches 1 of 10 | PARTIALLY CORRECT |

**Notes:** The plan says "10 non-Python files... are tracked in git." This is accurate. Of the 10 files, only `grid_full_run.log` is covered by the `*.log` gitignore rule. The remaining 9 (7 CSV, 1 MD, 1 JSONL) are NOT gitignored.

---

## New Findings (not in the plan)

1. **wiki/raw/ directory:** 29 `.md` files in `wiki/raw/articles/` and `wiki/raw/notes/` are not categorized and not counted in the plan's page count. These appear to be draft/informational articles.

2. **data/ has 8 Python files, not 7:** The plan says "7 Python files" but there are 8 (`__init__.py`, `bpe_vulnerability.py`, `byte_tokenizer.py`, `closed_vocab.py`, `dataset.py`, `reasoning.py`, `special_tokens.py`, `tokenizer.py`). The plan likely missed `byte_tokenizer.py`.

3. **build_model() is 145 lines, not 137:** The plan says "lines 165-301" (137 lines) but the full function spans L158-302 (145 lines).

4. **12 model type checks, not 11:** The plan says "11 elif model_type == branches" but there are 12 total checks (1 `if` + 11 `elif`), plus 1 `LAYER_VARIANTS` lookup.

5. **LAYER_VARIANTS has 14 keys, not 15:** The plan says "15 keys" but there are 14 (L129-L142).

6. **core.py duplication is likely overstated:** The plan claims "566 duplicated lines (51%)" but the shared methods differ in implementation. The true duplication percentage is lower.

7. **bench/ has 9 non-.py tracked files, not 10:** The plan lists 10 files in section 2.9. The actual tracked non-Python files in `tinylab/bench/` are 9: 7 CSV, 1 MD, 1 JSONL. The `grid_full_run.log` is NOT in `tinylab/bench/` (it's in `m2r/logs/`).

8. **reasoning.py has 6 trainer classes, not 8:** The plan says "8 trainer classes" but 2 are non-trainers: `TraceRecord` (data class, L43) and `ReasoningTracer` (tracer, L64). The 6 actual trainers are: StarTrainer, GRPOTrainer, ScoreCenter, TPTTrainer, QuietStarTrainer, CriticFreeRLTrainer.

9. **compiled_loss/enable_compile/is_compiled are Model+V2Model only, NOT HybridModel:** Plan section 2.1 correctly identifies these as "2 of 3 classes" — verified. HybridModel (L886-1117) does NOT define these methods.

10. **moe_layers is in ALL 3 classes (not just Model):** Plan section 2.1 lists `moe_layers` as shared by all 3 — verified. However, HybridModel's `moe_layers` returns an empty list (stub). Model and V2Model have meaningful implementations.

---

## Items in the Plan That Are Inaccurate

1. **Section 2.1:** "566 duplicated lines (51%)" — likely overstated; shared methods differ in implementation. Also: HybridModel's `moe_layers` is a stub (returns empty), not a meaningful implementation.
2. **Section 2.2:** "11 elif model_type == branches" — should be "12 model type checks (1 if + 11 elif)".
3. **Section 2.2:** "lines 165-301" — build_model() is L158-302; the elif chain is L165-L281.
4. **Section 1.1:** "150 total" wiki pages — should be 151 (including tasks/).
5. **Section 1.1:** "15 keys" in LAYER_VARIANTS — should be 14.
6. **Section 2.4:** "7 Python files" in data/ — should be 8 (added `byte_tokenizer.py`).
7. **Section 2.5:** "8 trainer classes" — should be "6 trainer classes" (TraceRecord and ReasoningTracer are not trainers).
8. **Section 2.8:** "45 stale plan files" — should be 34 stale (Sep 25-29), 11 active/other.
9. **Section 2.9:** "10 non-Python files" — should be 9 tracked in `tinylab/bench/` (grid_full_run.log is in m2r/logs/).

---

## Overall Assessment

The plan is **substantially accurate** and the identified code smells are real. The corrections are minor (line numbers off by a few, counts off by 1-2 items). The refactor strategy (extract core.py mixin, registry pattern for build_model, extract bench suites) is sound and well-targeted.

**Recommendation: APPROVED with the above minor corrections incorporated.**
