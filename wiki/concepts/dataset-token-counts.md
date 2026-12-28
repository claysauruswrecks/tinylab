---
title: Dataset Token Counts
created: 2026-12-04
type: reference
tags: []
state: current
sources: []
updated: 2026-12-04
---

# Dataset Token Counts

All counts are for the **composition-optimized-smoketest** YAML pipeline (`experiments/composition-d256-l3-r3-w128-optimized.yaml`), tokenizer: **unicode** (256-byte vocab).

## How counts are computed

The unicode tokenizer counts **1 byte = 1 token**. Counts are **exact** — every row in every cached parquet file was read and all text column bytes were summed.

Script: `scripts/count_dataset_tokens_exact.py`.

**Important**: `dataset.num_samples=8192` is a hardcoded default in `TokenizedDataset.__init__` that is **never used for HF datasets**. The dataset streams infinitely. The pipeline consumes `total_tokens` per stage (driven by `epoch` x dataset total).

## Pretrain datasets (5 configs, active in optimized config)

All from `nvidia/Nemotron-Pretraining-Specialized-v1.1`, 4 sequence lengths (16K/32K/64K/128K).

| Dataset config | Rows | Exact tokens (unicode) |
|---|---|---|
| Formal-Logic | 490,648 | 460M |
| Economics | 345,455 | 338M |
| Multiple-Choice | 3,529,348 | 7.517B |
| Unconditional-Algorithmic | 181,236 | 680M |
| Code-Concepts | 15,225,409 | 27.405B |
| **TOTAL** | **19,772,096** | **36.400B** |

Note: Code-Concepts is 77% of all pretrain rows and 75% of all pretrain tokens.

## SFT datasets (commented out in optimized config, cached on disk)

| Dataset | Rows | Exact tokens (unicode) | Format |
|---|---|---|---|
| Nemotron-SFT-Math-v4 | 545,431 | 19.394B | parquet (12 files) |
| OpenCodeReasoning (split_0) | 567,850 | 1.010B | parquet (30 files) |
| Nemotron-RL-math-advanced-calculations | 6,000 | 2.874M | parquet (1 file) |
| Nemotron-Math-Proofs-v2 | 82,737 | 16.795B | JSONL (17 GB) |
| Nemotron-RL-math-OpenMathReasoning | 112,897 | 57.100M | JSONL |
| Nemotron-RL-math-StackOverflow | 436,337 | 229.453M | JSONL |
| Nemotron-Math-HumanReasoning | 250 | 2.291M | JSONL |
| **SFT TOTAL** | | **21.613B** | |

## Local datasets

| Dataset | Source | Rows | Exact tokens (unicode) |
|---|---|---|---|
| LittleCurriculum-Chat (math.parquet) | cached HF parquet | 564,330 | 44.1M |
| LittleCurriculum-Chat (general_knowledge.parquet) | cached HF parquet | 484,787 | 285.6M |

## Pipeline stage token budget (optimized config)

The optimized config has **20 active stages** (5 pretrain x 4 seq lengths). SFT stages are commented out.

Each stage uses `epoch: 0.025` — meaning 2.5% of the dataset's total tokens.

| Dataset | Total tokens | epoch=0.025 | Sequences (16K) | Sequences (128K) |
|---|---|---|---|---|
| Formal-Logic | 460M | 11.5M | 722 | 90 |
| Economics | 338M | 8.45M | 532 | 66 |
| Multiple-Choice | 7.517B | 187.9M | 11.7M | 1.47M |
| Unconditional-Algorithmic | 680M | 17.0M | 1.07M | 132K |
| Code-Concepts | 27.405B | 685.1M | 42.8M | 5.35M |

## Grand total (all datasets on disk)

| Category | Tokens |
|---|---|
| Pretrain (5 datasets) | 36.400B |
| SFT (7 datasets) | 21.613B |
| Local (2 parquet files) | 329.7M |
| **GRAND TOTAL** | **58.343B** |

Note: The JSONL datasets (Proofs-v2, OpenMathReasoning, StackOverflow, HumanReasoning) count all text content recursively, including nested `responses_create_params.input` conversations.

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
