---
---
title: TRM — Tiny Recursive Model
created: 2026-09-22
updated: 2026-09-22
type: concept
tags: [architecture, recursive-reasoning, baseline, puzzle-tasks]
sources: [vendor/fprm/models/README.md]
confidence: high
state: draft
---

# TRM — Tiny Recursive Model

Tiny Recursive Model (SamsungSAILMontreal). A recursive reasoning baseline used alongside FPRM in the Fixed-Point Reasoners paper (https://arxiv.org/abs/2606.18206).

## Variants

| Variant | Latent states | Notes |
|---|---|---|
| `trm` | Multi-layer | Standard TRM baseline |
| `trm_singlez` | 1 latent state | Single latent variant |
| `trm_hier6` | 6 levels | 6-level latent hierarchy |

## Role in FPRM paper

TRM provides the hierarchical baseline against which FPRM (non-hierarchical) is compared. On Sudoku-Extreme, FPRM scales better with compute despite lacking hierarchy.

## See Also

- [[fprm]] — Fixed-Point Reasoning Model
- [[hrm]] — Hierarchical Reasoning Model baseline
- [[fixed-point-looped-transformer]] — the FPRM method
