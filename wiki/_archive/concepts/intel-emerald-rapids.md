---
title: Intel Emerald Rapids
ingested: 2026-09-30
status: entity
state: current
sources: []
---
---
# Intel Emerald Rapids

Intel Emerald Rapids is a server CPU generation from Intel's Xeon family, built on the Granite Rapids microarchitecture. It appears in the TinyLab corpus in the context of compute infrastructure for training and running small models.

## Key Details

- **Manufacturer:** Intel
- **Generation:** Xeon Emerald Rapids (Granite Rapids microarchitecture)
- **Type:** Server CPU
- **Relevance:** Compute platform for training/running small models, particularly in CPU-native or hybrid training setups

## Compute Context

The TinyLab project tracks compute infrastructure across the spectrum from GPU clusters to CPU-native training. Emerald Rapids represents a high-core-count, memory-bandwidth-rich server platform that can be relevant for:

- **CPU-native training:** Models small enough to train entirely on CPU, as studied in the [cpu-native-training](cpu-native-training.md) concept
- **Data preprocessing:** High-core-count CPUs excel at parallel data pipeline work (tokenization, filtering, augmentation)
- **Inference:** Running tiny models at low latency on CPU-only infrastructure

## Resources

- Source material: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)

## See Also

- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]
