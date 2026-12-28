---
title: Reasoning Architecture Research Plan
type: concept
tags:
  - reasoning
  - experimental-design
  - synthetic-data
  - contamination-control
  - evaluation
  - architecture-ablation
  - curriculum-design
  - decontamination
sources:
  - path: raw/notes/message1-reasoning-architecture-research-plan.md
    created: 2026-09-30
    type: message
state: draft
created: 2026-09-30
updated: 2026-12-28
tags: [optimization, verification, evaluation, reasoning, benchmark, baseline, verified, dataset]
---

# Reasoning Architecture Research Plan

A reproducible from-scratch program for verified reasoning, cognitive-task evaluation, and architecture ablations.

## Overview

This document specifies an implementation and research plan for testing whether a proposed neural architecture can learn reasoning procedures and transfer them to cognitive tasks. The central requirement:

> Do not claim "reasoning" from one contaminated public benchmark score. Train on controlled, verified reasoning tasks, test on unseen generated tasks, then measure transfer on public benchmarks with documented contamination controls.

## Three Independent Forms of Evidence

1. The model must learn **mechanically verifiable reasoning procedures** from scratch.
2. The model must generalize to new compositions, deeper chains, longer contexts, and changed surface forms.
3. The model must transfer to public reasoning and cognitive benchmarks that were excluded from training.

The primary result should be a private, generator-based evaluation suite with hidden seeds, held-out templates, held-out compositions, held-out depths, and exact verifiers. Public benchmarks should support the result, not substitute for it.

## Research Question

The primary question:

> Given equal parameter count, training tokens, compute budget, optimizer, tokenizer, and data, does the proposed architecture learn verifiable multi-step reasoning more efficiently or generalize better than a strong baseline architecture?

The research program must separate four possible explanations for improved benchmark scores:

| Possible explanation | How to isolate it |
|---|---|
| More parameters or FLOPs | Match parameter count and report train/inference FLOPs |
| Better data or more training tokens | Use the exact same data manifests and token budgets |
| Better optimization | Use matched optimizer, schedule, batch, precision, clipping, and initialization where possible |
| Actual reasoning/generalization improvement | Use hidden generator-held-out tests and structured OOD splits |

The first strong claim should be narrow:

> The architecture improves accuracy and length/composition generalization on unseen, mechanically verifiable reasoning tasks under matched compute and data.

## Project Principles

### Verification before volume

A smaller dataset with exact answers, executable programs, unit tests, symbolic equivalence, or solver checks is more useful than a large dataset with attractive but unreliable prose traces.

### Separate task generation from evaluation

The final evaluation tasks must not be sampled from the same generator configurations, templates, rule compositions, or seed pools used in training. A random row split is insufficient.

### Preserve every transformation

Every output dataset row must retain lineage: original source dataset and revision, original item ID, license metadata, source URL or repository path, cleaning decisions, deduplication cluster ID, verification status, split assignment reason, generator family and seed for synthetic data, prompt hash and normalized prompt hash, final serialized training record hash.

### Freeze evaluation before final training

The private benchmark suite must be generated and hashed before the final model run begins. The final private test set must not be inspected manually beyond aggregate score reporting until the experimental configuration is frozen.

### Report failure clearly

If the architecture improves in-distribution accuracy but fails depth generalization, report that result directly. A clean negative result is much more valuable than an inflated benchmark claim.

## Experimental Conditions

| ID | Condition | Purpose |
|---|---|---|
| B0 | Standard Transformer baseline | Main reference architecture |
| B1 | Proposed architecture with reasoning-specific mechanism disabled | Tests whether gains come from general implementation differences |
| P0 | Full proposed architecture | Main experimental model |
| D0 | Answer-only supervised training | Measures direct-answer learning |
| D1 | Explicit CoT supervised training | Measures benefit of visible reasoning traces |
| D2 | Latent/internal reasoning training | Measures benefit of architecture-specific internal computation |
| D3 | Verified-process training | Uses step-level executable validity when possible |
| C0 | Same architecture, shuffled or corrupted traces | Tests whether trace semantics matter |
| C1 | Same architecture, matched random compute steps | Tests whether gains are due to extra compute rather than structured reasoning |

The minimum paper-quality comparison:

- Transformer + Answer-only
- Transformer + CoT
- Proposed architecture + Answer-only
- Proposed architecture + CoT or internal reasoning

A stronger result includes matched inference-time compute.

## Synthetic Verified Reasoning Curriculum

The curriculum is the core of the project. It should be built from deterministic task generators with reference solvers. Each generator must expose independent controls for reasoning depth, number of entities, number of operations or constraints, context length, number of distractors, surface wording, rule order, symbol/vocabulary mapping, compositional structure, answer type, and difficulty level.

### Task Families

| Family | Core ability | Recommended training distribution | Exact verifier |
|---|---|---|---|
| Arithmetic programs | Multi-step numerical operations and precedence | Integers, rationals, parentheses, units | Python rational arithmetic |
| Symbolic algebra | Variable isolation, substitution, simplification | Linear equations first, then systems and polynomials | SymPy equivalence |
| Boolean and rule logic | Deduction, implication, negation, chained rules | Horn clauses, truth tables, quantifier-lite rules | Reference interpreter |
| Constraint satisfaction | Search over legal configurations | Ordering, matching, scheduling, logic grids | OR-Tools CP-SAT or brute-force oracle |
| Graph planning | Reachability, shortest path, constrained action plans | Directed graphs, costs, blocked edges, state transitions | Graph search reference solver |
| Data-structure execution | Stack, queue, list, sorting, bracket matching | Stateful micro-programs | Reference Python implementation |
| Grid transformations | Object detection, relation extraction, transformations | Text-rendered grids first, images later | Grid program interpreter |
| Causal micro-worlds | Interventions, counterfactual effects, causal chains | Small structural causal models | SCM simulator |

### Difficulty Ladders

Every task family should use a published difficulty ladder. Do not define difficulty only by token length. A longer prompt with the same local pattern may be easy. Track actual reasoning depth and structural novelty.

Example for Boolean programs:

| Level | Operators | Nesting depth | Variables | Distractors | OOD test |
|---|---:|---:|---:|---:|---|
| L1 | 2 | 1 | 2 | 0 | New variable names |
| L2 | 3 | 2 | 3 | 1 | New parenthesization |
| L3 | 4 | 3 | 4 | 2 | New operator order |
| L4 | 5 | 5 | 6 | 3 | Depth extrapolation |
| L5 | 6 | 8 | 8 | 5 | New compositions |
| L6 | 8 | 12 | 12 | 8 | Long-context stress |

### Curriculum Schedule

| Stage | Training content | Purpose |
|---|---|---|
| Stage A | Short exact tasks, depth 1–3 | Learn basic operations and output format |
| Stage B | Mixed families, depth 3–6 | Learn task switching and simple composition |
| Stage C | Mixed families, depth 6–10 | Learn multistep procedures |
| Stage D | New combinations and paraphrases | Learn structural abstraction |
| Stage E | Long-context and depth extrapolation | Stress generalization |
| Stage F | Natural-language CoT transfer | Map internal reasoning to human problems |
| Stage G | Optional RL / verifier feedback | Improve on tasks with executable rewards |

## Data Sources

### Primary: Private synthetic verified data

Recommended initial corpus size:

| Scale | Examples | Approximate purpose |
|---|---:|---|
| Smoke test | 50,000–200,000 | Verify generators, training loop, metrics, and output parsing |
| Architecture iteration | 1M–5M | Compare variants across seeds |
| Strong final controlled run | 10M–50M+ | Test scaling curves and stable generalization |
| Large model extension | 50M+ | Only after small model results are already meaningful |

### Natural-language CoT source: OpenR1-Math-220k

Use for a compact verified-math transfer condition. Implementation rules:

- Pin a dataset revision.
- Save the original dataset card and revision hash.
- Use only a documented subset.
- Remove records that fail local parsing.
- Re-run final-answer checks locally.
- Preserve original and normalized solutions separately.
- Screen against all evaluation data before training.
- Do not assume a correct final answer means each intermediate reasoning statement is valid.

### Cross-domain source: OpenThoughts-114k

Use only after the math-transfer pipeline is working. Treat each domain as a separate mixture component. Do not allow math to dominate the experiment merely because it has more rows.

### Large-scale condition: OpenThoughts3-1.2M

Do not use in the first architecture paper-quality experiment. Its traces were generated using QwQ-32B and this release does not rely on verification. Use only for a separate scale experiment.

### Prohibited training data

Do not train on the final evaluation split of any benchmark used for reporting: GSM8K, GSM8K-Platinum, MATH, MATH-500, BBH, MuSR, ARC-Challenge, ARC-AGI-1 or ARC-AGI-2, GPQA, GPQA Diamond, LiveCodeBench, AIME, AMC, Olympiad, or competition datasets that overlap with your chosen final evaluation protocol.

## CoT Output Format

Use a narrow, regular output contract:

```text
<problem>
{prompt}
</problem>
<reasoning>
{short structured reasoning}
</reasoning>
<answer>
{final_answer}
</answer>
```

For answer-only training, omit the reasoning block. For models with a private/internal reasoning channel, use `<scratchpad>` instead of `<reasoning>`.

### Trace Quality Filters

| Filter | Action |
|---|---|
| Empty reasoning trace | Drop for CoT condition; may retain for answer-only |
| Final answer cannot be parsed | Drop |
| Final answer fails verifier | Drop |
| Trace contradicts final answer | Drop |
| Trace includes unavailable tool calls | Drop or mark tool-required |
| Trace has source labels or benchmark names | Drop |
| Trace exceeds context budget | Truncate if coherent; otherwise drop |
| Trace is repetitive or degenerate | Drop |
| Trace contains role/chat-template artifacts | Normalize or drop |
| Prompt requires image/table absent from text | Drop from text-only training |

## Decontamination Policy

Contamination control is mandatory. Research has repeatedly found that public reasoning datasets and popular benchmarks can overlap.

### Required checks

For every candidate training record, compare against all evaluation prompts using:

1. Exact normalized string match
2. Numeric-normalized match
3. LaTeX-normalized match
4. Character n-gram similarity
5. Token n-gram similarity
6. Embedding similarity
7. Source-family overlap
8. Manual review of top nearest neighbors

### Conservative removal rule

Remove a training item if any of the following apply:

- Exact prompt match
- Exact problem structure with only renamed entities
- Same source question or known translation
- Same competition problem/year/source as final evaluation
- High embedding similarity confirmed by manual inspection
- Same synthetic generator template family as a held-out test family
- The row explicitly contains benchmark labels, solution keys, or test-set identifiers

When uncertain, remove the training record. Data volume is cheap. A defensible result is not.

### Source-family holdout

Hold out entire sources or generator templates, not random samples. Train on one set of algebra templates and test on unseen equation structures. Train on some logic-grid templates and test on new constraint compositions.

## Private Benchmark Suite

The private suite is the headline result. Create three non-overlapping partitions:

| Partition | Role | Access policy |
|---|---|---|
| Private development | Architecture iteration and checkpoint selection | Available to researchers and CI |
| Private validation | Hyperparameter selection and early stopping | Limited access; no manual item inspection |
| Private final test | Final reporting only | Sealed until configuration freeze |

### Required evaluation axes

| Axis | Example |
|---|---|
| In-distribution accuracy | Same depth and templates as training, new seeds |
| Surface-form robustness | New variable names, paraphrases, order changes |
| Composition generalization | New combinations of known atomic rules |
| Depth extrapolation | Train through depth 8; test depth 10, 12, 16, 24 |
| Length extrapolation | Train contexts under 512 tokens; test 1,024 and 2,048+ |
| Distractor robustness | Add irrelevant facts or rules |
| Answer-format robustness | Equivalent answer forms and varied units |
| Cross-family transfer | Train on some procedural families, test related unseen family |

## Public Evaluation Suite

Use one runner and frozen evaluation manifests. Lighteval is a reasonable default.

| Benchmark | Cognitive target | Use it as |
|---|---|---|
| **GSM8K-Platinum** | Grade-school multistep mathematical language reasoning | Familiar diagnostic, not primary evidence |
| **MATH-500** | Advanced symbolic/problem-solving math | External transfer |
| **BBH** | Compositional language reasoning: logic, arithmetic, temporal, causal, navigation, object counting | Main text-only cognitive generalization suite |
| **MuSR** | Long-context, multistep "soft" reasoning in natural language | Main narrative reasoning test |
| **ARC-Challenge** | School-science reasoning | Knowledge-plus-reasoning transfer diagnostic |
| **ARC-AGI-1 / 2** | Few-shot abstraction, induction, and program-like visual reasoning | Separate cognitive-architecture experiment |
| **GPQA Diamond** | Difficult expert scientific reasoning | Stretch diagnostic, not an early primary metric |

### BBH

BIG-Bench Hard contains 23 difficult BIG-Bench tasks. Report macro average across all 23 tasks, per-task accuracy, direct-answer condition, and fixed CoT prompting condition.

### MuSR

Measures multi-step soft reasoning from free-text narratives. Contains three subdomains: murder mysteries (250), object placement (256), and team allocation (250).

### ARC-Challenge

Multiple-choice science reasoning benchmark (grades 3–9). Do not describe it as pure reasoning — it measures both knowledge and reasoning.

### GSM8K-Platinum

Revised benchmark intended to address known issues in the original GSM8K. Use as an accessible math-reasoning diagnostic, not as the main proof of cognitive ability.

### MATH-500

Advanced math transfer benchmark. Requires strong contamination screening and symbolic equivalence where available.

### ARC-AGI

A separate study — not a normal language benchmark. Measures few-shot induction and grid-transformation generalization. ARC-AGI-2 has 1,000 public training tasks and 120 public evaluation tasks.

### GPQA Diamond

198 expert-validated biology, physics, and chemistry questions. A late-stage stretch evaluation — a small from-scratch model should not be expected to score strongly without substantial domain pretraining.

## Training Objectives

Compare several objectives:

1. **Answer-only:** `prompt → answer`
2. **CoT supervised:** `prompt → reasoning + answer`
3. **Final-answer-weighted CoT:** Higher loss weight on final answer tokens than on reasoning tokens
4. **Process-supervised:** Train to predict chosen rule, state after rule application, constraint reduction, partial assignment, next action, verified final answer
5. **Verifier reward:** Use only after supervised learning is stable; deterministic verifier for final answer

## Evaluation Framework

Use Lighteval as the initial evaluation framework. Every run must write per-sample predictions with run_id, benchmark, task, sample_id, prompt_hash, model_output, parsed_answer, reference_answer, is_correct, generation parameters, token_counts, latency_ms, and error fields.

## Fair Inference Protocol

Reasoning models are unusually sensitive to inference settings. A model with a long visible scratchpad can consume more output tokens and compute than a direct-answer baseline.

### Primary protocol

Use deterministic decoding: temperature 0.0, top_p 1.0, do_sample false, max_new_tokens fixed_per_task, stop_sequences including `</answer>`.

### Fixed-output budget

For every task family, set a fixed maximum output token budget shared by all compared models:

| Benchmark type | Primary output budget |
|---|---:|
| Short synthetic tasks | 256 tokens |
| Long synthetic tasks | 1,024 tokens |
| GSM8K-Platinum | 1,024 tokens |
| BBH | 1,024 tokens |
| MuSR | 1,024 tokens |
| MATH-500 | 2,048 tokens |
| ARC-AGI | Benchmark-specific compute budget |

## Model Training Protocol

### Recommended model scales

| Scale | Approximate parameters | Use |
|---|---:|---|
| Tiny | 10M–100M | Debugging, generator validation, rapid architecture iteration |
| Small | 100M–1B | First meaningful reasoning curves and many-seed studies |
| Medium | 1B–7B | Stronger transfer tests and public benchmark evaluation |
| Large | 7B+ | Only after clean small/medium evidence exists |

### Control variables

Keep constant unless explicitly tested: tokenizer, vocabulary, sequence_length, parameter_count, train_tokens, optimizer, learning_rate_schedule, global_batch_tokens, precision, weight_decay, gradient_clipping, dropout, data_order_seed, initialization_seed_set, checkpoint_frequency, evaluation_frequency.

### Multi-seed requirement

Use at least three seeds for any headline architecture comparison. Five seeds is better for small models. Report mean ± standard deviation and preferably confidence intervals or a paired statistical test.

A one-seed architecture result is a pilot, not a conclusion.

## Analysis Plan

### Learning curves

Plot accuracy versus training tokens, training FLOPs, wall-clock time, parameter count, inference compute, reasoning depth, and context length. The key question is not only "who wins at the endpoint?" but "which architecture reaches a target performance first?"

Useful summary measures: Time-to-80%, Tokens-to-80%, FLOPs-to-80%, Area under learning curve.

### Generalization curves

For every synthetic family, plot accuracy against train depth, test depth, depth gap, number of composition operations, number of distractors, sequence length, number of entities, and number of valid solution branches.

### Error taxonomy

Classify errors into: parse failure, arithmetic error, rule application error, state tracking error, premature conclusion, hallucinated fact, contradiction, search failure, overthinking failure, benchmark leakage signal.

### Trace faithfulness

Visible CoT can be post-hoc rather than causally connected to the decision. Test whether modifying a stated intermediate value changes the final answer consistently, whether the model's intermediate state matches the reference solver state, and whether a verifier can replay the trace.

## Implementation Phases

### Phase 0: Research and environment audit

Use `llm-wiki` to verify upstream repositories, dataset licensing, current revisions, Lighteval task registry names, official scorers, symbolic verification packages, secure code-execution sandbox options, existing generator implementations, contamination-audit tools, and known benchmark contamination warnings.

### Phase 1: Repository and reproducibility scaffold

Implement dependency management, configuration loader, deterministic seeding, logging, artifact storage, manifest creation, dataset lineage tracking, unit-test setup, CI smoke tests, and hardware/environment capture.

### Phase 2: Synthetic data generators

Implement at least four initial families: arithmetic programs, boolean/rule logic, constraint satisfaction, and graph planning. Each must have generator, reference solver, trace renderer, verifier, unit tests, train/dev/test split generator, difficulty controls, example visualizer, and schema exporter.

### Phase 3: Baseline model and training loop

Implement standard Transformer baseline, proposed architecture interface, ablated proposed architecture interface, answer-only objective, CoT objective, final-answer-weighted loss, checkpointing, resume support, gradient accumulation, mixed precision, and metric logging.

### Phase 4: Private evaluation runner

Implement exact answer parser, family-specific verifier, per-item result output, depth/length/composition stratification, result tables, error taxonomy stubs, and regression testing.

### Phase 5: Public datasets and decontamination

Implement download scripts with revision pinning, normalization adapters, verification adapters, license metadata preservation, prompt normalization, exact/fuzzy/embedding duplicate checks, manual-review export, removal manifests, and public benchmark manifest lock files.

### Phase 6: Lighteval integration

Implement model adapter for local checkpoints, fixed task configs, prompt templates, deterministic decoding config, sample-level prediction export, benchmark-specific output extraction, and result aggregation.

### Phase 7: First architecture study

Run tiny or small baseline, full proposed architecture, ablated architecture, at least three seeds, synthetic curriculum only, answer-only and CoT conditions, and private final evaluation once configuration is frozen.

### Phase 8: Natural-language transfer study

Add OpenR1-Math-220k verified core subset, optional OpenThoughts-114k mixture, strong decontamination, public evaluation, and same matched-compute architecture comparisons.

## Positive vs. Negative Results

### What counts as a positive result

The architecture has a credible reasoning advantage if it shows:

1. Higher private held-out accuracy at matched training compute
2. Better depth extrapolation than the Transformer baseline
3. Better composition generalization on unseen rule combinations
4. Better performance under surface-form perturbation
5. Lower training-token or FLOP requirement to reach a target accuracy
6. Similar or lower inference compute for the same private-suite accuracy
7. Transfer improvements across several public suites, not only one math benchmark
8. Stability across seeds and model scales
9. Improvements that remain after disabling visible CoT or matching scratchpad length
10. A clean ablation showing the proposed mechanism, not an unrelated implementation difference, causes the improvement

### What does not count as a positive result

- Better score after training on a benchmark or benchmark-adjacent data
- Better score only with much longer outputs or more test-time compute
- Better score only on in-distribution generator templates
- Better score only for one random seed
- Better score after unreported manual prompt changes
- Better score on synthetic data where train and test share templates
- Better score due to answer-format artifacts
- Better CoT style without better verifier pass rate
- Better direct accuracy but worse depth or compositional generalization
- Better performance from more model parameters, larger context, or more training tokens without matched controls

## See Also
- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]

- verifiable-reasoning-curriculum — curriculum design and dataset selection
- open-r1-math-220k — public CoT transfer dataset
- open-thoughts-114k — cross-domain reasoning SFT dataset
- Benchmark decontamination protocols
- Lighteval — Hugging Face evaluation framework (used in Phase 6)
- BBH — BIG-Bench Hard benchmark suite
- MuSR — Multi-step soft reasoning benchmark
- ARC-AGI — Abstraction and Reasoning Corpus
- GSM8K — Grade-school math benchmark
- MATH-500 — Advanced math benchmark
- GPQA — Graduate-level science QA
- Synthetic data generation principles
- architecture-search-methodology — Two-tier bench→compose workflow
- training-methods — Supervised fine-tuning, CoT, RL methods
