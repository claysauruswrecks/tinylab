---
title: OpenR1-Math-220k
ingested: 2026-09-30
status: entity
state: current
sources: []
---
---
# OpenR1-Math-220k

OpenR1-Math-220k is a dataset of 220,000 math problems with 2–4 DeepSeek-R1 verified traces. It serves as a core training dataset for verifiable reasoning in small models.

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

## See Also

- [[architecture-search-methodology]]
- [[edu-datasets-comparison]]
- [[dataset-token-counts]]
