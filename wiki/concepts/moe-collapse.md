---
title: MoE Collapse
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [moe, training, mode-collapse, stability]
sources: [concepts/routing-statistics.md, concepts/m2r-mode-collapse-analysis.md, raw/articles/outrageously-small-amx-lm-paper.md]
related: [routing-statistics, m2r-mode-collapse-analysis, block-routed-moe, cosmos-moe]
confidence: high
state: current
---

# MoE Collapse

## Overview

MoE (Mixture-of-Experts) collapse is the failure mode where a mixture-of-experts router stops distributing tokens across experts — either concentrating everything on a few experts (expert collapse) or degenerating to a single dominant mode. It is closely related to routing failures and to the broader mode-collapse family. See [[routing-statistics]].

## Expert collapse

Expert collapse happens when the router assigns most or all tokens to a small subset of experts, leaving the rest dead. The loss curve can stay silent while this happens — the model still fits the training data, but the expert capacity is wasted.

**Detection:** the **participation ratio** of expert usage catches expert collapse that the loss curve misses (AMX paper finding). A healthy router spreads tokens; a collapsing router's participation ratio drops toward 1.

## Prevention: normalization choice

Per-channel RMSNorm gains can encourage expert collapse. AMX uses **ScalarRMSNorm** (a single gain instead of per-channel gains) for MoE specifically to prevent expert collapse. Verified against arXiv. See [[m2r-architecture]].

## Routing statistics and collapse

The routing statistic (what the router sees) affects collapse risk. Switching from prefix mean to windowed mean moved flat validation from 4.431 to 4.041 — the single largest improvement in the AMX v1 pipeline. The ablation showed expert *identity* matters enormously (swapping experts costs 0.3887 nats) while expert *placement* costs nothing (0.0000 nats). So collapse is a **selection** failure, not a placement failure. See [[routing-statistics]].

## Relation to mode collapse

MoE collapse is one instance of the wider mode-collapse phenomenon. The geometric view (Du & Tanaka-Ishii 2026) treats mode collapse as the internal trajectory confining to a low-dimensional region of representation space. The M2R mode-collapse analysis attributes collapse to insufficient capacity — the model collapses to the simplest low-loss strategy. See [[m2r-mode-collapse-analysis]] and [[exposure-bias-literature-review]].

## Deriving a collapse detector

```python
def expert_participation_ratio(router_counts, n_experts):
    """Participation ratio of expert usage. ~n_experts = healthy spread;
    ~1 = collapse onto a single expert."""
    p = router_counts / router_counts.sum()          # usage frequency
    return 1.0 / (p.pow(2).sum())                    # inverse Simpson index
```

Monitor this during training; a falling ratio while loss is flat is the early warning that the loss curve cannot show.

## MoE debugging checklist (from AMX)

MoE debugging is where the LLM co-author failed in the AMX work. The load-bearing items: load-balance, expert collapse, router noise, block-size vs sequence-length interaction. See [[outrageously-small-amx-lm-paper]].

## See Also

- [[routing-statistics]] — the router input feature and the prefix-vs-window ablation
- [[m2r-mode-collapse-analysis]] — capacity-driven mode collapse root cause
- [[block-routed-moe]] — block-routed MoE dispatch
- [[cosmos-moe]] — another MoE variant in the wiki