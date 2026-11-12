---
title: Rename Special Tokens m2rlab → tinylab
description: Rename all special token namespace from m2rlab to tinylab
created: 2026-11-12
status: draft
---

# Rename Special Tokens: m2rlab → tinylab

## Goal

Replace all `m2rlab` namespace references in special tokens with `tinylab`. The PUA code points (U+F0000–U+F000E) stay the same. Only the human-readable marker text changes.

Current: `<|atom:m2rlab:v0:turn:user|>`
New: `<|atom:tinylab:v0:turn:user|>`

## Scope

### Code (5 files, ~30 occurrences)

| File | Occurrences | What changes |
|------|-------------|--------------|
| `tinylab/data/special_tokens.py` | 2 | Docstring naming convention |
| `tinylab/data/dataset.py` | 1 | `assistant_marker` string literal |
| `tinylab/infer.py` | 6 | Prompt generation markers |
| `tinylab/api_server.py` | 6 | API prompt markers (both `simcot` and `v0` variants) |
| `tinylab/train/snapshot.py` | 5 | Snapshot display markers |

### Scripts (3 files, ~12 occurrences)

| File | Occurrences | What changes |
|------|-------------|--------------|
| `scripts/sample_datasets.py` | 5 | Sample output markers |
| `scripts/sample_dataset.py` | 5 | Sample output markers |
| `tinylab/scripts/sample_datasets.py` | 5 | Copy of above (in tinylab/ dir) |

### Wiki (3 files, ~24 occurrences)

| File | Occurrences | What changes |
|------|-------------|--------------|
| `wiki/entities/special-token-design.md` | 15 | Token mapping table + namespace description |
| `wiki/concepts/data-pipeline-review.md` | 7 | Example markers |
| `wiki/concepts/private-use-areas.md` | 1 | Reserved area description |

### NOT changing

- **PUA code points**: U+F0000–U+F000E stay exactly the same. These are the actual token IDs in the tokenizer.
- **Vendor model**: `vendor/amx-reasoning-v1-instruct/` has zero m2rlab references. No changes needed.
- **Existing checkpoints**: Checkpoints store token IDs, not marker text. No migration needed.
- **simcot variant**: `tinylab/api_server.py` has `<|atom:m2rlab:simcot:...|>` markers. These should also become `<|atom:tinylab:simcot:...|>`.

## Strategy

Phase 0: Verify all occurrences with grep before touching anything.
Phase 1: Patch source files (code + scripts).
Phase 2: Patch wiki documentation.
Phase 3: Verify no m2rlab references remain.

## Trade-offs

- **Breaking change**: Any external data or prompts using `<|atom:m2rlab:...|>` markers will no longer match. The PUA code points are identical, so the tokenizer itself works fine — only the text representation changes.
- **No checkpoint migration needed**: Checkpoints store token IDs (integers), not marker strings. Existing models continue to work.
- **One-way rename**: After this change, all new data will use `tinylab` markers. Old data with `m2rlab` markers will still parse correctly (same PUA bytes) but will display differently in snapshots.
