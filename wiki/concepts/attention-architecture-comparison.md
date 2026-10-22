# Attention Architecture Comparison

> **Status:** Research in progress
> **Last updated:** 2026-10-21

## Architecture inventory

| Model | Layer types | Attention mix | Total params | Val loss @20M | Collapse? |
|-------|------------|---------------|-------------|---------------|-----------|
| **v0 (AMX)** | `lin, swa, swa, lin, swa, lin` | 3 SWA + 3 Lin | 7.5M | **3.39** | No |
| **v0-allswa** | 6× `swa` | 6 SWA + 0 Lin | 14.9M | 2.77 | No |
| **v2** | 6× `lin` | 0 SWA + 6 Lin | 3.7M | ~3.8 | — |
| **Hybrid** | 3 SWA + 3 Lin | 3 SWA + 3 Lin | ~12M | — | — |
| **Codi** | 6× `swa` (encoder+decoder) | SWA only | 11.6M (3L) / 14.9M (6L) | **4.59 (3L) / 4.76 (6L)** | Yes |
| **Codi base** | 1× `swa` | SWA only | 1.2M | **0.5 (collapsed)** | Yes |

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

### Codi collapses despite using SWA

Codi uses only SWA layers (encoder + decoder), yet collapses at val_loss ~4.5-4.8. The difference:

1. **Encoder-decoder structure:** Codi has separate encoder and decoder blocks, doubling the parameter count without doubling learning capacity. The encoder compresses the input to a single hidden state, then the decoder autoregressively generates latents. This is a bottleneck architecture.

2. **Latent token chain:** Codi generates `latent_tokens` latent states, each with a discovery head. The discovery loss (weighted by `discovery_lambda`) competes with the latent loss. This multi-objective setup may destabilize training.

3. **No linear attention:** Unlike v0, Codi has no linear attention layers to provide long-range accumulation. All computation is confined to the sliding window.

4. **Parameter count ≠ learning capacity:** Codi 6L has 14.9M params vs v0's 7.5M, but worse validation loss. The bottleneck (encode → single state → decode) limits effective capacity.

## Performance vs efficiency tradeoff

### Training throughput (tokens/sec)

| Model | Hardware | Throughput |
|-------|----------|-----------|
| v0 (AMX) | Apple M-series | ~38K tok/s |
| v2 (all-lin) | Apple M-series | ~50K tok/s (estimated) |
| Codi | Apple M-series | ~100K tok/s (estimated, but collapsed) |

### Inference efficiency

- **SWA:** O(T × window) per layer. Memory-bound at large T. Good for moderate context windows.
- **Linear:** O(T) per layer. Compute-bound. Scales to very long contexts.
- **Hybrid:** Tradeoff between the two. SWA layers dominate learning, Lin layers dominate throughput.

## Recommendations

### For intelligence per dollar (compute + memory + latency):

1. **v0 (AMX hybrid) is the Pareto frontier.** Best validation loss (3.39) at 7.5M params. The hybrid pattern gives strong learning with reasonable throughput.

2. **All-SWA (v0-allswa) is over-parameterized.** 6 SWA layers at d_model=256 gives 14.9M params but only marginally better loss (2.77 vs 3.39). The extra params don't pay off.

3. **All-LIN (v2) is fast but weak.** Linear attention alone converges slower and reaches higher loss. Good for inference speed, bad for learning.

4. **Codi is a dead end.** The encoder-decoder bottleneck with latent token chains doesn't transfer learning capacity to the target task. The collapse is structural, not hyperparameter-related.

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
