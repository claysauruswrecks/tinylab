---
title: OpenR1-Math-220k
type: entity
tags:
  - dataset
  - reasoning
  - synthetic-data
  - math
  - verified
  - deepseek-r1
sources:
  - url: https://huggingface.co/datasets/open-r1/OpenR1-Math-220k
    type: huggingface
  - url: https://huggingface.co/blog/open-r1/update-2
    type: blog
    created: 2026-09-30
    type: message
state: draft
created: 2026-09-30
updated: 2026-12-28
tags: [contamination-control, decontamination, cross-domain, verification, deepseek-r1, evaluation, reasoning, benchmark]
---

# OpenR1-Math-220k

A public dataset of 220,000 math problems with 2–4 DeepSeek-R1 reasoning traces per prompt, curated by the OpenR1 team.

## Overview

The closest "it should just work" public training set for reasoning SFT. The released subset retains at least one answer-verified trace per problem using Math Verify, with an LLM judge for cases that rule-based parsing could not handle.

## Composition

- **Size:** 220,000 math problems
- **Traces:** 2–4 DeepSeek-R1 traces per prompt
- **Verification:** Most traces checked by Math Verify; 12% judged by Llama-3.3-70B-Instruct; each problem has at least one trace whose final answer is considered correct
- **Source:** Derived from 400k NuminaMath 1.5 problems; malformed/empty answers were removed, correct generations selected by comparison to reference answers

## Usage Notes

- The main 220k subset is clean enough for controlled experiments.
- The extended configuration includes other sources, including Chinese K–12 material, so it is less clean for an initially controlled experiment.
- Third-party audits have identified benchmark overlap in related reasoning data (NuminaMath lineage). Do not use as evaluation data without decontamination checks.
- Best used as a *secondary transfer/SFT condition*, not as sole proof of reasoning capability.

## See Also

- [[verifiable-reasoning-curriculum]] — curriculum design using this dataset
- open-thoughts-114k — cross-domain reasoning SFT dataset
- [[edu-datasets-comparison]] — comparison of educational reasoning datasets
- [[contamination-control]] — benchmark decontamination protocols
- [[training-methods]] — supervised fine-tuning and CoT methods

<!-- merged from concepts/open-r1-math-220k.md (archived 2026-12-27) -->

## Key Details

- **Size:** 220k problems
- **Traces:** 2–4 verified reasoning traces per problem from DeepSeek-R1
- **Purpose:** Training verifiable reasoning — models learn to produce checkable, step-by-step solutions
- **Relation to project:** Referenced in the [dataset-engineering-lexical-graph](dataset-engineering-lexical-graph.md) concept as a key training resource

## Use in TinyLab

OpenR1-Math-220k is used in the verifiable reasoning curriculum for:
- SFT training on structured reasoning traces
- KLPO/RL reward verification (answer matching + trace validation)
- Evaluation benchmark contamination control

## Resources

- Hugging Face: https://huggingface.co/datasets (search OpenR1-Math-220k)
- Source: [dataset-engineering-lexical-graph.md](../raw/articles/dataset-engineering-lexical-graph.md)
