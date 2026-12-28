---
title: Verifiable Reasoning Curriculum
type: concept
tags:
  - reasoning
  - synthetic-data
  - curriculum-design
  - verification
  - contamination-control
  - evaluation
sources:
  - path: raw/notes/message2-verifiable-reasoning-curriculum-design.md
    created: 2026-09-30
    type: message
state: draft
created: 2026-09-30
updated: 2026-12-28
tags: [evaluation, reasoning, benchmark, verified, science, model, grid, math]
---

# Verifiable Reasoning Curriculum

A structured approach to training neural architectures on verified reasoning tasks, using a combination of self-generated synthetic data and curated public datasets, with strict contamination controls.

## Overview

The core principle is to avoid claiming "reasoning" from a single contaminated benchmark score. Instead, train on controlled, verified reasoning tasks, test on unseen generated tasks, and measure transfer to public benchmarks with documented contamination controls.

## Three-Claim Design

Run three distinct claims rather than one overloaded claim:

| Claim | Training environment | Evaluation | What it establishes |
|---|---|---|---|
| **Algorithmic reasoning** | Fully synthetic, programmatically generated tasks with exact solvers | Fresh held-out generator seeds, lengths, compositions, and rule combinations | True interpolation, length generalization, and compositional extrapolation |
| **Multistep solutions** | Curated, answer-verifiable math CoT | Held-out source families and public math benchmarks scrubbed from training | Natural-language reasoning and solution synthesis |
| **Cross-cognitive transfer** | Same model—no benchmark-specific tuning | BBH, MuSR, ARC/ARC-AGI, selected science/reasoning suites | Generalization beyond its original task distribution |

## Tier 1: Synthetic Curriculum (Build It Yourself)

This is the primary evidence for a from-scratch reasoning claim. Generate all examples deterministically, retain the executable verifier and derivation/program for each one, and never expose evaluation-generator seeds or templates during training.

### Task Families (6–10 recommended)

| Family | Example capability | Verifier |
|---|---|---|
| Arithmetic programs | Parentheses, multi-step integer/rational operations, carry/borrow | Exact rational arithmetic |
| Symbolic algebra | Solve linear systems, substitution, polynomial factoring | SymPy equivalence |
| Formal logic | Boolean evaluation, quantifiers, syllogisms, rule chaining | Executable interpreter / theorem rules |
| Constraint satisfaction | Ordering, assignment, scheduling, logic-grid puzzles | SAT/CP-SAT solver |
| Spatial / object transformations | Coordinate moves, shapes, grid transforms | Programmatic grid solver |
| Shortest path / planning | State transitions, navigation, constrained plans | Graph search / simulator |
| List and stack programs | Dyck language, bracket completion, sorting, pointer-like operations | Reference implementation |
| Causal / counterfactual micro-worlds | Effects under interventions in generated DAGs | Structural causal model simulator |
| Code execution traces | Predict outputs/errors for tiny safe programs | Sandboxed interpreter |

### Data Format

Every training item should persist:

```json
{
  "id": "logic-depth8-seed-043198",
  "family": "boolean_program",
  "difficulty": {
    "reasoning_steps": 8,
    "operators": 12,
    "context_tokens": 196
  },
  "prompt": "Evaluate the expression ...",
  "program": "not (A and (B or ...))",
  "trace": [
    {"operation": "evaluate subexpression 1", "result": false},
    {"operation": "apply negation", "result": true}
  ],
  "final_answer": "True",
  "verifier": {
    "type": "reference_interpreter",
    "version": "sha256:..."
  },
  "split": "train"
}
```

The key distinction: the model is not merely trained to imitate prose chains. It has a latent, mechanically checkable computation target. You can then test whether explicit traces help your architecture, or whether it learns more effectively through hidden-state recurrence, internal compute steps, a latent scratchpad, or another architecture-specific mechanism.

## Tier 2: Public CoT Transfer Sets

### OpenR1-Math-220k

The closest "it should just work" public training set. It has 220k math problems with 2–4 DeepSeek-R1 traces per prompt, and the released subset retains at least one answer-verified trace per problem using Math Verify, with an LLM judge for cases that rule-based parsing could not handle.

Use as a *secondary transfer/SFT condition*, not the sole proof. The main 220k subset is derived from 400k NuminaMath 1.5 problems; malformed/empty answers were removed, and correct generations were selected by comparison to reference answers. The extended configuration includes other sources, including Chinese K–12 material, so it is less clean for an initially controlled experiment.

### OpenThoughts-114k

A second option if you want broader modality coverage—math, science, code, and puzzles—in a relatively compact ready-to-train corpus. Its broader successors grow considerably larger: OpenThoughts3-1.2M is reported as roughly 850k math, 250k code, and 100k science examples, but it does not rely on verification and should be considered a scale condition, not the default gold-standard training corpus.

### Recommendation

- **Primary reproducibility condition:** your own verified synthetic curriculum.
- **Natural-language reasoning condition:** OpenR1-Math-220k `default`/core verified subset.
- **Cross-domain condition:** a carefully deduplicated slice of OpenThoughts-114k, split by source/task family.
- **Do not initially use:** the giant 1M+ datasets. They make it hard to know whether a gain comes from architecture, source overlap, raw task volume, teacher quality, or accidental benchmark leakage.

## CoT Output Format

Train a narrow, regular output contract, rather than letting five sources impose incompatible conventions:

```text
<reasoning>
1. Identify the quantities, constraints, or rule.
2. Perform each checkable transformation.
3. Verify the derived result against the stated conditions.
</reasoning>
<answer>
42
</answer>
```

Keep the final answer separately parsed and deterministically scored. Preserve raw source traces separately, but normalize training examples into a common schema and reject traces that:

- Do not reach the stated answer.
- Contain a correct answer paired with contradictory intermediate work.
- Cite unavailable tools, diagrams, external browsing, or unstated facts.
- Use excessive filler such as repeated "wait"/"let me reconsider" loops.
- Leak benchmark titles, source IDs, or answer-key artifacts.

## Ablations

Run at least four ablations:

1. **Answer-only:** `prompt → answer`.
2. **CoT supervised:** `prompt → reasoning + answer`.
3. **Trace masked / latent-thought:** loss only on final answer, while allowing architecture-specific internal steps.
4. **Verified-process:** reward or filter based on executable intermediate states where possible.

That comparison is much more informative than simply showing that the architecture can emit CoT.

## Evaluation Battery

Use one runner and frozen evaluation manifests. Hugging Face's Lighteval is a reasonable default: it supports many standard tasks, multiple backends, custom tasks, and sample-level results for debugging.

### Core Benchmarks

| Benchmark | Cognitive target | Use it as |
|---|---|---|
| **GSM8K-Platinum** | Grade-school multistep mathematical language reasoning | Familiar diagnostic, not primary evidence |
| **MATH-500** | Advanced symbolic/problem-solving math | External transfer |
| **BBH** | Compositional language reasoning: logic, arithmetic, temporal, causal, navigation, object counting | Main text-only cognitive generalization suite |
| **MuSR** | Long-context, multistep "soft" reasoning in natural language | Main narrative reasoning test |
| **ARC-Challenge** | School-science reasoning | Knowledge-plus-reasoning transfer diagnostic |
| **ARC-AGI-1 / 2** | Few-shot abstraction, induction, and program-like visual reasoning | Separate cognitive-architecture experiment |
| **GPQA Diamond** | Difficult expert scientific reasoning | Stretch diagnostic, not an early primary metric |

### Private Benchmark

Your **private generator-held-out set** should be the headline metric. It is the only benchmark where you can make a strong claim about learning new reasoning procedures without public-data leakage uncertainty.

Freeze it before the final training run:

- Generate it with hidden seeds and unseen template compositions.
- Hold out at least one operation composition per task family.
- Add a depth/OOD axis: train to 8 steps, evaluate at 10, 12, 16, and 24 steps.
- Add a length axis: train on contexts below a fixed threshold, test at 2× and 4×.
- Add vocabulary and surface-form perturbations so the model cannot win by memorizing phrasing.
- Keep verifier source code and secrets versioned—but do not publish evaluation instances or seeds until after model weights/results are frozen.

## Contamination Rules

The public-data setup should have explicit prohibitions:

- Do not train on any evaluation split from GSM8K, MATH, MATH-500, BBH, MuSR, ARC, ARC-AGI, GPQA, or LiveCodeBench.
- Do not use a corpus merely because it labels traces "verified." OpenR1-Math itself is sourced from NuminaMath 1.5, and third-party audits have identified benchmark overlap in related reasoning data.
- Exact-deduplicate prompt and answer; then perform semantic-neighbor filtering against benchmark prompts. A 75% similarity threshold is one published operational choice, but manually inspect borderline cases.
- Deduplicate source *families*, not only strings: problem generators, textbook exercises, competition years, and translated/paraphrased copies can leak even when wording differs.
- Report model selection rules. If you tune hyperparameters or choose checkpoints against a benchmark, it stops being a final test and becomes a dev set.

## Minimal Experiment Plan

1. **Pretrain from scratch** on clean general text/code appropriate to your parameter budget, with fixed tokenizer, compute, tokens, and optimizer across baselines.
2. **Reasoning curriculum:** train each architecture on the same generated, verifier-backed task mixture. Start with short depths, then extend complexity by stage.
3. **CoT transfer:** apply the same token-budgeted fine-tune on OpenR1-Math-220k. Use the same number of examples and tokens for all architectures.
4. **Evaluate** on frozen public and private manifests at fixed decoding: greedy for exact-answer tasks; if using sampling/pass@k, use identical k, temperature, seeds, and total inference-token budget.
5. **Report scaling curves:** accuracy by reasoning depth, input length, compositional novelty, and training tokens—not only a final aggregate number.
6. **Ablate:** standard Transformer baseline, your architecture without its reasoning-specific mechanism, full architecture, and CoT/answer-only/latent-trace supervision.
7. **Release:** generators, verifier hashes, train/dev manifests, decontamination logs, config files, checkpoint-selection rule, and raw per-item predictions.

## See Also
- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]

- training-methods — supervised fine-tuning, CoT, RL methods
- open-r1-math-220k — public CoT transfer dataset
- open-thoughts-114k — cross-domain reasoning SFT dataset
- Benchmark decontamination protocols
- Synthetic data generation principles
- evaluation-battery — evaluation framework and benchmarks
- Lighteval — Hugging Face evaluation framework (used in evaluation)
- architecture-search-methodology — two-tier bench→compose workflow
