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
- **Hardware:** cpu, accelerator, amx, cpu-native, cpu-training, l3-cache
- **Attention:** architecture, transformer, attention, linear-attention, banded, sliding-window, swa, o-l-w, o-t, vectorized, chunked-scan, learned-pe, looped-transformer, recurrent-depth, recurrent-looped-transformer, sandwich-looping, test-time-compute, token-adaptive-recursion, deeploop, input-reinjection, iterative-supervision, curse-of-depth, fixed-point, latent-token-looping, recursive-reasoning, hierarchical, baseline, hybrid
- **FFN & Normalization:** moe, block-routed-moe, cosmos-moe, bottleneck, ffn, parameter-reduction, qk-norm, spectral-norm, stability, bf16, memory-bandwidth, unigram, vocabulary, logit-bias, loss-optimization, checkpointing, efficiency
- **Training:** training, pretrain, sft, distillation, sampled-softmax, grpo, score-centering, off-policy, correction, tim, drift, gradient-checkpointing, mixed-precision, optimization
- **Data:** data, dataset, curation, synthetic-data, bounded-pretraining, k12, k5, k5-boundary, littlecurriculum, littlelearner, mathcamps, edu-datasets, evaluation, data-curation, science, math, contamination-control, curriculum-design, decontamination, cross-domain, verified, verification
- **Tokenizer:** tokenizer, tokenization, bpe, unicode, character-level, embedding, token, protocol, special-tokens, tokenizer-free-models, h-net, dynamic-chunking, hierarchical-networks, byte-level
- **Reasoning:** reasoning, elicitation, elicitation-methods, answer-conditioned-chain-degradation, think-prune-train, quiet-star, klpo, critic-free, critic-free-rl, mc-kl, recursive-reasoning, puzzle-tasks, halting, token-primitives, elicitation-playbook, elicitation-not-acquisition, deepseek-r1
- **Capabilities:** emergent-behavior, induction, qa, induction-heads, in-context-learning, reasoning
- **Performance:** throughput, roofline, l2-resident, memory
- **Research:** tiny-models, tiny-lm, scaling-laws, cpu-native-training, bounded-pretrain, liquid-ai
- **Meta:** comparison, benchmark, eval, model, person, open-source, safety, adversarial, v1, v2, method, residual-scaling, rl, time-looping, suite, grid, regression, architecture-ablation, experimental-design
- **Physics-inspired architectures:** physics-inspired, spinor-dynamics, llg-equation, model-growth, capacity-expansion, baoab, spinor-memory, ood-detection, adaptive-k-inference
- **Statistical mechanics of attention:** statistical-mechanics, gibbs, hopfield, lyapunov, multipole, unitary-rnn, coarse-graining
- **Thermodynamics of computation:** thermodynamics, landauer, reversible-computing, energy, efficiency, hardware, adiabatic-cmos, thermodynamic-computing
- **Formal verification:** formal-verification, lean4, transparency-logs, trust, computability, ai-assisted-proofs
- **AI mathematics (openai/math):** openai-math, number-theory, bsd-conjecture, synthetic-arithmetic-cohomology, lean-verification, ai-research
- **Memorization vs reasoning:** memorization, reasoning, moe, kf-ac, curvature, engram, unlearning, influence-tracing, moe-sparsity
- **Structure-preserving efficiency:** jepa, platonic-representation-hypothesis, symplectic, hamiltonian, lagrangian, phase-retrieval, optimizer-free, structure-preserving
- **Second-order optimizers:** psgd, kfac, kronecker-factored, preconditioner, natural-gradient, lie-group, moe-training
- **Forward-only training:** noise-benchmark, dust, relay, backward-induction, hadamard-probe, forward-gradients, zeroth-order, backprop-free, credit-assignment, node-perturbation, evolution-strategies, pepita, forward-forward
- **Mechanistic interpretability:** interpretability, mechanistic-interpretability, superposition, polysemanticity, sae, recursive-generalization, monosemanticity, neuron-audit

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
