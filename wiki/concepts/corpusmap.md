---
title: CorpusMap
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [rag, entity-resolution, cross-document-coreference, agentic-search, navigation-layer, graph-rag, corpus2skill]
sources: [raw/articles/corpusmap-entity-centric-navigation.md]
related: [graph-rag, hippocampal-memory, corpus2skill, llm-wiki, structured-linked-data, context-language-models, bpe-adversarial-vulnerabilities]
state: current
---
---
# CorpusMap

Entity-centric navigation layer for agentic document search. CorpusMap precomputes cross-document entity links once, then exposes them as source-grounded Entity Pages that agents can traverse at query time instead of rediscovering relationships on every search.

## Problem

Flat document search forces agents to re-infer inter-document relationships on every query. The same project, person, or system appears across many files, but a flat retriever gives no signal about which other files mention the same entity. Iterative search re-spends tokens on entity linking and often misses complementary evidence. [[context-language-models]] (Bash-editable context) shares the same motivation: reduce redundant token spend by precomputing structure.

## Mechanism

Offline pipeline builds a bipartite graph (entities ↔ documents):

1. **Type catalog.** LLM samples documents and induces a corpus-specific entity-type catalog (project, incident, person, system, etc.).
2. **Local extraction.** Mentions inside each document are grouped into document-local entities via LLM prompt or open NER (GLiNER).
3. **Cross-document resolution.** Incremental registry. Each local entity is resolved against existing entries: LINK (merge), ADD (new), or UNRESOLVED. Backend: LLM evidence weighing or off-the-shelf zero-shot linker (GLinker + GLiNER).
4. **Filtering and rendering.** Keep entities appearing in ≥2 documents. Render Entity Pages with overview, source-attributed key facts, surface names, and backlinks to every mentioning document.

Entity–entity edges were tested and found unnecessary: pages grew 27–52%, tokens rose 28%, document recall was unchanged. Search over entity-page text already recovers most related entities.

## Results

Reported across 7 models and 3 benchmarks:
- Overall quality +6.4 to +11.7 points versus raw-corpus agentic search
- 34–57% fewer input tokens
- Beats LLM Wiki layer, Corpus2Skill hierarchy, document pages, and group pages
- Off-the-shelf GLiNER + GLinker (no LLM calls) remains competitive with LLM-built map

## Key properties

- **Map reuse.** Map built by a cheaper model can be reused by stronger models.
- **Incremental update.** New documents resolve against existing registry only; large token savings versus full rebuild.
- **Query-time ranking.** Agent can be given candidate entity pages / linked documents ranked by BM25 over page text.
- **No external knowledge base.** All resolution is corpus-internal.

## Comparison to related approaches

| Approach | What it does | How CorpusMap differs |
|---|---|---|
| GraphRAG (Edge et al. 2024) | Entity–relation graph, community summaries; hidden from generator | Graph exposed as traversable navigation layer; links are query-independent; see [[bpe-adversarial-vulnerabilities]] for why flat search is fragile on adversarial corpora |
| HippoRAG (Gutiérrez et al. 2024) | KG + Personalized PageRank for multi-hop QA | Optimizes evidence discovery, not multi-hop graph reasoning |
| Corpus2Skill (Sun et al. 2026) | Hierarchical skill tree; agent drills down and backtracks | Many-to-many entity links vs one-to-few branch placement |
| LLM Wiki (Karpathy 2026) | Persistent interlinked markdown; LLM decides page schema | Fixed schema: resolved entities with explicit source attribution |
| Structured Linked Data (Volpini et al. 2026) | JSON-LD entity pages with dereferenceable URIs | Induces entities from raw files; no linked-data markup required |
| ReAct / iterative retrieval | Improves search policy over flat corpus | Precomputed links; relationships not re-inferred per trajectory |

## Research gaps

- **Resolution error propagation.** False merges create wrong hubs; false splits hide evidence. No dedicated entity-resolution F1 reported.
- **Entity granularity.** Project vs work-item vs ticket vs person; catalog induction is corpus-specific.
- **Temporal facts.** Entity Pages aggregate statements that may contradict across time; no explicit temporal scoping.
- **Composition with GraphRAG.** Entity pages for navigation + community summaries for sensemaking may combine.
- **Open-domain vs enterprise.** Likely helps most when named objects recur across sources (tickets, specs, design docs).

## Implementation sketch

```
corpus/
  raw/                  # immutable sources
map/
  registry.jsonl        # entity id, type, aliases, doc ids, resolution confidence
  entities/             # one markdown Entity Page per cross-doc entity
  catalog.md            # induced types and identity criteria
  log.md                # incremental update decisions (LINK / ADD / UNRESOLVED)
```

Entity Page schema:
- Canonical name and type
- Aliases observed
- Overview (short, source-grounded)
- Key facts, each with source path and span
- Backlinks to every mentioning document
- Resolution notes

## One-sentence summary

Build the cross-document entity index once, expose multi-document entities as source-grounded pages with backlinks, and let agents traverse the bipartite map instead of re-discovering the same links on every query.
