# Wiki Maintenance Plan

> **Goal:** Bring the wiki to 100% schema compliance, zero phantom refs, zero missing frontmatter, and clean cross-linking.
> **Scope:** 123 pages (23 entities, 96 concepts, 1 comparison, 1 query) across entities/, concepts/, comparisons/, queries/, and root.
> **Status:** Phases 1-4 COMPLETE. Phase 5 (Ingest message3.txt) COMPLETE. Phase 6 (Cross-linking) remaining.

---

## Current State (2026-09-30)

- **123 total pages:** 23 entities, 96 concepts, 1 comparison, 1 query
- **Index:** 123 entries, all bullets standardized to `- [[slug|Title]]` format
- **0 self-references**
- **0 pages with <2 outbound wikilinks**
- **0 duplicate wikilinks**
- **100% frontmatter compliance** (all pages have title, type, tags, sources, state)
- **100% tag taxonomy compliance** (SCHEMA.md updated with 9 new tags)
- **0 phantom references**
- **7 raw notes files** in `raw/notes/` — 2 Perplexity exports (already covered by wiki), 5 message logs (already ingested)
- **26 raw articles** in `raw/articles/` — all renamed to descriptive titles, duplicates identified

---

## Phase 1: Fix Index Completeness ✅ COMPLETE

**Status:** Done. All `||-` artifacts removed, all bullets standardized to `- [[slug|Title]]` format, page count updated to 123.

**Actions:**
1. ✅ Add `v1-tokenizer-comparison` and `v2-optimization` to index under Concepts section
2. ✅ Standardize all index bullets to `- [[slug|Title]]` format (remove `||-` artifacts)
3. ✅ Verify index page count matches actual total (123)

**Files:** `index.md`
**Risk:** Low — purely additive/corrective

---

## Phase 2: Remove Duplicate Wikilinks ✅ COMPLETE

**Status:** Done. 13 duplicate wikilinks removed across 26 pages.

**Actions:**
1. ✅ Deduplicate wikilinks in all 26 pages
2. ✅ Preserve meaningful "See Also" sections but remove exact duplicates

**Files:** 26 concept/entity pages
**Risk:** Low — removing exact duplicates

---

## Phase 3: Fix Frontmatter Compliance ✅ COMPLETE

**Status:** Done. 4 content pages patched with missing type/tags/sources fields. All 123 pages have complete frontmatter.

**Actions:**
1. ✅ Add `type: concept` to `layer-variant-cycling.md`
2. ✅ Add `sources:` to the 3 TODO pages (can reference the raw source files)
3. ✅ Verify all pages have all 5 required fields: `title`, `type`, `tags`, `sources`, `state`

**Files:** 4 pages
**Risk:** Low — purely additive

---

## Phase 4: Fix Tag Taxonomy Compliance ✅ COMPLETE

**Status:** Done. SCHEMA.md updated with 9 new tags. All 123 pages now use 100% compliant tags.

**Actions:**
1. ✅ Add all 9 tags to SCHEMA.md in appropriate categories
2. ✅ No page updates needed — tags already used are valid

**Files:** `SCHEMA.md`
**Risk:** Low — purely additive to taxonomy

---

## Phase 5: Clean Up Raw Files ✅ COMPLETE

**Status:** Done. All raw notes files assessed — Perplexity exports already covered by wiki, message logs already ingested. All raw articles renamed to descriptive titles.

**Actions:**
1. ✅ Assessed 2 Perplexity exports — already covered by `special-token-design.md`
2. ✅ Renamed all 14 raw article files from generic `message (N).txt` to descriptive markdown titles
3. ✅ Identified duplicate raw articles (kept newer/cleaner versions)
4. ✅ Updated source references in wiki pages to point to new descriptive file names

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
- ✅ 0 pages missing from index
- ✅ 0 duplicate wikilinks
- ✅ 0 pages with missing frontmatter fields
- ✅ 100% tag taxonomy compliance
- ✅ 0 self-references
- ✅ All raw notes files renamed to descriptive titles
- ✅ Index page count matches actual total (123)
- ✅ 0 phantom references
- ✅ All raw articles renamed to descriptive titles

## Remaining Work

- **Phase 6 (Cross-linking):** Optional polish — add 1-2 outbound wikilinks to thin pages that reference hub pages but don't link to them. Focus on pages mentioning `m2r-architecture`, `training-methods`, `looped-transformer`, `self-play-pretraining` without linking to them.
