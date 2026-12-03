# Dataset Token Counts

All counts are for the **composition-optimized-smoketest** YAML pipeline (`experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml`), tokenizer: **unicode** (256-byte vocab).

## How counts are computed

The unicode tokenizer counts **1 byte = 1 token**. Each dataset's total tokens = `num_rows x avg_bytes_per_row`.

**Important**: `dataset.num_samples=8192` is a hardcoded default in `TokenizedDataset.__init__` that is **never used for HF datasets**. The dataset streams infinitely. The pipeline consumes `total_tokens` per stage (5M tokens each).

Row counts measured from cached parquet files via PyArrow metadata. Average bytes/sample measured from actual parquet data samples.

## Pretrain datasets (5 configs)

All from `nvidia/Nemotron-Pretraining-Specialized-v1.1`. Average: ~2,860 bytes/sample.

| Dataset config | Rows | Avg bytes/row | Total tokens (unicode) |
|---|---|---|---|
| Formal-Logic | 490,648 | 2,860 | 1.40B |
| Economics | 345,455 | 2,860 | 0.99B |
| Multiple-Choice | 3,529,348 | 2,860 | 10.09B |
| Unconditional-Algorithmic | 181,236 | 2,860 | 0.52B |
| Code-Concepts | 15,225,409 | 2,860 | 43.54B |
| **TOTAL** | **19,772,096** | | **56.55B** |

## SFT datasets

| Dataset | Rows | Avg bytes/row | Total tokens (unicode) | Cache status |
|---|---|---|---|---|
| Nemotron-SFT-Math-v4 | 545,431 | 65,348 | 35.64B | Cached |
| OpenCodeReasoning (split_0) | 735,255 | 1,680 | 1.24B | Cached |
| Nemotron-RL-math-advanced_calculations | 6,000 | 57 | 342K | Cached |
| Nemotron-RL-math-OpenMathReasoning | — | — | — | Not cached |
| Nemotron-RL-math-stack_overflow | — | — | — | Not cached |
| Nemotron-Math-Proofs-v2 | — | — | — | Not cached |
| Nemotron-Math-HumanReasoning | — | — | — | Not cached |

## Local datasets

| Dataset | Source | Rows | Avg bytes/row | Total tokens (unicode) |
|---|---|---|---|---|
| LittleCurriculum-Chat | cached parquet | 564,330 | 571 | 0.32B |
| little_curriculum_math | local parquet (training) | 79,543 | ~128 | ~10M |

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
