# Wiki Schema

## Domain
AI/ML research — hardware-aware small-language-model design, CPU-native training (Intel AMX), pedagogically-bounded pretraining, and RL training stabilization under training-inference mismatch. Covers the Diamos/LittleLearner program: tiny LMs designed from the roofline up, the inverse question of what capabilities cannot be acquired post-training, and correction methods (e.g., score centering) for stable off-policy RL training.

## Conventions
- File names: lowercase, hyphens, no spaces (e.g. `amx-reasoning.md`)
- Every wiki page starts with YAML frontmatter (see below)
- Use `[[wikilinks]]` to link between pages (minimum 2 outbound links per page)
- When updating a page, always bump the `updated` date
- Every new page must be added to `index.md` under the correct section
- Every action must be appended to `log.md`
- **Provenance markers:** On pages that synthesize 3+ sources, append `^[raw/articles/source-file.md]`
  at the end of paragraphs whose claims come from a specific source.

## Frontmatter
```yaml
---
title: Page Title
created: 2026-09-07
updated: 2026-09-07
type: entity | concept | comparison | query | summary
tags: [from taxonomy below]
sources: [raw/articles/source-name.md]
# Optional quality signals:
confidence: high | medium | low
contested: true
contradictions: [other-page-slug]
---
```

## Tag Taxonomy
- **Hardware:** cpu, accelerator, amx, cpu-native
- **Models:** model, architecture, moe, transformer, linear-attention
- **Training:** training, pretrain, sft, distillation, sampled-softmax, grpo, score-centering, off-policy, correction
- **Data:** data, dataset, curation, synthetic-data, bounded-pretraining
- **Capabilities:** reasoning, emergent-behavior, qa, induction, elicitation
- **Performance:** throughput, roofline, l2-resident
- **Research:** tiny-models, scaling-laws, cpu-training, bounded-pretrain
- **Meta:** comparison, benchmark, eval

## Page Thresholds
- Create a page when an entity/concept appears in 2+ sources OR is central to one source
- Add to existing page when a source mentions something already covered
- Don't create a page for passing mentions or minor details
- Split a page when it exceeds ~200 lines
- Archive a page when its content is fully superseded

## Entity Pages
One page per notable entity (people, models, repos, orgs).

## Concept Pages
One page per concept or topic (architectural patterns, techniques, phenomena).

## Comparison Pages
Side-by-side analyses of related work.

## Update Policy
When new information conflicts with existing content:
1. Check the dates — newer sources generally supersede older ones
2. If genuinely contradictory, note both positions with dates and sources
3. Mark the contradiction in frontmatter
4. Flag for user review
