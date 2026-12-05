---
---
title: Nemotron SFT Datasets
created: 2026-11-23
updated: 2026-11-23
type: concept
tags: [data, dataset, sft, synthetic-data, nvidia]
sources: [archive/chunk-026.md]
confidence: high
state: draft
---

# Nemotron SFT Datasets

## Overview

NVIDIA Nemotron SFT datasets for supervised fine-tuning. Used after pretraining to teach the model reasoning patterns in math and code.

## Available Datasets

| Dataset | HuggingFace ID | Format | Columns |
|---------|---------------|--------|---------|
| **SFT Math** | `nvidia/Nemotron-SFT-Math-v4` | Conversations | `messages` (full conversation with reasoning) |
| **OpenCodeReasoning** | `nvidia/OpenCodeReasoning` | Problem+Solution | `input`, `output` (problem + CoT solution) |

## Usage

```python
from tinylab.data.nemotron_datasets import NemotronSFTDataset

# 70% code, 30% math by default
ds = NemotronSFTDataset(
    tokenizer_type="unicode",
    seq_length=2048,
)

for seq in ds:
    # Train on reasoning traces
    ...
```

## Mix Ratio

- **70% code** (OpenCodeReasoning)
- **30% math** (Nemotron-SFT-Math-v4)

The iterator yields 7 code sequences, then 3 math sequences per cycle.

## Training Flow

1. **Pretrain** on `Nemotron-Pretraining-Specialized-v1.1` (~4.3B tokens)
2. **SFT** on math + code reasoning traces (100M tokens typical)

Reference: `archive/files/scripts/train_nemotron_sft.py` shows the legacy CLI wrapper (superseded by `python -m tinylab.train`).

## Aliases

Recognized dataset names in config:
- `nvidia/Nemotron-SFT-Math-v4`
- `nvidia/Nemotron-SFT-Math`
- `nvidia/OpenCodeReasoning`
- `nvidia/OpenCodeReasoning-v1`
- `nvidia/Nemotron-Math-Proofs-v2`
- `nvidia/Nemotron-Math-Proofs-v3-RL`
- `nvidia/Nemotron-RL-math-OpenMathReasoning`
- `nvidia/Nemotron-RL-math-stack_overflow`
- `nvidia/Nemotron-RL-math-advanced_calculations`
- `nvidia/Nemotron-Math-HumanReasoning`

## Related

- [[nemotron-datasets]] — Overview of the full Nemotron dataset family
- [[data-curation-as-distillation]] — Why SFT on synthetic reasoning data matters
