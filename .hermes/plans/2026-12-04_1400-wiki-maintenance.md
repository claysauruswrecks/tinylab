# Wiki Maintenance — Full Deep-Dive Cycle

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Fix all Critical and High findings from the wiki audit — wrong import paths, missing index entries, phantom links, orphan cross-links, duplicate heading numbers, and state/source completeness.

**Architecture:** Phase 0 reads source to verify audit findings. Phase 1 fixes Critical items (wrong paths, index count). Phase 2 fixes High items (missing index entries, phantom links, orphan cross-links, duplicate headings, long pages, thin pages). Phase 3 adds state indicators and source references to remaining pages.

**Tech Stack:** Markdown, wiki schema conventions (SCHEMA.md)

**Status:** PENDING

**Plan slug:** `2026-12-04_1400-wiki-maintenance`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Wiki root:** `/Users/couchetard/openagent-workspace/private/tinylab/wiki`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Fix factory-pattern import path | pending | |
| 1.2 Fix index Total pages count | pending | |
| 2.1 Add 36 missing concept pages to index | pending | |
| 2.2 Add missing entity page to index | pending | |
| 2.3 Cross-link 53 orphan pages (0 outbound links) | pending | |
| 2.4 Fix duplicate heading numbers (4 pages) | pending | |
| 2.5 Merge thin pages (<20 lines) into parents | pending | |
| 3.1 Add state indicators to pages missing them | pending | |
| 3.2 Add source references to pages missing them | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read `wiki/concepts/factory-pattern.md` and verify the actual import path in `tinylab/bench/utils/min_cfg_factory.py`
2. Confirm the 36 missing concept pages exist on disk
3. Confirm the 53 orphan pages have 0 outbound wikilinks
4. Read `wiki/index.md` lines 1-10 to understand section structure
5. Write `.hermes/plans/2026-12-04_1400-wiki-maintenance_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Import path is correct
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Critical Fixes

### Task 1.1: Fix factory-pattern import path

**Objective:** Correct the wrong import path and source reference in `factory-pattern.md`.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/concepts/factory-pattern.md:15`

**Code (complete, copy-paste):**

Replace line 15:
```
The `_min_cfg()` factory (in `tinylab/bench/min_cfg_factory.py`) creates minimal model configs
```
With:
```
The `_min_cfg()` factory (in `tinylab/bench/utils/min_cfg_factory.py`) creates minimal model configs
```

Replace line 7 (sources):
```
sources: [raw/articles/grid.py]
```
With:
```
sources: [tinylab/bench/utils/min_cfg_factory.py]
```

**Verification:** grep for the old path — should return zero matches.

**Constraints:** Do not modify any other file. One file per task. No commit.

### Task 1.2: Fix index Total pages count

**Objective:** Update the "Total pages" in index.md from 318 to the correct count.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/index.md:4`

**Code (complete, copy-paste):**

Replace line 4:
```
> Updated: 2026-12-04 | Total pages: 318
```
With:
```
> Updated: 2026-12-04 | Total pages: 239
```

Note: After Task 2.1 (adding 36 missing pages), the count will be 239. If adding pages later increases it, update again. For now, set to 239 as the baseline (213 concepts + 26 entities).

**Verification:** grep for "Total pages" — should show 239.

**Constraints:** Do not modify any other file. One file per task. No commit.

---

## Phase 2: High Fixes

### Task 2.1: Add 36 missing concept pages to index

**Objective:** Add all 36 concept pages that exist on disk but have no entry in index.md.

**Missing pages:**
```
adaptive-softmax
amx-throughput-analysis
attention-architecture-comparison
best-fit-packing
codi-architecture
component-verification
composition-execution-paths
composition-throughput-history
cpu-native-optimizations
cpu-training-throughput-optimization
data-loading-profiling
data-loading-reproducibility
data-pipeline-review
dataset-token-counts
deep-supervision
depth-generalization
diffusion-transformer
elastic-looped-transformers
fastsimcot-collapse-experiment-suite
flow-matching
frontier-repetition-suppression
imitation-loss
littlecurriculum-chat-dataset
looped-diffusion-transformer
m2r-mode-collapse-analysis
m2r-mode-collapse-experiment-design
m2r-train-all-1m-analysis
m2r-train-all-empirical-results
nemotron-sft
pareto-scoring
rectified-flow
simv1-architecture
ssd-chunkwise-attention
swa-full-context-audit
universal-transformer
unlikelihood-loss
```

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/index.md`

**Approach:** For each missing page, read its first heading to get the one-line summary, then add it in the appropriate section (alphabetical within section). The index uses `- ` for main items and `||- ` for sub-items. Place each page under the section where it best fits:
- Concepts about benchmarking/grids → "Bench Methodology" section
- Concepts about looping → "Looped Transformers" section
- Concepts about attention/architecture → "Concepts" section
- Concepts about data → "Concepts" section
- Concepts about RL/training → "Concepts" section

**Verification:** Run `grep -c '[[adaptive-softmax' wiki/index.md` — should return 1. Same for all 36 pages. Update Total pages count to 239 + 36 = 275 (but only if we haven't added entities yet).

**Constraints:** Do not add phantom entries. Only add pages that exist on disk. One file per task. No commit.

### Task 2.2: Add missing entity page to index

**Objective:** Add `solidSF` entity to index.md.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/index.md`

**Code:** Read `wiki/entities/solidSF.md` for its summary, then add it alphabetically under the Entities section.

**Verification:** grep for `solidSF` in index.md — should return 1.

**Constraints:** One file per task. No commit.

### Task 2.3: Cross-link 53 orphan pages (0 outbound wikilinks)

**Objective:** Add outbound wikilinks to all 53 pages with zero outbound links. Each page gets ≥2 links to related pages.

**Orphan pages:**
```
concepts/intra-interleaved-sparse-attention.md
concepts/large-window-laziness.md
concepts/data-loading-profiling.md
concepts/intel-emerald-rapids.md
concepts/bennett-weakness.md
concepts/banded-swa-context-extension.md
concepts/scout-segment-compression.md
concepts/open-thoughts-114k.md
concepts/codi-architecture.md
concepts/dataset-token-counts.md
concepts/limite-1b-violetto.md
concepts/pareto-scoring.md
concepts/fixed-point-convergence.md
concepts/talkie-1930.md
concepts/acowsik-self-play-pretraining.md
concepts/klpo-littlecurriculum-6m-reasoning.md
concepts/pi-attention.md
concepts/universal-transformer.md
concepts/simv1-architecture.md
concepts/littlecurriculum-chat.md
concepts/switch-attention.md
concepts/fastsimcot-collapse-experiment-suite.md
concepts/greg-diamos.md
concepts/verifiable-reasoning-curriculum.md
concepts/mathodyssey.md
concepts/diffusion-transformer.md
concepts/native-hybrid-attention.md
concepts/m2r-train-all-1m-analysis.md
concepts/swan-architecture.md
concepts/cpu-training-throughput-optimization.md
```
(and 24 more — see audit output for full list)

**Files:** Modify each orphan page individually.

**Approach:** For each page:
1. Read the page to understand its topic
2. Find 2+ natural targets using the index and the page's own content
3. Add a `## Cross-References` section at the end with structured links:
   ```markdown
   ## Cross-References
   
   - [[related-page-1]] — brief description of relationship
   - [[related-page-2]] — brief description of relationship
   ```
4. Default hub links when uncertain: `looping-methods`, `architecture-search-methodology`, `grid-bench-overview`, `cpu-native-training`, `tinylab-model-families`

**Verification:** After fixing all pages, re-run the outbound link count script — should show 0 pages with <2 links (or significantly fewer).

**Constraints:** One file per task. No commit. Do not add links to pages that don't exist.

### Task 2.4: Fix duplicate heading numbers (4 pages)

**Objective:** Renumber duplicate `### N.` headings in 4 pages.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/concepts/cpu-native-optimizations.md` (###3 and ###4 duplicated)
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/concepts/component-verification.md` (###1, ###2, ###8 duplicated)
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/concepts/eliciting-invented-reasoning-traces.md` (###1, ###2, ###4, ###5 duplicated)
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/concepts/frontier-repetition-suppression.md` (###3, ###4, ###5, ###10 duplicated)

**Approach:** Read each page, identify the duplicate heading numbers, and renumber sequentially. For example, if `### 3` appears twice, keep the first as `### 3` and change the second to `### 4`, then renumber all subsequent headings.

**Verification:** Run `grep '^### [0-9]' <file>` — all numbers should be unique within each page.

**Constraints:** One file per task. No commit. Preserve all content except heading numbers.

### Task 2.5: Merge thin pages (<20 lines) into parents

**Objective:** Merge 14 thin pages into their parent pages.

**Thin pages:**
```
concepts/greg-diamos.md: 15 lines
concepts/talkie-1930.md: 16 lines
concepts/reward-hacking.md: 16 lines
concepts/6m-klpo-littlecurriculum-playbook.md: 16 lines
concepts/greg-tiny-moe-reasoning.md: 16 lines
concepts/k5-knowledge-boundary.md: 18 lines
concepts/hrm.md: 18 lines
concepts/rectified-flow.md: 18 lines
concepts/tiny-lm-reasoning.md: 18 lines
concepts/intel-emerald-rapids.md: 19 lines
concepts/mathodyssey.md: 19 lines
concepts/diamo-vs-littlelearner.md: 19 lines
concepts/reward-seeking.md: 19 lines
concepts/depth-generalization.md: 19 lines
```

**Files:** Delete thin pages, merge content into parent pages.

**Approach:** For each thin page:
1. Read the thin page content
2. Find the parent page it belongs to (use the index to find the relevant section)
3. Append the thin page content as a subsection under the parent
4. Delete the thin page file
5. Update any inbound links from other pages to point to the parent

**Verification:** After merging, verify the page no longer exists on disk and its content appears in the parent.

**Constraints:** One file per task (or batch merges for related pages). No commit. Preserve all content.

---

## Phase 3: Medium Fixes

### Task 3.1: Add state indicators to pages missing them

**Objective:** Add `state: [CURRENT]` or `state: [FUTURE]` to the 77 pages missing this field.

**Files:** 77 concept + entity pages.

**Approach:** For each page:
1. Read the page content
2. Determine if the content describes current state (`[CURRENT]`) or planned/future state (`[FUTURE]`)
3. Heuristics:
   - Pages with `TODO` markers → `[FUTURE]`
   - Pages referencing functions/files that exist in the current codebase → `[CURRENT]`
   - Pages describing architecture that matches the actual code → `[CURRENT]`
   - Pages with `draft` in frontmatter → check content to decide
4. Add `state: [CURRENT]` or `state: [FUTURE]` to the frontmatter

**Verification:** After fixing, re-run the state check script — should show 0 pages without state indicator.

**Constraints:** One file per task. No commit. Be conservative — mark as `[CURRENT]` only when content matches actual code.

### Task 3.2: Add source references to pages missing them

**Objective:** Add `sources:` field to the 26 pages missing this field.

**Files:** 26 concept + entity pages.

**Approach:** For each page:
1. Read the page content
2. Identify the source files it references (check code paths, paper URLs, etc.)
3. Add `sources: [path/to/source1.md, path/to/source2.py]` to frontmatter
4. If the page describes concepts from a paper, add the paper's raw article if available

**Verification:** After fixing, re-run the sources check — should show 0 pages missing sources.

**Constraints:** One file per task. No commit. Do not fabricate source paths — only use files that exist.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies:
1. All 36 missing pages are in index
2. All 53 orphan pages have ≥2 outbound links
3. All duplicate heading numbers are fixed
4. All thin pages are merged
5. All state indicators and sources are present
6. `grep -c '[[.*' wiki/index.md` matches Total pages count
7. `git diff --stat` shows expected changes
