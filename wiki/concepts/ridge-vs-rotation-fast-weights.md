---
type: concept
name: ridge-vs-rotation-fast-weights
created: 2026-12-26
source: tinylab_section14_survival.md §14.2 (V6)
title: Ridge Maps vs Rotations for Fast Weights
updated: 2026-12-26
tags: [regression, math]
---

# Ridge Maps vs Rotations for Fast Weights

## Summary
For fast-weight and cross-model transformations, use ridge regression (least squares) by default and only use rotations when a cheap shear test confirms the map is nearly orthogonal. Stack multiple learned directions with Löwdin's S^(-1/2) orthogonalization, not Gram-Schmidt.

## Results
| Shear in true map | Ridge error | Best rotation error |
|-------------------|-------------|-------------------|
| 0.0 | 0.019 | 0.013 |
| 0.1 | 0.019 | 0.053 |
| 0.2 | 0.019 | 0.106 |
| 0.4 | 0.019 | 0.212 |

Rotation error degrades linearly with shear; ridge error stays constant.

## Orthogonalization Comparison
Stacking 3 overlapping directions (mean cosine 0.71):
- Gram-Schmidt: moves vectors by 0.0, 0.83, 0.87
- Löwdin S^(-1/2): moves each by 0.47–0.58 (even distribution)

## Rating
Grounded (math), plausible (the gain)

## Kill Rule
Gated mix beats neither pure rule by ≥ 0.005 bpb

## Mapping to Known Mechanisms
- Ridge regression / least squares
- Orthogonal Procrustes problem
- Löwdin orthogonalization
- Polar decomposition
