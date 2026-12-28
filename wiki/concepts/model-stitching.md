---
title: Model Stitching
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [architecture, model, method, optimization]
sources: [concepts/ridge-maps.md, raw/articles/tinylab_section14_survival.md]
related: [ridge-maps, composability-model, hybrid-model, m2r-model-variants]
confidence: medium
state: draft
---

# Model Stitching

## Overview

Model stitching is the practice of combining parts of different models — or bolting a small specialized module onto a frozen backbone — to get a capability the individual pieces lack, without retraining everything. In tinylab it appears in two forms: **weight-space transformations** between models, and **attaching an exact algebra module** to a frozen language model.

## Form 1: weight-space transformations

When transferring weights between blocks or models, the map between representations may contain **shear**, not just rotation. Strict rigid rotations (Procrustes / orthogonal alignment) hit a metric-distortion error floor as soon as the true map has any shear. **Ridge maps** (unconstrained least squares into 1D/2D subspaces) handle shear and outperform global rotations. See [[ridge-maps]].

Key claims from the ridge-maps work:
- Procrustes/rotation: best *rotation*, but an error floor that grows linearly with shear.
- Ridge map: no rotation constraint, handles shear.
- Löwdin orthogonalisation `S^(-1/2)·V` gives the orthonormal set closest to the original vectors.

## Form 2: exact algebra module on a frozen LM

§14 (Survival) hints at bolting a small **exact algebra module** — a cyclic-group accumulator — onto a frozen language model. The LM provides the linguistic context; the exact module guarantees the arithmetic. This is stitching in the sense of "composite of a learned part and a provably-correct part." See [[tinylab_section14_survival]].

## Why it matters for tinylab

- **CompositionModel:** when transferring weights between blocks or models, ridge maps may be more robust than Procrustes rotations.
- **Composability:** stitching is the practical mechanism behind composable architectures — see [[composability-model]] and [[hybrid-model]].
- **J9 (integer SU(2) spinor core):** rotations carry position and transformation; least-squares memories carry content.

## Deriving a ridge-map stitch

```python
import numpy as np

def ridge_stitch(W_src, W_dst, ridge=1e-3):
    """Least-squares map from source to target weight subspace (handles shear).
    W_src: [d_src, k] source features; W_dst: [d_dst, k] target features."""
    X = W_src.T                      # [k, d_src]
    Y = W_dst.T                      # [k, d_dst]
    # solve X @ M ~= Y with ridge regularization
    M = np.linalg.solve(X.T @ X + ridge * np.eye(X.shape[1]), X.T @ Y)
    return M                         # apply: W_target_new = W_src @ M
```

Unlike an orthogonal Procrustes solve (which constrains `M.T @ M = I`), the ridge solve is unconstrained, so it can represent shear.

## Open questions

- When is a ridge map enough vs. when does the map need to be nonlinear?
- How much shear is typical between tinylab blocks at different recursion depths?
- Does stitching interact with the looped-residual scaling in [[looped-residual-scaling]]?

## See Also

- [[ridge-maps]] — the least-squares vs Procrustes weight-space method
- [[tinylab_section14_survival]] — the exact-algebra-module-on-frozen-LM idea
- [[composability-model]] — composable architecture context
- [[hybrid-model]] — combining heterogeneous blocks