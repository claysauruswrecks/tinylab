# Dataset Token Counts

All counts are for the **composition-optimized-smoketest** YAML pipeline (`experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml`), tokenizer: **unicode** (256-byte vocab), epoch=1.

## How counts are computed

The training loop uses `dataset.num_samples × sequence_length` to estimate total tokens per epoch. Each HF dataset reports `num_samples=8192`. The local `little_curriculum_math` parquet has 79,543 rows.

## Pretrain datasets (5 configs)

All from `nvidia/Nemotron-Pretraining-Specialized-v1.1`, each config has **8,192 samples**.

| Dataset config | Samples | 16K tokens | 32K tokens | 64K tokens | 128K tokens |
|---|---|---|---|---|---|
| Nemotron-Pretraining-Formal-Logic | 8,192 | 134M | 268M | 537M | 1.07B |
| Nemotron-Pretraining-Economics | 8,192 | 134M | 268M | 537M | 1.07B |
| Nemotron-Pretraining-Multiple-Choice | 8,192 | 134M | 268M | 537M | 1.07B |
| Nemotron-Pretraining-Unconditional-Algorithmic | 8,192 | 134M | 268M | 537M | 1.07B |
| Nemotron-Pretraining-Code-Concepts | 8,192 | 134M | 268M | 537M | 1.07B |

## SFT datasets (7 configs)

Each HF dataset has **8,192 samples**. All SFT stages use 128K sequence length.

| Dataset | HF Source | Samples | 128K tokens |
|---|---|---|---|
| nemotron-rl-math-open-math-reasoning | nvidia/Nemotron-RL-math-OpenMathReasoning | 8,192 | 1.07B |
| nemotron-rl-math-stack-overflow | nvidia/Nemotron-RL-math-stack_overflow | 8,192 | 1.07B |
| nemotron-sft-math-v4-opencode | nvidia/OpenCodeReasoning (split_0) | 8,192 | 1.07B |
| nemotron-rl-math-advanced-calculations | nvidia/Nemotron-RL-math-advanced_calculations | 8,192 | 1.07B |
| nemotron-sft-math-v4 | nvidia/Nemotron-SFT-Math-v4 | 8,192 | 1.07B |
| nemotron-math-proofs-v2 | nvidia/Nemotron-Math-Proofs-v2 | 8,192 | 1.07B |
| nemotron-math-human-reasoning | nvidia/Nemotron-Math-HumanReasoning | 8,192 | 1.07B |

## Local datasets

| Dataset | Source | Rows | Raw chars (problem col) | 128K tokens |
|---|---|---|---|---|
| little_curriculum_math | local parquet | 79,543 | 10,160,362 | 10.43B |

## Pipeline stage token budget

Each stage requests **5,242,880 tokens** (5M).

| Stage seq_len | Stage budget | Dataset tokens (epoch=1) | Epochs consumed | % of dataset |
|---|---|---|---|---|
| 16K | 5M | 134M | 0.0391 | 3.91% |
| 32K | 5M | 268M | 0.0195 | 1.95% |
| 64K | 5M | 537M | 0.0098 | 0.98% |
| 128K | 5M | 1.07B | 0.0049 | 0.49% |

## Pipeline summary (27 stages)

The pipeline has **27 stages**: 5 pretrain datasets × 4 sequence lengths (16K/32K/64K/128K) = **20 stages**, plus **7 SFT stages** at 128K.

Total pipeline token budget: 27 × 5M = **135M tokens**.

Each stage uses less than 1% of its dataset, so the pipeline streams through each dataset without completing a full epoch.
