---
title: Doc Isolation
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [architecture, cpu-native, data]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Doc Isolation

## Overview
A training configuration (`doc_isolation: true`) that prevents attention state from leaking across documents in packed multi-doc sequences. Critical for [[m2r-architecture]] training.

## Why It Matters
- Training window packs many documents
- SWA otherwise attends into neighbors
- Linear attention carries state across the whole window
- Without `doc_isolation`, eval contamination occurs silently

## Open Problem
Diamos lists this as an engineering tripwire: "Fuzz this." Linear attention carrying state across packed docs is a silent eval contaminant if `doc_isolation` flips off.

## Related
- [[linear-attention]] — the layer that carries state
- [[sliding-window-attention]] — the layer that leaks without isolation
- [[m2r-architecture]] — where this is configured
- [[cpu-native-training]] — where packed sequences are common
