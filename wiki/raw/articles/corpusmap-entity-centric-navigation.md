---
source_url: https://arxiv.org/abs/2609.37226
ingested: 2026-10-06
sha256: placeholder
sha256: bed8377178fc13a4e0ece2d8ad19cb8086b633f7fa36593cbfd54290a6fc9a29
---
# CorpusMap and Entity-Centric Navigation for Agentic Document Search

**Primary paper:** Jeong, Jauhar, Hwang, and Nam. *Follow the Entities: A Corpus Map for Agentic Search*. arXiv:2609.37226 (29 Sep 2026). KAIST and Microsoft.  
https://arxiv.org/abs/2609.37226  
https://arxiv.org/html/2609.37226

**Purpose of this note:** Prior-art and related-work briefing for later implementation of an entity-anchored navigation layer over large document collections (enterprise knowledge bases, research corpora, multi-source project archives). Written for ingestion by an LLM-wiki / agent memory skill.

---

## 1. Problem the paper targets

Agents that search flat document collections must rediscover inter-document relationships on every query. A relevant file gives no signal about which other files mention the same project, person, incident, system, or vendor. Iterative search therefore re-spends tokens on the same entity linking, often misses complementary evidence, and scales poorly.

CorpusMap precomputes those links once. Recurring entities become first-class navigation objects. Original documents stay untouched. The agent reads a document, follows an entity to its page, and jumps to every other document that mentions it.

Reported results (7 models, 3 benchmarks): overall quality +6.4 to +11.7 points versus raw-corpus agentic search, with 34–57% fewer input tokens. The map also beats an LLM Wiki layer, a hierarchical skill-tree layer (Corpus2Skill), document pages, and group pages. Construction can be done without LLM calls and updated incrementally.

---

## 2. How the map is built

Offline pipeline (Section 3.3, Algorithm 1):

1. **Type catalog.** LLM samples documents and induces a corpus-specific entity-type catalog (project, incident, person, system, etc.). Types are verified for stable identity criteria.
2. **Local extraction.** Mentions inside each document are grouped into document-local entities. Backend: LLM prompt or open NER (GLiNER).
3. **Cross-document resolution.** Incremental registry. For each local entity, retrieve candidate registry entries and decide LINK, ADD, or UNRESOLVED. Backend: LLM evidence weighing or off-the-shelf zero-shot linker (GLinker + GLiNER). No external knowledge base is required.
4. **Filtering and rendering.** Keep only entities that appear in ≥2 documents. Render an Entity Page: overview, source-attributed key facts, surface names, and links to every mentioning document. Result is a bipartite graph (entities ↔ documents).

Entity–entity edges were tested and did not help: pages grew 27–52%, tokens rose up to 28%, document recall was essentially unchanged. Search over entity-page text already recovers most related entities.

Practical properties shown in the paper:
- Map built by a cheaper model can be reused by stronger models.
- Off-the-shelf GLiNER + GLinker instantiation (no LLM calls for extraction/linking/rendering) remains competitive with the LLM-built map and still beats raw corpus search.
- Incremental update reuses the registry; large token savings versus full rebuild.
- At query time the agent can be given candidate entity pages / linked documents ranked by BM25 over page text.

---

## 3. Related work taxonomy

### 3.1 Graph-structured retrieval (structure hidden from the generator)

**GraphRAG** — Edge et al., 2024. *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*. arXiv:2404.16130.  
https://arxiv.org/abs/2404.16130  
LLM extracts an entity–relation graph, clusters communities, pre-generates community summaries. Used for global sensemaking questions. The graph and summaries stay inside the retriever; the generator receives a fixed context. CorpusMap's contrast: the entity–document graph is exposed as a traversable navigation layer the agent can walk at inference time, and links are query-independent.

**HippoRAG** — Gutiérrez et al., 2024. *HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models*. NeurIPS 2024. arXiv:2405.14831.  
https://arxiv.org/abs/2405.14831  
LLM + knowledge graph + Personalized PageRank for multi-hop QA. Strong single-step retrieval relative to iterative methods. Again the graph is a retrieval index, not an agent-facing map of source documents. CorpusMap does not claim better multi-hop graph reasoning; it claims cheaper evidence discovery when the same entities recur across files.

**Foundational RAG** — Lewis et al., 2020. *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS.  
Independent passage scoring discards most inter-document structure.

### 3.2 Agent-facing corpus organization

**LLM Wiki pattern** — Karpathy, 2026. LLM Wiki gist.  
https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f  
Persistent interlinked markdown compiled at ingest time rather than re-derived per query. Entity pages, topic pages, contradiction notes. CorpusMap uses this as a baseline and argues that letting the LLM decide what becomes a page and how facts are merged degrades as the corpus grows. CorpusMap fixes the page schema to resolved entities and keeps source attribution explicit.

**Corpus2Skill** — Sun, Wei, and Hsieh, 2026. *Corpus2Skill: Distilling Enterprise Knowledge into Navigable Agent Skills for QA and RAG*. arXiv:2604.14572 (EMNLP 2026 Findings).  
https://arxiv.org/abs/2604.14572  
Offline compiler builds a hierarchical skill directory; agent drills from coarse summaries to documents and backtracks. Wins on single-domain corpora with a recoverable taxonomy; loses on open-domain or homogeneous pools. CorpusMap's critique: a document is placed under one or few branches, so evidence about the same entity can be split. Entity pages allow many-to-many links.

**ReAct and iterative retrieval** — Yao et al., 2023. *ReAct: Synergizing Reasoning and Acting in Language Models*. ICLR.  
https://arxiv.org/abs/2210.03629  
Jiang et al., 2023. *Active Retrieval Augmented Generation*. EMNLP.  
Improve the search policy over a still-flat corpus. Relationships inferred on one trajectory are not reused.

**Structured linked data as memory** — Volpini et al., 2026. *Structured Linked Data as a Memory Layer for Agent-Orchestrated Retrieval*. arXiv:2603.10700.  
https://arxiv.org/abs/2603.10700  
JSON-LD / dereferenceable entity pages plus agent instructions. Enhanced entity pages improved accuracy ~30% in both standard and agentic RAG across four domains. Closest external relative in spirit: entity pages as navigable memory. Differs in assuming linked-data markup rather than inducing entities from raw files.

### 3.3 Entity resolution and cross-document coreference (the substrate)

CorpusMap does not propose a new resolver. It treats cross-document entity resolution as an offline index-construction step.

Classic and survey lineage cited or directly relevant:
- Cybulska and Vossen, 2014. Cross-document event coreference (LREC).
- Barhom et al., 2019. *Revisiting Joint Modeling of Cross-Document Entity and Event Coreference Resolution*. ACL.  
  https://aclanthology.org/P19-1405/
- Cattan et al. End-to-end cross-document coreference over predicted mentions (ECB+). arXiv:2106.01210 and follow-ups.  
  https://arxiv.org/abs/2106.01210
- Allaway et al., 2021. *Sequential Cross-Document Coreference Resolution*. EMNLP.  
  https://aclanthology.org/2021.emnlp-main.382/
- Papadakis et al., 2021. *Blocking and Filtering Techniques for Entity Resolution: A Survey*. ACM Computing Surveys.
- Li et al., 2020. Deep entity matching with pretrained language models (PVLDB).

Recent lightweight stack used in the paper's ablations:
- GLiNER — zero-shot open NER (urchade/GLiNER).  
  https://github.com/urchade/GLiNER
- GLinker / GLiNER bi-encoder — Stepanov et al. *The Million-Label NER: Breaking Scale Barriers with GLiNER bi-encoder*. arXiv:2602.18487 (2026). Knowledgator GLinker framework.  
  https://arxiv.org/abs/2602.18487  
  https://github.com/Knowledgator/GLinker

Within-document coreference (Lee et al. 2017 e2e-coref and cache-based long-document variants) is a prerequisite, not the contribution. Cross-document clustering remains the hard step: aliasing, sparse identifiers, and no Wikipedia coverage for internal project names.

### 3.4 What is actually new

The novelty claim is the navigation layer, not the linker:
- Entities as shared, query-independent anchors over a flat private corpus.
- Entity Pages that aggregate source-attributed facts and backlinks, leaving originals in place.
- Measured agent quality and token gains against raw search and against other agent-facing layers (wiki, skill tree, document page, group page).
- Demonstration that a non-LLM construction path is viable.

---

## 4. Implementation sketch for a research project

Suggested layout (compatible with an LLM-wiki skill that already maintains markdown pages):

```
corpus/
  raw/                  # immutable sources
map/
  registry.jsonl        # entity id, type, aliases, doc ids, resolution confidence
  entities/             # one markdown Entity Page per cross-doc entity
  catalog.md            # induced types and identity criteria
  log.md                # incremental update decisions (LINK / ADD / UNRESOLVED)
```

Entity Page schema (minimum):
- Canonical name and type
- Aliases observed
- Overview (short, source-grounded)
- Key facts, each with source path and span
- Backlinks to every mentioning document
- Resolution notes (ambiguous merges left unresolved)

Agent tools:
- List / open entity page
- Search entity pages (BM25 or embedding over name + facts)
- Open linked raw document
- Optional candidate injection: top entity pages for the query, then their documents

Construction backends to A/B:
- LLM catalog + LLM resolve + LLM render (highest quality, highest cost)
- GLiNER extract + GLinker resolve + template render (no LLM; paper's off-the-shelf path)
- Hybrid: cheap model builds the map, frontier model only answers

Update policy:
- New document: extract local entities, resolve against existing registry only, re-render affected pages.
- Do not rebuild entity–entity edges unless a later ablation shows value on your corpus.

Evaluation axes the paper already uses and that a follow-on project should keep:
- Answer correctness / completeness / factuality
- Context or document recall (evidence discovery)
- Input tokens and cost per query
- Map reuse across models
- Incremental update cost vs full rebuild
- Distractor scaling (larger corpus, same gold evidence)

---

## 5. Gaps and research directions

- Resolution error propagation. False merges create wrong navigation hubs; false splits hide evidence. The paper leaves low-confidence cases unresolved, but does not report a dedicated entity-resolution F1 on the enterprise corpora. A research implementation should log precision/recall of links against a small human-adjudicated sample.
- Entity granularity. Project vs work-item vs ticket vs person. Catalog induction is corpus-specific and under-specified for mixed technical + business archives.
- Temporal facts. Entity Pages aggregate statements that may contradict across time (status, owner, version). Source attribution helps; explicit temporal scoping is not the focus.
- Comparison to GraphRAG-style community summaries on the same agentic benchmarks. GraphRAG optimizes global summarization; CorpusMap optimizes multi-document evidence gathering. They may compose: entity pages for navigation, community summaries for sensemaking.
- Open-domain vs enterprise. Corpus2Skill already shows hierarchical navigation is not universal. Entity anchors likely help most when the same named objects recur across sources (tickets, specs, design docs, incidents) and help less on homogeneous news or single-fact pools.
- Agent interface. Paper agents use shell-style navigation (grep, open). A wiki skill can expose the same graph as markdown with wikilinks; the open question is whether the model follows links more reliably in one interface than the other.

---

## 6. Minimal reading list

1. Jeong et al. 2026. CorpusMap. https://arxiv.org/abs/2609.37226
2. Edge et al. 2024. GraphRAG. https://arxiv.org/abs/2404.16130
3. Gutiérrez et al. 2024. HippoRAG. https://arxiv.org/abs/2405.14831
4. Sun et al. 2026. Corpus2Skill. https://arxiv.org/abs/2604.14572
5. Karpathy 2026. LLM Wiki. https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
6. Volpini et al. 2026. Structured linked data as agent memory. https://arxiv.org/abs/2603.10700
7. Stepanov et al. 2026. GLiNER bi-encoder / GLinker. https://arxiv.org/abs/2602.18487
8. Cattan et al. End-to-end cross-document coreference. https://arxiv.org/abs/2106.01210
9. Barhom et al. 2019. Joint cross-document entity and event coreference. https://aclanthology.org/P19-1405/
10. Yao et al. 2023. ReAct. https://arxiv.org/abs/2210.03629

---

## 7. One-sentence positioning for later implementation

Build the cross-document entity index once, with a resolver that can be LLM or GLiNER/GLinker, expose only multi-document entities as source-grounded pages with backlinks, and let the agent traverse that bipartite map instead of re-discovering the same links on every query.

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
