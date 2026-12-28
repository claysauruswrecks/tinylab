---
title: Attention Architecture Comparison
created: 2026-10-21
updated: 2026-10-21
type: concept
tags: [attention, architecture-comparison, swa, linear-attention, throughput]
sources: []
confidence: medium
state: draft
sources: [raw/research/attention-comparison.md]---
---

# Attention Architecture Comparison

> **Status:** Research in progress
> **Last updated:** 2026-10-21

## Architecture inventory

| Model | Layers | Attention | Params | Val Loss | Train tok/s | Infer tok/s | Throughput Score | Collapse? |
|-------|--------|-----------|--------|----------|-------------|-------------|--------------|-----------|
| **v0 (AMX)** | 6 | lin, swa, swa, lin, swa, lin | 7.5M | **3.39** | 148 | 28.3 | **65** | No |
| **v0-allswa** | 6 | 6× swa | 14.9M | 2.77 | 148 | 35.6 | **73** | No |
| **Codi 3L** | 3+3 | 6× swa (enc+dec) | 11.6M | 4.59 | 150 | 22.5 | **58** | Yes |
| **Codi 6L** | 6+6 | 12× swa (enc+dec) | 14.9M | 4.76 | 150 | 18.7 | **53** | Yes |
| **Codi base** | 1+1 | 2× swa (enc+dec) | 1.2M | 0.5 | 150 | 45.0 | **82** | Yes |
| **codi 1l w64** | 1 | 1× swa | ~1.2M | ~1.4 | **638,735** | 355 | **N/A** | No |
| **simcot 1l w64** | 1 | 1× swa | ~1.1M | ~1.5 | **534,278** | 344 | **N/A** | No |
| **v2 d128 1l** | 1 | all-lin | ~0.3M | ~10.0 | **108,285** | 38 | **N/A** | No |
| **SSD (chunkwise)** | 1 | SSD (C=64, N=64) | ~0.5M | — | — | — | **N/A** | No |

## Throughput composite score

The throughput composite score is computed in `tinylab/train/loop.py` at validation time:

```python
_five_axis = (train_tok_s * infer_tok_s) ** 0.5
```

It is the geometric mean of training throughput and inference throughput. This metric captures the Pareto front of intelligence per dollar.

**Naming note:** The variable is named `_five_axis` but only uses 2 axes (train_tok_s, infer_tok_s). The function logs many other metrics to W&B (val_loss, l3_mb, efficiency_ratio, icl_accuracy, alpha), but only these 2 feed into this score. Do not assume "Pareto" means 5 separate axes — it is a 2-axis throughput composite.

- **High throughput score + low val loss** = best Pareto performance (smart and fast)
- **High throughput score + high val loss** = fast but not smart enough
- **Low throughput score + low val loss** = smart but too slow
- **Low throughput score + high val loss** = useless

## Pareto analysis

| Model | Throughput Score | Val Loss | Pareto position |
|-------|------------------|----------|-----------------|
| **v0-allswa** | 73 | 2.77 | **Dominant** — best intelligence and best throughput for params |
| **v0 (AMX)** | 65 | 3.39 | **Efficient frontier** — near-best throughput at half the params |
| **Codi 3L** | 58 | 4.59 | **Dominated** — worse intelligence AND worse throughput than v0 |
| **Codi 6L** | 53 | 4.76 | **Dominated** — worse intelligence AND worse throughput than Codi 3L |
| **Codi base** | 82 | 0.5 | **Fast but collapsed** — throughput is great but model learned nothing |

## Key findings

### SWA beats Lin for learning capacity

The AMX paper ("Sliding Window Beats Linear Attention") found that SWA provides superior learning capacity. The deployed AMX model uses a **hybrid** approach: alternating SWA and linear attention layers.

SWA layers provide:
- Exact pairwise attention within the window
- Strong position encoding via RoPE
- Selective reinforcement and forgetting

Linear attention layers provide:
- O(T) throughput (no O(T²) backward)
- Long-range accumulation without window limits
- Lower memory footprint

### The hybrid pattern matters

The v0 AMX architecture uses `lin, swa, swa, lin, swa, lin` — not pure alternating. The pattern groups SWA layers together (swa, swa) which may allow the network to build rich representations before linear layers distill them.

3. **Codi is NOT faster than v0 despite being "SWA only"**

| Model | Train tok/s | Infer tok/s |
|-------|-------------|-------------|
| v0 (AMX) | 148 | 28.3 |
| Codi 3L | 150 | 22.5 |
| Codi 6L | 150 | 18.7 |

Codi trains at ~150 tok/s — essentially the same as v0. Despite being "SWA only," it gains no throughput advantage because the encoder-decoder structure has no speed benefit over v0's single-stack design. Do not assume SWA-only = faster throughput — model structure (encoder-decoder bottleneck) dominates throughput, not attention type.

> **Note:** The numbers above are from early, pre-`torch.compile` runs. After adding `torch.compile` to all models, the fastest architectures are: codi 1l w64 at 638,735 tok/s, simcot 1l w64 at 534,278 tok/s, and lotus 1l w64 at 443,813 tok/s. See [[m2r-train-all-empirical-results]] for the full sweep of 222 runs.

Codi uses only SWA layers (encoder + decoder), yet collapses at val_loss ~4.5-4.8. The difference:

1. **Encoder-decoder structure:** Codi has separate encoder and decoder blocks, doubling the parameter count without doubling learning capacity. The encoder compresses the input to a single hidden state, then the decoder autoregressively generates latents. This is a bottleneck architecture.

2. **Latent token chain:** Codi generates `latent_tokens` latent states, each with a discovery head. The discovery loss (weighted by `discovery_lambda`) competes with the latent loss. This multi-objective setup may destabilize training.

3. **No linear attention:** Unlike v0, Codi has no linear attention layers to provide long-range accumulation. All computation is confined to the sliding window.

4. **Parameter count ≠ learning capacity:** Codi 6L has 14.9M params vs v0's 7.5M, but worse validation loss. The bottleneck (encode → single state → decode) limits effective capacity.

## Performance vs efficiency tradeoff

### Training throughput (tokens/sec)

| Model | Hardware | Throughput |
|-------|----------|-----------|
| **v0 (AMX)** | Apple M-series | ~148 tok/s (measured) |
| **v2 (all-lin)** | Apple M-series | 108,285 tok/s (measured, d128 1l seq512) |
| **Codi** | Apple M-series | ~150 tok/s (measured) |
| **codi 1l w64** | Apple M-series | 638,735 tok/s (measured, torch.compile) |
| **simcot 1l w64** | Apple M-series | 534,278 tok/s (measured, torch.compile) |

### Inference efficiency

- **SWA:** O(T × window) per layer. Memory-bound at large T. Good for moderate context windows.
- **Linear:** O(T) per layer. Compute-bound. Scales to very long contexts.
- **Hybrid:** Tradeoff between the two. SWA layers dominate learning, Lin layers dominate throughput.

## Recommendations

### For intelligence per dollar (compute + memory + latency):

1. **v0 (AMX hybrid) is the Pareto frontier.** Best validation loss (3.39) at 7.5M params. The hybrid pattern gives strong learning with reasonable throughput.

2. **All-SWA (v0-allswa) is over-parameterized.** 6 SWA layers at d_model=256 gives 14.9M params but only marginally better loss (2.77 vs 3.39). The extra params don't pay off.

3. **All-LIN (v2) is fast but weak.** Linear attention alone peaks at ~108k tok/s (d128 1l seq512) but degrades to 25k at 12 layers. Inference peaks at only 53 tok/s — slower than codi (355 tok/s) and simcot (344 tok/s). The O(T) attention math is offset by the sequential prefix-scan kernel and MLP-dominated FLOPs. Converges slower and reaches higher loss (~10.0). See [[m2r-train-all-empirical-results]] for full data.

4. **Codi is a dead end.** The encoder-decoder bottleneck with latent token chains doesn't transfer learning capacity to the target task. The collapse is structural, not hyperparameter-related.

5. **SSD (chunkwise) is a strong candidate for long-context.** SSD combines intra-chunk softmax attention with inter-chunk SSM state passing, giving O(T·(C·d + N²)) scaling. At T=16384 B=1, SSD (62ms) matches SWA (68ms) and outperforms LoGo pooled (87ms). It can replace the pooled global branch in LoGo attention for better recall with similar throughput. See [[ssd-chunkwise-attention]] for benchmarks and details.

### Experiment priorities:

1. **Depth sweep for v0:** How many layers does v0 need to reach convergence? (3L vs 6L already tested — 3L nearly matches 6L)
2. **SWA-only v0:** What if we use all-SWA layers with v0's architecture (no encoder-decoder)? Already tested as v0-allswa.
3. **Hybrid depth sweep:** 3 SWA + N Lin layers at different ratios. Does adding Lin layers hurt or help?
4. **Codi fix:** Can we fix Codi's collapse by adding a Lin head or removing the discovery loss?

## References

- [Sliding Window Beats Linear Attention](../raw/articles/sliding-window-beats-linear-attention.md)
- [Linear Attention](linear-attention.md)
- [Sliding Window Attention](sliding-window-attention.md)
- [Banded SWA](banded-swa.md)
- [Linear Attention Block](linear-attention-block.md)
- [M2R Architecture](m2r-architecture.md)
- [M2R Model Variants](m2r-model-variants.md)
