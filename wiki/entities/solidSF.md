---
title: solidSF
created: 2026-10-06
updated: 2026-10-06
type: entity
tags: [company, bayesian, agentic, rsi, low-resource, self-improvement]
sources: [raw/articles/recursive-self-improvement-working-definition.md]
confidence: medium
state: draft
---

# solidSF

## Overview

solidSF is a small-team research group working on Bayesian agentic systems and recursive self-improvement. Their public claims center on a low-resource, deterministic RSI approach that avoids token-level response-stage computation by using Bayesian inference over capability states.

## Key Claims (as of October 2026)

- **Bayesian Recursive Capability Evolution (BRCE):** Frames RSI as Bayesian inference over a latent *self-world state* that tracks capability validity, environmental context, and improvement effectiveness. The posterior supports structured capability routing, retention, and self-modification. Author of record: Yongchao Huang. DOI: [10.20944/preprints202609.2073.v1](https://doi.org/10.20944/preprints202609.2073.v1).
- **Low-resource deployment:** Demonstrated RSI agents running on a Raspberry Pi 5, performing self-directed tool creation and operation. Emphasizes deterministic, non-weight-based logic over weight-space updates.
- **Compute critique:** Argues labs waste substantial electricity, tokens, and resources at the response stage. Their Bayesian RSI is positioned as a more efficient alternative using conjugate counting and program synthesis.
- **Weightless Bayesian agent ("Jesse"):** Dirichlet–multinomial memory, AST synthesis, compiler and test verifiers. The belief that response-stage token generation is the wasted part of the current compute paradigm.

## Relationship to BRCE

solidSF publicly presented BRCE as "our" Bayesian RSI paper in the same week (late September 2026) that Yongchao Huang posted it on Preprints.org. Until the PDF and full author list are verified, the safe position is: BRCE is the formal object solidSF is pointing at, but it is not confirmed as a solidSF-only manuscript. The two share a Bayesian vocabulary and a hostility to token-level waste, but they may not share an author list or implementation.

## Related Pages

- [[bayesian-recursive-capability-evolution|BRCE]] — Bayesian RSI formalism
- [[recursive-self-improvement]] — RSI overview
- [[bayesian-recursive-self-improvement]] — Bayesian RSI methods
- [[bennett-weakness]] — alternative theoretical account: weakness vs. simplicity
