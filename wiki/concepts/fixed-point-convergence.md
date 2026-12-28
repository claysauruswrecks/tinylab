---
title: Fixed-Point Convergence
ingested: 2026-09-30
status: concept
state: current
sources: []
type: concept
created: 2026-09-30
updated: 2026-12-04
tags: [looped-transformer, fixed-point, transformer, halting, model]
---
---
# Fixed-Point Convergence

Fixed-point convergence is the halting mechanism for looped transformers. Instead of running a fixed number of iterations, the model detects when its hidden state has stabilized and halts early.

## Key Details

- **Mechanism:** Detects when the hidden state change falls below a threshold (fp_thresh)
- **Training modes:** det, gamma, expon — different gradient strategies for the loop
- **Benefit:** Adaptive compute — simple problems halt early, complex problems run longer
- **Relation to project:** Core to the [FPRM](fprm.md) architecture and [looped transformer](looped-transformer.md) methodology

## Implementation

The FPRM uses adaptive halving via fp_thresh to determine when the loop has converged. This allows:
- Variable compute per sample
- Faster inference on easy problems
- Better resource utilization

## Resources

- Source: [looped-transformer.md](looped-transformer.md)
- Source: [fprm.md](fprm.md)

## See Also

- [[architecture-search-methodology]]
- [[cpu-training-throughput-optimization]]
- [[training-nan-debugging]]
