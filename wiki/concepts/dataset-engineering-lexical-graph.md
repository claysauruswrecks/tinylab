---
---
title: Dataset Engineering — Lexical Graph
created: 2026-09-25
updated: 2026-09-25
type: concept
tags: [dataset, data-curation, synthetic-data, lexical-graph]
confidence: low
sources: [raw/articles/dataset-engineering-lexical-graph.md]
state: draft
---

## Status
TODO — not yet started.

## Goal
Build a word-to-definition graph to resolve unknown terms in synthetic definitions, preventing circular or opaque data generation.

## Requirements

### 1. Exhaustive English dictionary
- Compile a comprehensive dictionary of all existing English words
- Source: multiple open-source dictionaries (e.g., `/usr/share/dict/words`, English Wiktionary dump, CMU Pronouncing Dictionary)
- Output: flat file or SQLite database of word → definition entries

### 2. Word-to-definition graph
- Each word maps to one or more definitions
- Each definition is itself a text string that may contain unknown words
- The graph structure lets you trace: word → definition → unknown words → look up those words → their definitions → repeat
- Graph edges: word → (definition, definition_index), definition → (set of words it contains)
- Bidirectional lookup: given a word, find its definition; given a definition, find which words use it

### 3. Dictionary scan tool
- CLI or library function that takes a text file as input
- Scans all words in the text against the dictionary
- Reports words not found in the dictionary (unrecognized vocabulary)
- Output: list of unknown words with line/offset positions

## Implementation approach
- Start with CMU Pronouncing Dictionary as a baseline (≈130K words)
- Augment with English Wiktionary XML dump for broader coverage (definitions from Wiktionary are already structured)
- Wiktionary XML provides word → part-of-speech → numbered definitions, which maps naturally to the graph structure
- Use SQLite for the database (portable, queryable, supports graph traversal with recursive CTEs)
- The scan tool is a thin wrapper: tokenize input → lowercase → check existence in SQLite → report misses

## Relation to other work
- Feeds into synthetic data generation pipelines to ensure definitions are self-contained
- Complements [[self-play-pretraining]]'s approach of using computable programs as data — the graph ensures generated definitions don't silently depend on undefined terms
- Related to [[tiny-models-emergence]] training quality — opaque or broken training data degrades emergence

## Open questions
- What is the word count threshold for "exhaustive"? 100K? 300K? 1M?
- Should we handle word inflections (plural, past tense) separately or normalize them?
- Should the graph include part-of-speech tags?
- How deep do we want to go for recursive definition resolution (e.g., definition A uses word B, definition B uses word C)?
