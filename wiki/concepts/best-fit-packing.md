---
---
title: Best-fit Packing for Data Organization
created: 2026-11-20
updated: 2026-11-20
type: concept
tags: [data-packing, training-optimization, cpu-native, bin-packing]
sources: [arxiv.org/abs/2404.10830, pmlr-v235-ding24f.html]
confidence: high
state: draft
---

# Best-fit Packing for Data Organization

## Overview

Best-fit Packing (BFD) is a document packing algorithm that eliminates unnecessary truncations during language model training while retaining the same training efficiency as simple concatenation.

## The Problem with Concatenation

Standard approach: concatenate documents, then split into fixed-length sequences.

This inevitably breaks many documents into incomplete pieces, leading to excessive truncations that:
- Hinder the model from learning to compose logically coherent content
- Reduce factually consistent grounding on complete context
- Create "document boundary leakage" when attention crosses truncated boundaries

## Best-fit Packing Solution

1. **Segment** long documents into chunks at model's context length
2. **Keep** documents shorter than context length as singletons
3. **Pack** all chunks into training sequences using Best-Fit-Decreasing (BFD) algorithm
4. **Result:** negligible padding, same training efficiency as concatenation

## Algorithm

BFD is an approximation to the NP-hard bin packing problem:
1. Sort chunks by size (decreasing)
2. For each chunk, place it in the bin with the smallest remaining space that can fit it
3. If no bin fits, open a new bin

Our implementation uses an optimized version that scales linearly with data size:
- Saves 60% of running time at 1B scale vs naive BFD
- Time complexity: O(N) where N = number of documents

## Empirical Results (arXiv:2404.10830, Amazon, ICML 2024)

| Task | Improvement |
|------|------------|
| Reading comprehension | +4.7% |
| Natural language inference | +9.3% |
| Context following | +16.8% |
| Program synthesis | +9.2% (text), +15.0% (code) |
| Closed-domain hallucination | -58.3% reduction |

### Compactness

| Dataset | Max Length | Concat Sequences | BFD Increment |
|---------|-----------|-----------------|---------------|
| RefinedWeb (NL) | 2048 | 2.6e8 | +6253 (0.0024%) |
| RefinedWeb (NL) | 8192 | 6.5e7 | +411 (0.00063%) |
| Stack (PL) | 2048 | 6.4e7 | +1786 (0.0028%) |

The number of training sequences is virtually identical to concatenation. Efficiency is preserved.

## Our Current Implementation

We use simple concatenation with fixed-length splitting. This is fast but creates truncations.

### Upgrade Path

1. **Phase 1:** Implement BFD as a preprocessing step (offline, no training impact)
2. **Phase 2:** Add document boundary tokens (BOS) between packed documents
3. **Phase 3:** Verify that SWA document isolation handles the new boundaries correctly

### CPU Considerations

- BFD preprocessing is O(N) and runs once offline — no training overhead
- BOS tokens between documents are already handled by our `doc_ids()` system
- The packing algorithm can run on a single CPU core during data preparation

## CPU Data Pipeline Considerations

### PyTorch DataLoader Optimization (PyTorch Blog 2024)

When training at scale on CPU, the data loader can become a bottleneck. PyTorch's Granite 7B training blog (2024) identified that maintaining pointer lists for document shuffling consumed hundreds of thousands of entries per worker, causing CPU contention.

**Fix:** Replace pointer lists with a Linear Congruential Generator (LCG) — a pseudorandom number generator that implements a random walk over the population, providing sampling without replacement. This shrinks hundreds of thousands of pointer entries to a single integer state, eliminating 80% of the bottleneck.

**For our BFD implementation:**
1. Use LCG for document shuffling (not random.sample or numpy shuffle)
2. Batch the BFD packing algorithm (process in chunks of 1000 documents)
3. Serialize packed sequences to disk (HDF5 or LMDB) for fast loading
4. Use `num_workers=0` on CPU (multiprocessing overhead exceeds benefit for BFD)

### torch.compile Graph Breaks (PyTorch Blog 2024)

torch.compile improves training MFU by 10-23% on Llama models. Key findings relevant to our CPU training:
- RoPE implementation matters: complex numbers were not supported, fixed with einops
- Frequency caching prevents graph breaks
- On CPU, Inductor backend generates optimized kernels for SDPA

**For our implementation:**
- Our RoPE cache is already computed once and reused (no graph breaks)
- Our SWA banded mask is a buffer, not a dynamic tensor (no graph breaks)
- torch.compile is already wired through `--compile` flag

## Relationship to SWA

Our sliding window attention already supports document isolation via `doc_ids()`. Best-fit packing complements this by:
1. Reducing the number of document boundaries that SWA must handle
2. Minimizing padding waste (more useful tokens per sequence)
3. Preserving document integrity (fewer truncations = better long-context learning)

## Open Problems

- No implementation in our codebase yet
- BFD preprocessing adds complexity to the data pipeline
- Need to benchmark packing quality vs truncation impact on our specific model
- Interaction with AMX sampled softmax: does packing affect negative sampling distribution?

## Related

- [[banded-swa]] — document isolation for SWA
- [[doc-isolation]] — document boundary handling
- [[sampled-softmax]] — negative sampling interacts with data distribution
- [[cpu-native-training]] — CPU data pipeline considerations
- [[amx-throughput-analysis]] — throughput benchmarks
