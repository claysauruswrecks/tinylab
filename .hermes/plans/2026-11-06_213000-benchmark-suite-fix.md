# Benchmark Suite Integrity Fix

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Fix all benchmark suite code and documentation issues so the harness is reliable, consistent, and review-ready for OSS release.

**Architecture:** Fix the crash in `_write_md_report`, add missing suite registrations to `catalog.py`, deduplicate overlapping suites, renumber sequentially, and update all wiki documentation to match code. Each fix is a standalone task with verification.

**Tech Stack:** Python 3, PyTorch, no new dependencies.

**Status:** PENDING

**Plan slug:** `benchmark-suite-fix`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Fix BPE float crash in `_write_md_report` | pending | |
| 1.2 Add missing SuiteSpec for `certification` | pending | |
| 1.3 Add missing SuiteSpec for `bpe` | pending | |
| 1.4 Deduplicate component suites (retire 14, keep 16+24) | pending | |
| 1.5 Renumber suites sequentially | pending | |
| 1.6 Update `grid.py` handlers for renamed suites | pending | |
| 1.7 Update wiki `grid-bench-suites.md` | pending | |
| 1.8 Update wiki `grid-bench-overview.md` | pending | |
| 1.9 Update wiki `four-axis-benchmarking.md` | pending | |
| N Refactor review | pending | |
| N+1 Refactor impl | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path in this plan
2. Verify line numbers match current code
3. Confirm constraints are feasible
4. Write `.hermes/plans/benchmark-suite-fix_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Fixes

### Task 1.1: Fix BPE float crash in `_write_md_report`

**Objective:** Fix the `ValueError: Unknown format code 'f' for object of type 'str'` crash at line 656 of `grid.py` in the BPE vulnerability report section.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/runners/grid.py` lines 649-664

**Root cause:** The `_write_md_report` function at line 656 formats `bpe.get('token_inflation', ''):.4f` but `token_inflation` is a string (not a float). Same issue at lines 658-660 for other BPE fields.

**Code (complete, copy-paste):**

Read lines 649-664 of `grid.py`. The current code is:

```python
    # --- Suite 3: BPE Vulnerability ---
    lines.append("## Suite 3: BPE Vulnerability Analysis")
    lines.append("")
    bpe = results.get("bpe", {})
    if isinstance(bpe, dict) and "error" not in bpe:
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| Token Inflation Ratio | {bpe.get('token_inflation', ''):.4f} |")
        bv = bpe.get("boundary_vulnerability", {})
        lines.append(f"| Boundary Split Rate | {bv.get('boundary_split_rate', ''):.4f} |")
        lines.append(f"| Avg Boundary Position | {bv.get('average_boundary_position', ''):.1f} bytes |")
        lines.append(f"| Vocabulary Collision Rate | {bpe.get('vocabulary_collision', ''):.4f} |")
        lines.append("")
    else:
        lines.append("*Skipped or failed.*")
        lines.append("")
```

Replace with:

```python
    # --- Suite 3: BPE Vulnerability ---
    lines.append("## Suite 3: BPE Vulnerability Analysis")
    lines.append("")
    bpe = results.get("bpe", {})
    if isinstance(bpe, dict) and "error" not in bpe:
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        # Helper: format float-safe values
        def _fval(v, spec=".4f"):
            try:
                return format(float(v), spec)
            except (ValueError, TypeError):
                return str(v) if v else ""
        lines.append(f"| Token Inflation Ratio | {_fval(bpe.get('token_inflation', ''))} |")
        bv = bpe.get("boundary_vulnerability", {})
        lines.append(f"| Boundary Split Rate | {_fval(bv.get('boundary_split_rate', ''))} |")
        lines.append(f"| Avg Boundary Position | {_fval(bv.get('average_boundary_position', ''), '.1f')} bytes |")
        lines.append(f"| Vocabulary Collision Rate | {_fval(bpe.get('vocabulary_collision', ''))} |")
        lines.append("")
    else:
        lines.append("*Skipped or failed.*")
        lines.append("")
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
import ast
with open('tinylab/bench/runners/grid.py') as f:
    ast.parse(f.read())
print('PASS: grid.py syntax OK')
"
```

**Constraints:**
- Do NOT change the BPE suite module itself — only the report writer
- The `_fval` helper must be a local function inside the `if` block (not at module level) to avoid polluting the namespace
- Preserve all existing behavior for non-BPE suites

---

### Task 1.2: Add missing SuiteSpec for `certification`

**Objective:** Add SuiteSpec entry for Suite 2 (certification) to `catalog.py` so the runner actually executes it.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/catalog.py` lines 234-420 (SUITES tuple)

**Current state:** `grid.py` has a handler for `suite_key == "certification"` (line 96-104) but no SuiteSpec. The suite module `tinylab/bench/suites/` does NOT have a `certification.py` file. The certification logic lives inline in `grid.py` itself (it's not a separate suite module).

**Analysis:** Looking at `grid.py` lines 287-383, the runner iterates over `_SUITE_META` (from catalog) and calls `suite_mod.run()`. But certification is NOT a separate module — it's handled differently. The `_format_results` has a handler for it but there's no actual suite execution code for certification in the main loop.

**Decision:** Suite 2 (certification) and Suite 3 (BPE) are NOT separate suite modules. They are dead code in `_format_results` and `_write_md_report`. The runner loop only calls `suite_mod.run()` for modules in `tinylab/bench/suites/`. Since there's no `certification.py` or `bpe.py` module, these suites can never run.

**Two options:**
A. Create `certification.py` and `bpe.py` suite modules and add SuiteSpec entries
B. Remove the dead handlers from `grid.py` and accept that suites 2 and 3 are retired

**Recommendation:** Option B. The certification and BPE analysis were likely part of an older runner design. Creating modules from scratch would be new feature development, not a fix. For the OSS release, remove dead code.

**Code (complete, copy-paste):**

In `grid.py`, remove these blocks:

1. Lines 96-104 (`elif suite_key == "certification":` in `_format_results`)
2. Lines 106-120 (`elif suite_key == "bpe":` in `_format_results`)
3. Lines 438-440 (`elif suite_key == "bpe":` in final summary)
4. Lines 539-540 (`elif suite_key == "bpe":` in MD report status)
5. Lines 649-664 (Suite 3 BPE vulnerability section in `_write_md_report`)

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
import ast
with open('tinylab/bench/runners/grid.py') as f:
    ast.parse(f.read())
print('PASS: grid.py syntax OK')
"
```

**Constraints:**
- Do NOT create new suite modules — this is a cleanup task, not feature development
- Preserve all other suite handlers exactly as-is
- Keep the `ANALYSIS_TOKENIZERS` tuple in catalog.py — it's used by suite 4 (model_architecture)

---

### Task 1.3: Renumber suites sequentially in catalog.py

**Objective:** Renumber all suite labels in `catalog.py` to be sequential (1-20 for runner suites, then CLI suites separately).

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/catalog.py` lines 234-420

**Current state:** Suite labels jump around: 1, 5, 6, 7, 8, 4, 9, 10, 11, 13, 14, 15, 16, 17, 20, 19, 25, 22, 23, 24. After removing certification and BPE (2 suites), we have 20 runner suites.

**New numbering (20 runner suites, sequential):**

| Old Key | Old Label | New Label |
|---------|-----------|-----------|
| grid | Suite 1 (Grid): | Suite 1 (Grid): |
| training_methods | Suite 5 (Training): | Suite 2 (Training): |
| optimization_features | Suite 6 (Optimization): | Suite 3 (Optimization): |
| loss_functions | Suite 7 (Loss): | Suite 4 (Loss): |
| elicitation | Suite 8 (Elicitation): | Suite 5 (Elicitation): |
| model_architecture | Suite 4 (Model Architecture): | Suite 6 (Model Architecture): |
| moe_routing | Suite 9 (MoE Routing): | Suite 7 (MoE Routing): |
| loop_block | Suite 10 (LoopBlock): | Suite 8 (LoopBlock): |
| v2_model | Suite 11 (V2+Hybrid): | Suite 9 (V2+Hybrid): |
| speed_benchmark | Suite 13 (Speed): | Suite 10 (Speed): |
| component_benchmarks | Suite 14 (Components): | Suite 11 (Components): |
| data_pipeline | Suite 15 (Data Pipeline): | Suite 12 (Data Pipeline): |
| component | Suite 16 (Component): | Suite 13 (Component): |
| composed_models | Suite 17 (Composed): | Suite 14 (Composed): |
| moe_routing_quality | Suite 20 (MoE Routing Quality): | Suite 15 (MoE Routing Quality): |
| seq_len_scaling | Suite 19 (Seq Len Scaling): | Suite 16 (Seq Len Scaling): |
| context_window_extension | Suite 25 (Context Window Extension): | Suite 17 (Context Window Extension): |
| loop_block_scaling | Suite 22 (LoopBlock Scaling): | Suite 18 (LoopBlock Scaling): |
| speed_scaling | Suite 23 (Speed Scaling): | Suite 19 (Speed Scaling): |
| component_bench_all | Suite 24 (All Components): | Suite 20 (All Components): |

**Code (complete, copy-paste):**

Read current `SUITES` tuple in `catalog.py`. Replace the `SuiteSpec` entries for runner suites with updated labels. The `key`, `module`, `kind`, and `measures` fields stay the same — only `label` changes.

Example transformation:
```python
# OLD:
SuiteSpec("training_methods", "Suite 5 (Training):", "training_methods", "runner", "..."),
# NEW:
SuiteSpec("training_methods", "Suite 2 (Training):", "training_methods", "runner", "..."),
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
from tinylab.catalog import runner_suites
suites = list(runner_suites())
print(f'Runner suites: {len(suites)}')
for i, s in enumerate(suites, 1):
    print(f'  {i:2d}. {s.key:30s} | {s.label}')
# Verify sequential numbering
labels = [s.label for s in suites]
for i, label in enumerate(labels, 1):
    assert f'Suite {i}' in label, f'Suite {i} label missing: {label}'
print('PASS: All runner suites numbered sequentially 1-20')
"
```

**Constraints:**
- Do NOT change `key` or `module` fields — these are used by `grid.py` for dispatch
- Do NOT touch CLI suite labels (they are separate)
- The comment on line 354-355 about Suite 18 being removed stays as-is

---

### Task 1.4: Update `grid.py` handlers for renamed suites

**Objective:** Update the elif chains in `grid.py` that reference suite keys to match the new numbering in labels (no code changes needed — labels are cosmetic, keys are the dispatch mechanism).

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/runners/grid.py`

**Analysis:** After Task 1.3, the `key` fields in `catalog.py` do NOT change. Only the `label` fields change. The `grid.py` dispatch uses `suite_key` (the `key` field) for all elif chains. So the elif chains in `grid.py` do NOT need to change.

**Verification:** Confirm no `suite_key` references need updating. The only thing that changes is the human-readable label printed to console.

**Constraints:**
- If any code references the label string directly (not the key), update it
- The `_suite_label()` and `_suite_short_name()` helper functions derive labels from catalog, so they auto-update

---

### Task 1.5: Deduplicate component suites

**Objective:** Decide which component suites to keep and which to retire. Suite 11 (`component_benchmarks`), Suite 13 (`component`), and Suite 20 (`component_bench_all`) all measure component latency with overlap.

**Files:**
- Read: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/component_benchmarks.py`
- Read: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/component.py`
- Read: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/component_bench_all.py`

**Analysis needed:** Read all three suite modules to determine:
- What each one measures (metrics, components, axes)
- Whether Suite 20 (`component_bench_all`) truly covers both 11 and 13
- Whether any suite has unique value

**Decision framework:**
- If Suite 20 covers 11 and 13, retire 11 and 13
- If Suite 13 (4-axis: throughput, loss, cache, TPS/LPS) has unique metrics not in 20, keep 13 and retire 11
- If Suite 11 (basic SWA/Linear timing) is a subset of 20, retire 11

**Verification:** After decision, if retiring suites:
1. Remove SuiteSpec entries from `catalog.py`
2. Remove elif handlers from `grid.py` (format_results, print, summary, MD report)
3. Remove the `.py` files from `tinylab/bench/suites/`
4. Update wiki

**Constraints:**
- Do NOT retire a suite without reading its module first
- If retiring, preserve the suite code in `.hermes/plans/` as reference

---

### Task 1.6: Update wiki `grid-bench-suites.md`

**Objective:** Rewrite the wiki page to match actual code state after all code fixes.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/concepts/grid-bench-suites.md`

**Content to fix:**
- Change "16 suites" to actual count (20 or fewer after dedup)
- Remove Suite 2 and Suite 3 entries (dead code)
- Fix Suite 6 description (code tests checkpointing/rope loop/bf16/depth sampling, not "learning rate, momentum, decay")
- Fix Suite 7 description (code tests cross-entropy vs adaptive softmax, not "cross-entropy, focal, label-smoothed")
- Update status table with actual suite numbers and descriptions
- Fix contradiction: Suite 3 was described as both "Transformer Baseline" and "BPE Vulnerability"

**Code (complete, copy-paste):**

Write the full file with corrected content. Structure:

```markdown
---
title: Grid Bench Suites Registry
created: 2026-09-28
updated: 2026-11-06
type: concept
tags: [benchmark, suite, grid, regression]
sources: [raw/analysis/grid-bench-suites.md]
confidence: high
---
# Grid Bench Suites Registry

> Registry of all {N} bench suites in `tinylab/bench/runners/grid.py`. Each suite tests a specific axis of model design.

## Suite Registry

### Tier 1 — Baselines & Architecture

- **Suite 1: Grid Benchmark** — V0 vs V1 baseline comparison. seq_len x batch_size throughput grid.
- **Suite 2: Training Methods** — STaR, TPT, Quiet-STaR, GRPO, CriticFreeRL.
- **Suite 3: Optimization Features** — gradient checkpointing, rope loop, bf16, depth sampling.
- **Suite 4: Loss Functions** — cross-entropy vs adaptive softmax.
- **Suite 5: Elicitation** — trace generation, filter, retrain pipeline.
- **Suite 6: Model Architecture** — 16 model families x forward/backward + component metadata.
- **Suite 7: MoE Routing** — MoEMLP and MoRRouter load balance.
- **Suite 8: LoopBlock** — LoopBlock depth sweep.
- **Suite 9: V2+Hybrid** — V2Model (pure linear) and HybridModel (SWA+linear) training.
- **Suite 10: Speed Benchmark** — V1Model forward and backward by layer count.

### Tier 2 — Component Benchmarks

- **Suite 11: Components** — v0 block forward time (SWA, LinearAttention, GLU-MLP, RMSNorm).
- **Suite 12: Data Pipeline** — byte tokenizer, closed vocab, window cache.
- **Suite 13: Component (4-Axis)** — throughput, loss, cache, TPS/LPS for BottleneckFFN, QKNorm, CastedLinear.
- **Suite 14: Composed Models** — BestBlock, ChainPool, SpecRouter, Ultra.

### Tier 3 — Scaling

- **Suite 15: MoE Routing Quality** — MoE routing quality: balance, entropy, latency.
- **Suite 16: Seq Len Scaling** — Inference throughput vs input sequence length (256-4096 tokens).
- **Suite 17: Context Window Extension** — YaRN RoPE, NoPEAttention, rope_window overhead.
- **Suite 18: LoopBlock Scaling** — LoopBlock scaling: depth, throughput, memory.
- **Suite 19: Speed Scaling** — Speed scaling across model sizes.
- **Suite 20: All Components** — All v0/v1/architecture/context-extension component latencies.

### CLI Suites (not in unified runner)

- **CLI layers:** v0 component latency
- **CLI speed:** v0 vs v1 training-step timing
- **CLI v1:** v1 component latency and v0 float match
- **CLI v1 model:** V1Model vs v0 full forward and backward
- **CLI tokenizers:** checkpoint compare of BPE and unicode runs
- **CLI model bench:** composed model end-to-end pass
- **CLI variants:** serial CPU compare of v0 and v1 blocks

## Run Command

```bash
cd tinylab && PYTHONPATH=. uv run python -m tinylab.bench.runners.grid --dry-run --wall-time 10.0
```

Output: `tinylab/bench/runners/grid_bench_report.md`

## References

- [[architecture-search-methodology]] — How suites fit into bench→compose workflow
- [[v1-improvements]] — Components tested in suites
- [[v2-model]] — Linear attention architecture tested in suites 9, 13
- [[hybrid-model]] — Hybrid SWA+linear tested in suite 9
```

**Verification:** Read the written file and confirm it matches the code.

**Constraints:**
- Do NOT change `created` date — only update `updated`
- Keep the YAML frontmatter structure identical

---

### Task 1.7: Update wiki `grid-bench-overview.md`

**Objective:** Fix stale content in the overview page.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/concepts/grid-bench-overview.md`

**Content to fix:**
- Change "18 suites" to actual count
- Fix Suite 6 description (code: checkpointing/rope loop/bf16/depth sampling)
- Fix Suite 7 description (code: cross-entropy vs adaptive softmax, not "cross-entropy, focal, label-smoothed")
- Remove Suite 2 and Suite 3 from the table (dead code)
- Update `updated` date to 2026-11-06

**Constraints:**
- Keep the overall structure and table format
- Only fix factual inaccuracies

---

### Task 1.8: Update wiki `four-axis-benchmarking.md`

**Objective:** Fix the four-axis benchmarking page to match actual code.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/concepts/four-axis-benchmarking.md`

**Content to fix:**
- Suite 14 description: code tests SWA, LinearAttention, GLU-MLP, RMSNorm — matches wiki
- Suite 16 description: code tests BottleneckFFN, QKNorm, CastedLinear (NOT VectorizedLinearAttn, BandedSlidingWindowAttn, SpectralNormedLinear, PoolAttention, MoRRouter, LoopBlock, AdaptiveSoftmaxHead as wiki claims)
- Suite 24 is the new comprehensive suite — add to wiki

**Constraints:**
- Keep the 4-axis table format
- Update `updated` date

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Read ALL modified files after implementation. Check for:
- Duplication of the `_fval` helper if Task 1.1 was applied multiple times
- Dead code from retired suites
- Inconsistent suite numbering
- Broken wikilinks in wiki pages
- Stale references to removed suites

Write `.hermes/plans/benchmark-suite-fix_refactor_plan.md`.

---

## Phase N+1: Refactor Implementation

REQUIRED always. Do not skip when CLEAN. Re-read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies by running `--dry-run` and checking all suites pass or are properly skipped.

**Final verification command:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -m tinylab.bench.runners.grid --dry-run --wall-time 60 2>&1 | grep -E "Suite complete|Suite failed|ALL SUITES"
```

Expected: All suites either "Suite complete" or "Suite failed: <known reason>" — no crashes.

**Key findings for OSS review:**
- Benchmark harness now has consistent sequential numbering
- Dead code (certification, BPE) removed
- Documentation matches code
- No crashes on report generation
- Suite deduplication reduces maintenance burden
