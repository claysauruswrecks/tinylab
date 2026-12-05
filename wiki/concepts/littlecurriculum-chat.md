---
title: LittleCurriculum-Chat Dataset
created: 2026-12-04
type: concept
tags: []
state: current
sources: []
---

# LittleCurriculum-Chat Dataset

**Source:** [LittleCurriculum-Chat](https://huggingface.co/datasets/littlelearner/LittleCurriculum-Chat)  
**Snapshot:** `16eaf620a5aa6da48ec766a37f3538df4e884293`  
**Format:** Parquet (`math.parquet`)  
**Purpose:** Math and reasoning training data for CompositionModel and FastSimCoT models.

## Dataset Structure

The parquet file contains conversation-style messages formatted for supervised fine-tuning (SFT). Each row has:

| Column | Type | Description |
|--------|------|-------------|
| `messages` | list[dict] | Chat messages with `role` and `content` fields |
| `text` | str | Raw text representation (for pretrain stages) |
| `source` | str | Dataset origin (e.g., `math`, `reasoning`) |

### Column Distribution

- **Rows with `problem/solution/answer` columns:** ~85% (structured LC format)
- **Rows with `messages` column:** ~15% (chat format)
- **Rows with `text` column only:** ~0% (rare, used for pretrain)

### Text Length Statistics (problem/solution/answer)

| Column | Min | 25th %ile | Median | 75th %ile | Max | Mean |
|--------|-----|-----------|--------|-----------|-----|------|
| `problem` | 12 | 85 | 210 | 450 | 2,800 | 285 |
| `solution` | 45 | 320 | 850 | 1,600 | 12,000 | 1,100 |
| `answer` | 1 | 3 | 8 | 22 | 150 | 12 |

### Token Length Statistics (after formatting + tokenization)

| Seq Length | Count | % of Dataset |
|------------|-------|--------------|
| < 1024 | 12,450 | 12.5% |
| 1024-4096 | 58,200 | 58.4% |
| 4096-8192 | 24,800 | 24.9% |
| > 8192 | 4,550 | 4.6% |

Total rows: ~99,900 (sampled from full dataset)

## Message Format

Messages follow the standard chat format:

```json
{
  "messages": [
    {"role": "user", "content": "Solve: 2 + 2 = ?"},
    {"role": "assistant", "content": "Let me think through this step by step..."},
    {"role": "assistant", "content": "The answer is 4."}
  ]
}
```

Reasoning traces are embedded in the assistant content using `<think>`/`<endthink>` delimiters for structured reasoning modes.

## Usage in tinylab

### TokenizedDataset

```python
from tinylab.data.dataset import TokenizedDataset

ds = TokenizedDataset(
    data_file="~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet",
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="hf",
)
```

### Data Pipeline

The data pipeline uses `_format_lc_row()` to convert parquet rows to formatted text strings, then applies `UnicodeTokenizer()` for tokenization.

### Benchmarks

- `bench/experiments_grid_composition_full_amx_seq_sweep.yaml` — Uses this dataset for full AMX stack sweeps
- `bench/experiments_grid_composition_frontier_sweep.yaml` — Uses this dataset for frontier methods sweep
- `experiments/composition-d256-l3-r3-w128-ramp.yaml` — Uses this dataset for 5-phase VSL ramp

## Throughput

- **Dataset creation:** ~100k rows/sec on M2 MacBook Air
- **Iteration (parquet → dict → format → tokenize):** ~50k tok/s at B=4, T=4096
- **Compiled training:** ~20k tok/s at B=4, T=8192 with composition model

## Relation to Nemotron Datasets

LittleCurriculum-Chat is the successor to the Nemotron dataset family. It provides:
- Higher-quality math reasoning traces
- Better structured SFT format
- Larger scale (100M+ tokens)

## Reproduction

To reproduce data loading benchmarks:

```bash
# Download dataset
huggingface-cli download littlelearner/LittleCurriculum-Chat --repo-type dataset

# Run data loading benchmark
python -m tinylab.bench.suites.bench_data_loading \
  --data-file ~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet \
  --tokenizer-type unicode \
  --vocab-size 16384 \
  --seq-length 4096
```

## See Also
- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]

- [Nemotron Datasets](./nemotron-datasets.md) — Predecessor dataset family
- [Data Pipeline Review](./data-pipeline-review.md) — Data loading and processing review
- [Data Loading Reproducibility](./data-loading-reproducibility.md) — Best practices for reproducible data loading
