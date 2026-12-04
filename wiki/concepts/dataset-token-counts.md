# Dataset Token Counts

All counts are for the **composition-optimized-smoketest** YAML pipeline (`experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml`), tokenizer: **unicode** (256-byte vocab).

## How counts are computed

The unicode tokenizer counts **1 byte = 1 token**. Counts are **exact** — every row in every cached parquet file was read and all text column bytes were summed.

Script: `scripts/count_dataset_tokens_exact.py`.

**Important**: `dataset.num_samples=8192` is a hardcoded default in `TokenizedDataset.__init__` that is **never used for HF datasets**. The dataset streams infinitely. The pipeline consumes `total_tokens` per stage (5M tokens each).

## Pretrain datasets (5 configs)

All from `nvidia/Nemotron-Pretraining-Specialized-v1.1`.

| Dataset config | Rows | Exact tokens (unicode) |
|---|---|---|
| Formal-Logic | 490,648 | 460M |
| Economics | 345,455 | 338M |
| Multiple-Choice | 3,529,348 | 7.517B |
| Unconditional-Algorithmic | 181,236 | 680M |
| Code-Concepts | 15,225,409 | 27.405B |
| **TOTAL** | **19,772,096** | **36.400B** |

Note: Code-Concepts is 77% of all pretrain rows and 75% of all pretrain tokens.

## SFT datasets

| Dataset | Rows | Exact tokens (unicode) | Cache status |
|---|---|---|---|
| Nemotron-SFT-Math-v4 | 545,431 | 19.394B | Cached |
| OpenCodeReasoning (split_0) | 567,850 | 1.010B | Cached |
| Nemotron-RL-math-advanced_calculations | 6,000 | 2.874M | Cached |
| Nemotron-RL-math-OpenMathReasoning | — | — | Not cached |
| Nemotron-RL-math-stack_overflow | — | — | Not cached |
| Nemotron-Math-Proofs-v2 | — | — | Not cached |
| Nemotron-Math-HumanReasoning | — | — | Not cached |

## Local datasets

| Dataset | Source | Rows | Exact tokens (unicode) |
|---|---|---|---|
| LittleCurriculum-Chat | cached parquet | 564,330 | 262M |
| little_curriculum_math | local parquet (training) | 79,543 | ~10M |

## Pipeline stage token budget

Each stage requests **5,242,880 tokens** (5M).

| Stage seq_len | Stage budget | Sequences consumed |
|---|---|---|
| 16K | 5M | 322 |
| 32K | 5M | 161 |
| 64K | 5M | 81 |
| 128K | 5M | 40 |

## Pipeline summary (27 stages)

The pipeline has **27 stages**: 5 pretrain datasets x 4 sequence lengths (16K/32K/64K/128K) = **20 stages**, plus **7 SFT stages** at 128K.

Total pipeline token budget: 27 x 5M = **135M tokens**.

Each stage uses **<0.1%** of its dataset. The pipeline streams through each dataset without completing a full epoch.
