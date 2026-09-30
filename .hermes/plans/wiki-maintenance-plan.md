# Wiki Maintenance Plan

> **Goal:** Bring the wiki to 100% schema compliance, zero phantom refs, zero missing frontmatter, and clean cross-linking.
> **Scope:** 111 pages (17 entities, 94 concepts) across entities/, concepts/, and root.
> **Status:** Draft — awaiting approval to execute.

---

## Current State (2026-09-30)

- **111 total pages:** 17 entities, 94 concepts
- **Index:** 113 entries (includes some `||-` formatting artifacts); 2 pages missing (`v1-tokenizer-comparison`, `v2-optimization`)
- **Header says 114** (correct after this session's ingest)
- **0 self-references**
- **0 pages with <2 outbound wikilinks**
- **26 pages with duplicate wikilinks** (13 total duplicates)
- **7 pages with missing frontmatter fields** (3 system files + 4 content pages)
- **9 non-taxonomy tags** used only in the 4 newly ingested pages
- **7 raw notes files** in `raw/notes/` — 2 special-token Perplexity exports, 5 message1-4.txt and v1-notes.txt
- **26 raw articles** in `raw/articles/` — some are duplicates of already-ingested content

---

## Phase 1: Fix Index Completeness

**Problem:** 2 pages missing from index (`v1-tokenizer-comparison`, `v2-optimization`). Index uses mixed `||-` and `-` bullet formats, making parsing unreliable.

**Actions:**
1. Add `v1-tokenizer-comparison` and `v2-optimization` to index under Concepts section
2. Standardize all index bullets to `- [[slug|Title]]` format (remove `||-` artifacts)
3. Verify index page count matches actual total (114)

**Files:** `index.md`
**Risk:** Low — purely additive/corrective

---

## Phase 2: Remove Duplicate Wikilinks

**Problem:** 26 pages have duplicate wikilinks (13 total duplicates). Most are in "See Also" sections where the same link appears twice.

**Affected pages (with duplicate count):**
- `index.md`: 4 duplicates (`amx-reasoning-v1-instruct` x2, `cpu-native-training` x2, `fprm` x2)
- `concepts/training-inference-mismatch.md`: 2 duplicates
- `concepts/roofline.md`: 2 duplicates
- `concepts/coconut-latent-cot.md`: 2 duplicates
- `concepts/v1-improvements.md`: 6 duplicates
- `concepts/l3-cache-optimization.md`: 2 duplicates
- `concepts/looped-transformer.md`: 3 duplicates
- `concepts/m2r-architecture.md`: 3 duplicates
- 17 other pages with 1 duplicate each

**Actions:**
1. Deduplicate wikilinks in all 26 pages
2. Preserve meaningful "See Also" sections but remove exact duplicates

**Files:** 26 concept/entity pages
**Risk:** Low — removing exact duplicates

---

## Phase 3: Fix Frontmatter Compliance

**Problem:** 4 content pages missing required frontmatter fields.

**Affected pages:**
- `concepts/layer-variant-cycling.md` — missing `type:`
- `concepts/4-axis-bench-compose-maxxing.md` — missing `sources:`
- `concepts/dataset-engineering-lexical-graph.md` — missing `sources:`
- `concepts/concurrent-training-inference-l3.md` — missing `sources:`

**Actions:**
1. Add `type: concept` to `layer-variant-cycling.md`
2. Add `sources:` to the 3 TODO pages (can reference the raw source files)
3. Verify all pages have all 5 required fields: `title`, `type`, `tags`, `sources`, `state`

**Files:** 4 pages
**Risk:** Low — purely additive

---

## Phase 4: Fix Tag Taxonomy Compliance

**Problem:** 9 non-taxonomy tags used in the 4 newly ingested pages.

**Non-taxonomy tags that need to be added to SCHEMA.md:**
- `architecture-ablation` → add under **Meta**
- `contamination-control` → add under **Data**
- `curriculum-design` → add under **Data**
- `decontamination` → add under **Data**
- `experimental-design` → add under **Meta**
- `verification` → add under **Data**
- `verified` → add under **Data**
- `deepseek-r1` → add under **Reasoning** (as a source tag)
- `cross-domain` → add under **Data**

**Actions:**
1. Add all 9 tags to SCHEMA.md in appropriate categories
2. No page updates needed — tags already used are valid

**Files:** `SCHEMA.md`
**Risk:** Low — purely additive to taxonomy

---

## Phase 5: Clean Up Raw Files

**Problem:** 7 raw notes files in `raw/notes/` are not renamed or documented. 26 raw articles in `raw/articles/` include duplicates.

**Raw notes files:**
- `I've seen some long special tokens what's up with.md` — Perplexity export (already ingested as `special-token-design.md`)
- `What special tokens are useful for reasoning model.md` — Perplexity export (already ingested as `special-token-categories.md`)
- `message1.txt` through `message4.txt` — agent conversation logs (already ingested)
- `v1-notes.txt` — agent orientation notes (already ingested)

**Raw articles (duplicates):**
- `bpe-tokenizer-adversarial-vulnerabilities-2026.md` and `bpe-tokenizer-adversarial-vulnerabilities.md` — likely the same source
- `likely-path-worked-math-pretrain-then-tpt.md` and `likely-path-worked-math-then-tpt.md` (wiki page) — duplicate content

**Actions:**
1. Rename the 2 Perplexity exports to descriptive names
2. Rename message1-4.txt and v1-notes.txt to descriptive names
3. Remove duplicate raw articles (keep the newer/cleaner version)
4. Update source references in wiki pages if needed

**Files:** 7 files in `raw/notes/`, 2 files in `raw/articles/`
**Risk:** Low — file management only

---

## Phase 6: Improve Cross-Linking (Optional)

**Status:** Current audit shows 0 pages with <2 outbound wikilinks. However, many pages have exactly 2 links and could benefit from more connections to hub pages.

**Suggested hub pages to link to:**
- `m2r-architecture.md` — central architecture page
- `training-methods.md` — central training page
- `looped-transformer.md` — central looping page
- `self-play-pretraining.md` — central pretraining page

**Actions:**
1. Add 1-2 outbound wikilinks to thin pages that reference these hubs but don't link to them
2. Focus on pages that mention hub concepts but link elsewhere

**Files:** ~20 pages (estimated)
**Risk:** Low — adding links, not removing

---

## Execution Order

1. **Phase 1** (index) — foundation, affects everything else
2. **Phase 2** (duplicates) — cleanup
3. **Phase 3** (frontmatter) — schema compliance
4. **Phase 4** (tags) — taxonomy alignment
5. **Phase 5** (raw files) — housekeeping
6. **Phase 6** (cross-linking) — polish

---

## Verification

After all phases complete:
- 0 pages missing from index
- 0 duplicate wikilinks
- 0 pages with missing frontmatter fields
- 100% tag taxonomy compliance
- 0 self-references
- All raw notes files renamed to descriptive titles
- Index page count matches actual total (114)
