---
title: Talkie-1930
ingested: 2026-09-30
status: entity
state: current
sources: []
---
---
# Talkie-1930

Talkie-1930 is a contamination-controlled benchmark dataset designed to test language models on content that predates digital computers, Python, and post-1930 events. It serves as a contamination-free evaluation against modern benchmarks that may suffer from training data leakage.

## Key Details

- **Content scope:** Pre-1930 knowledge, events, and concepts
- **Exclusions:** No digital computers, no Python, no post-1930 events
- **Purpose:** Contamination-free evaluation — tests whether models genuinely understand historical knowledge vs. memorizing from modern training corpora
- **Relation to project:** Referenced in the [outrageously-small AMX LM wiki brief](../raw/articles/outrageously-small-amx-lm-wiki-brief.md) as a contamination control benchmark

## Why Contamination Control Matters

As models are trained on increasingly large web-scale corpora, contamination (training data overlapping with evaluation data) becomes a significant concern. Talkie-1930 provides a clean evaluation surface by restricting content to a period before the internet and digital computing existed, making contamination from modern training corpora essentially impossible.

## Resources

- Source: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)

## See Also

- [[architecture-search-methodology]]
- [[edu-datasets-comparison]]
- [[dataset-token-counts]]
