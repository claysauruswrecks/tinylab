---
title: Ridge Maps for Molecular Steering
created: 2026-12-26
updated: 2026-12-28
type: concept
tags: [multipole, model]
sources: []
---
# Ridge Maps for Molecular Steering

**Status:** hypothesis W1 (concrete limit identified)
**Domain:** Weight-space transformations, Procrustes vs least squares
**Origin:** §14.3 whyarethis, Wahba/Procrustes problem

## Summary

For molecular steering and other weight-space transformations, strict rigid rotations (Procrustes) hit a metric-distortion obstruction when the true map has any shear. Tiny linear ridge maps into 1D/2D subspaces perform better than global rotations.

## Key Claims

- **Procrustes/rotation**: Best *rotation* but has an error floor when the true map has shear
- **Ridge map**: Unconstrained least squares — no rotation constraint, handles shear
- **Löwdin orthogonalisation**: S^(-1/2)·V gives the orthonormal set closest to the original vectors
- Reports 46.6% and 29.7% baseline-subtracted 8-way accuracy on 600 unseen molecules

## Evidence

- **Verified here**: The rotation limit is concrete — once the true map has any shear, a rotation has an error floor that grows linearly with the shear
- **Independent agreement**: §13 C10 and SpinorMind's multipole work both support "rotations for transformations, least squares for facts"
- **Could not assess**: Lean claims about metric-distortion obstruction

## tinylab Relevance

- **Weight-space editing**: Useful for model stitching, weight editing, and transfer learning
- **CompositionModel**: When transferring weights between blocks or models, ridge maps may be more robust than Procrustes rotations
- **J9 (integer SU(2) spinor core)**: Rotations carry position and transformation; least-squares memories carry content

## See Also

- [[tinylab_section14_survival]], [[tinylab_section13_deep_jungle]], [[model-stitching]]
