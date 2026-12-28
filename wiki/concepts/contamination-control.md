---
title: Contamination Control
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [contamination-control, decontamination, dataset, evaluation]
sources: [entities/open-r1-math-220k.md, entities/open-thoughts-114k.md, concepts/verifiable-reasoning-curriculum.md]
related: [verifiable-reasoning-curriculum, open-r1-math-220k, open-thoughts-114k, dataset-token-counts]
confidence: high
state: current
---

# Contamination Control

## Overview

Contamination control is the set of protocols that keep evaluation benchmarks out of training data. Without it, a model can appear to reason when it is actually recalling benchmark answers, invalidating every downstream claim. This page collects the decontamination practices referenced across the tinylab dataset pages.

## Why it matters here

Reasoning SFT corpora are distilled from frontier models and frequently overlap public benchmarks:

- **OpenR1-Math-220k** is derived from 400k NuminaMath 1.5 problems. Third-party audits have identified benchmark overlap in the NuminaMath lineage. Do **not** use it as evaluation data without decontamination checks. See [[open-r1-math-220k]].
- **OpenThoughts-114k** is a cross-domain reasoning SFT corpus with DeepSeek-R1 traces; the same overlap risk applies. See [[open-thoughts-114k]].

A model trained on these and then evaluated on a math benchmark may be measuring memorization, not reasoning.

## Protocols

1. **Lexical decontamination.** Remove or flag any training document that shares a long n-gram (commonly 13-gram or 8-gram exact match) with a benchmark problem or solution.
2. **Semantic decontamination.** Beyond exact n-grams, filter near-duplicates via embedding similarity, since rephrased benchmark items still leak the answer. Limine-1B-Violetto reports data that is "LLM-verified, lexically and semantically" filtered.
3. **Answer-level checks.** For verifiable-reasoning data, ensure the final answer of a training trace does not match a held-out benchmark answer for a same-difficulty item.
4. **Release hygiene.** The verifiable-reasoning curriculum requires releasing generators, verifier hashes, train/dev manifests, **decontamination logs**, config files, and checkpoint-selection criteria so contamination can be audited after the fact. See [[verifiable-reasoning-curriculum]].

## Deriving a lexical decontaminator

```python
def ngrams(text, n=13):
    toks = text.lower().split()
    return {tuple(toks[i:i+n]) for i in range(len(toks) - n + 1)}

def is_contaminated(doc, benchmark_docs, n=13):
    """True if `doc` shares any n-gram with any benchmark document."""
    bench_grams = set().union(*(ngrams(b, n) for b in benchmark_docs))
    return bool(ngrams(doc, n) & bench_grams)

# Usage: drop contaminated training docs before SFT.
clean = [d for d in train_docs if not is_contaminated(d, benchmark_docs)]
```

Exact n-gram matching is cheap and catches verbatim leaks; pair it with embedding-similarity filtering for paraphrase leaks.

## Relationship to other pages

- [[verifiable-reasoning-curriculum]] — the curriculum that mandates decontamination logs at release.
- [[open-r1-math-220k]] / [[open-thoughts-114k]] — the datasets whose lineage motivates decontamination.
- [[dataset-token-counts]] — token accounting per dataset, the unit over which decontamination is applied.

## See Also

- [[verifiable-reasoning-curriculum]] — curriculum design using decontaminated data
- [[open-r1-math-220k]] — math SFT corpus with NuminaMath-lineage overlap risk
- [[open-thoughts-114k]] — cross-domain reasoning SFT corpus
- [[dataset-token-counts]] — per-dataset token counts