---
title: M2R Train-All Results
created: 2026-10-31
updated: 2026-11-01
type: summary
tags: [throughput, grid, architecture-ablation, experimental-design, cpu-native-training, tiny-models]
sources: [raw/articles/wandb-m2r-train-all-1m.md]
confidence: high
state: current
---
---

# M2R Train-All Results

## Project

`claysauruswrecks/tinylab-train-all-1m-20261031_194518`

222 total runs. All 222 completed.

## Summary

The experiment sweeps 28+ model families across multiple hyperparameter configurations, measuring training throughput (tok/s), inference throughput (tok/s), and final loss.

## Top Performers

**Training throughput ≥ 50k tok/s AND inference ≥ 50 tok/s: 52 runs**

### Architecture Rankings by Training Throughput

| Rank | Architecture | Train Tok/s | Infer Tok/s | Loss | Steps |
|------|-------------|------------:|------------:|-----:|------:|
| 1 | codi (1l, w64, lr1e-3) | 638,735 | 354.6 | 1.4382 | 2000 |
| 2 | codi (1l, w64, lr5e-4) | 637,618 | 347.9 | 1.3622 | 2000 |
| 3 | codi (1l, w64, lr1e-4) | 636,662 | 355.1 | 1.3842 | 2000 |
| 4 | simcot (1l, w64, lr5e-4) | 534,278 | 343.6 | 2.0901 | 2000 |
| 5 | simcot (1l, w64, lr1e-4) | 533,621 | 343.2 | 1.5036 | 2000 |
| 6 | simcot (1l, w64, lr1e-3) | 533,467 | 343.7 | 2.5381 | 2000 |
| 7 | codi (1l, w64, lr3e-4) | 471,493 | 257.0 | 1.3546 | 2000 |
| 8 | codi (1l, w128, lr3e-4) | 447,344 | 203.3 | 1.4201 | 2000 |
| 9 | lotus (1l, w64, lr1e-3) | 443,813 | 276.3 | 2.6832 | 2000 |
| 10 | lotus (1l, w64, lr5e-4) | 443,191 | 275.1 | 2.4534 | 2000 |

### Architecture Rankings by Inference Throughput

| Rank | Architecture | Train Tok/s | Infer Tok/s | Loss | Steps |
|------|-------------|------------:|------------:|-----:|------:|
| 1 | codi (1l, w64, lr1e-4) | 636,662 | **355.1** | 1.3842 | 2000 |
| 2 | codi (1l, w64, lr1e-3) | 638,735 | **354.6** | 1.4382 | 2000 |
| 3 | codi (1l, w64, lr5e-4) | 637,618 | **347.9** | 1.3622 | 2000 |
| 4 | simcot (1l, w64, lr1e-3) | 533,467 | **343.7** | 2.5381 | 2000 |
| 5 | simcot (1l, w64, lr5e-4) | 534,278 | **343.6** | 2.0901 | 2000 |
| 6 | simcot (1l, w64, lr1e-4) | 533,621 | **343.2** | 1.5036 | 2000 |
| 7 | lotus (1l, w64, lr1e-3) | 443,813 | **276.3** | 2.6832 | 2000 |
| 8 | lotus (1l, w64, lr5e-4) | 443,191 | **275.1** | 2.4534 | 2000 |
| 9 | lotus (1l, w64, lr1e-4) | 443,002 | **274.4** | 1.6947 | 2000 |
| 10 | codi (1l, w64, lr3e-4) | 471,493 | **257.0** | 1.3546 | 2000 |

## Architecture Type Breakdown

| Model Type | Count | Avg Train Tok/s | Max Train Tok/s | Avg Infer Tok/s | Max Infer Tok/s | Best Loss |
|-----------|------:|----------------:|----------------:|----------------:|----------------:|----------:|
| codi | 11 | 365,423 | 638,735 | 184.4 | 355.1 | 1.3546 |
| simcot | 11 | 312,176 | 534,278 | 181.4 | 343.7 | 1.5036 |
| v0-coconut | 16 | 226,819 | 382,560 | 111.7 | 183.1 | 9.2157 |
| lotus | 11 | 256,462 | 443,813 | 147.3 | 276.3 | 1.6947 |
| composition | 11 | 217,508 | 282,130 | 66.0 | 96.4 | 1.8225 |
| v0-rlt | 7 | 138,996 | 154,775 | 2.0 | 2.2 | 1.5293 |
| hybrid | 17 | 65,982 | 135,764 | 26.8 | 58.4 | 9.0715 |
| v2 | 17 | 60,481 | 108,285 | 25.8 | 53.0 | 9.8809 |
| v1 | 18 | 46,172 | 116,287 | 25.2 | 45.1 | 2.0000 |
| v0-looped-sandwich | 24 | 34,890 | 98,016 | 11.9 | 21.2 | 3.0245 |
| v0-allswa variants | 40 | ~38-109k | 109,324 | ~3-49 | 49.0 | ~2.0-3.8 |
| v0 | 18 | 40,254 | 88,753 | 20.8 | 27.7 | 0.2636 |

## Key Findings

### Fastest Training: CODI
- **codi** architecture dominates throughput. Single-layer codi with w64 window achieves **638k tok/s** training throughput and **355 tok/s** inference — the fastest of any model tested.
- Learning rate has minimal impact on throughput for codi (636k-638k across lr1e-4, lr3e-4, lr5e-4, lr1e-3), but affects loss.
- Best loss among high-throughput models: 1.3546 (codi 1l w64, lr3e-4).
- codi maintains high throughput even at 2-4 layers. 4-layer codi still hits 154k tok/s training.

### Best Inference: CODI + Simcot
- **simcot** is the second-fastest architecture for both training and inference.
- Single-layer simcot with w64 window: 533-534k tok/s train, 343 tok/s inference across all learning rates.
- Inference gap between w64 and w128 windows is smaller for simcot than codi.

### Coconut: Fast but High Loss
- **v0-coconut** variants achieve 280-380k tok/s training but have **~9-10 loss** after only 60 steps.
- These ran fewer steps (60 vs 2000), so loss is not directly comparable.
- Latent token count (2/4/8) has minimal impact on throughput or loss.
- d_model size affects throughput: d128=382k, d192=257k, d256=237k, d512=185k.

### Composition: Moderate Throughput, Low Loss
- model `composition` architecture achieves ~200k tok/s training with very stable loss (~1.8225 across all layer counts).
- Inference is lower (~50-70 tok/s) compared to codi/simcot.
- Layer count has no effect on loss (1l through 12l all = 1.8225).

### Looped Architectures: Slow
- **v0-looped-sandwich** variants are the slowest group, max ~98k tok/s training.
- Highest parameter count variants (12 layers) are among the slowest.
- Loss is consistently ~9.71 across all configurations.

## Notable Configurations

### High-Throughput Single-Layer Models (≥ 200k tok/s training)

| Model | Train Tok/s | Infer Tok/s | Loss | Window |
|-------|------------:|------------:|-----:|-------:|
| codi 1l w64 lr1e-3 | 638,735 | 354.6 | 1.4382 | 64 |
| codi 1l w64 lr5e-4 | 637,618 | 347.9 | 1.3622 | 64 |
| codi 1l w64 lr1e-4 | 636,662 | 355.1 | 1.3842 | 64 |
| simcot 1l w64 lr5e-4 | 534,278 | 343.6 | 2.0901 | 64 |
| simcot 1l w64 lr1e-4 | 533,621 | 343.2 | 1.5036 | 64 |
| simcot 1l w64 lr1e-3 | 533,467 | 343.7 | 2.5381 | 64 |
| codi 1l w64 lr3e-4 | 471,493 | 257.0 | 1.3546 | 64 |
| codi 1l w128 lr3e-4 | 447,344 | 203.3 | 1.4201 | 128 |
| lotus 1l w64 lr1e-3 | 443,813 | 276.3 | 2.6832 | 64 |
| lotus 1l w64 lr5e-4 | 443,191 | 275.1 | 2.4534 | 64 |
| lotus 1l w64 lr1e-4 | 443,002 | 274.4 | 1.6947 | 64 |
| codi 1l w256 lr3e-4 | 423,034 | 128.6 | 1.4047 | 256 |
| simcot 1l w64 lr3e-4 | 401,131 | 245.7 | 1.9663 | 64 |
| simcot 1l w128 lr3e-4 | 393,160 | 212.0 | 2.3773 | 128 |
| v0-coconut d128 s512 | 382,560 | 183.1 | 10.2756 | 512 |
| v0-coconut d128 s1024 | 366,998 | 177.6 | 10.8468 | 1024 |
| simcot 1l w256 lr3e-4 | 363,158 | 115.9 | 2.2290 | 256 |
| lotus 1l w64 lr3e-4 | 330,444 | 199.6 | 1.7299 | 64 |
| lotus 1l w128 lr3e-4 | 328,797 | 170.6 | 2.1046 | 128 |
| lotus 1l w256 lr3e-4 | 312,103 | 108.8 | 1.9320 | 256 |
| v0-coconut d128 s4096 lr3e-4 lat2 | 285,380 | 151.5 | 9.2845 | 4096 |
| v0-coconut d128 s4096 lr3e-4 lat8 | 284,584 | 151.9 | 9.2845 | 4096 |
| v0-coconut d128 s4096 lr1e-3 lat2 | 283,861 | 143.4 | 9.2157 | 4096 |
| v0-coconut d128 s4096 lr1e-4 lat2 | 282,431 | 142.5 | 9.3033 | 4096 |
| composition 1l w64 lr1e-3 | 282,130 | 96.0 | 1.8505 | 64 |
| composition 1l w64 lr5e-4 | 281,843 | 94.9 | 1.9113 | 64 |
| composition 1l w64 lr1e-4 | 281,606 | 96.4 | 1.8443 | 64 |
| v0-coconut d128 s4096 lr3e-4 lat4 | 279,760 | 143.8 | 9.2845 | 4096 |
| codi 2l w64 lr3e-4 | 278,048 | 133.9 | 2.0553 | 64 |
| v0-coconut d128 s4096 lr5e-4 lat2 | 269,354 | 141.5 | 9.2654 | 4096 |
| v0-coconut d192 s4096 lr3e-4 lat2 | 256,927 | 134.9 | 10.5036 | 4096 |
| simcot 2l w64 lr3e-4 | 246,398 | 136.8 | 2.0795 | 64 |
| v0-coconut d256 s4096 lr3e-4 lat2 | 236,697 | 123.2 | 9.6331 | 4096 |
| composition 3l w64 lr3e-4 | 205,488 | 63.4 | 1.8225 | 64 |
| composition 6l w64 lr3e-4 | 202,010 | 62.0 | 1.8225 | 64 |
| composition 1l w64 lr3e-4 | 199,930 | 67.3 | 1.8225 | 64 |
| composition 12l w64 lr3e-4 | 198,305 | 70.3 | 1.8225 | 64 |
| codi 3l w64 lr3e-4 | 197,750 | 97.2 | 1.9705 | 64 |
| composition 4l w64 lr3e-4 | 197,564 | 66.5 | 1.8225 | 64 |
| lotus 2l w64 lr3e-4 | 191,006 | 117.2 | 2.3292 | 64 |
| v0-coconut d512 s4096 lr3e-4 lat2 | 185,191 | 99.1 | 10.2833 | 4096 |
| v0-coconut d128 2l | 177,888 | 74.2 | 10.1901 | 4096 |
| simcot 3l w64 lr3e-4 | 176,133 | 100.6 | 2.5213 | 64 |
| codi 4l w64 lr3e-4 | 154,003 | 74.1 | 1.9441 | 64 |
| lotus 3l w64 lr3e-4 | 136,655 | 73.6 | 2.2206 | 64 |
| simcot 4l w64 lr3e-4 | 136,035 | 73.3 | 3.0121 | 64 |
| v0-coconut d128 3l | 125,330 | 50.1 | 10.1464 | 4096 |
| lotus 4l w64 lr3e-4 | 105,449 | 62.0 | 2.7179 | 64 |
| codi 6l w64 lr3e-4 | 92,766 | 50.0 | 2.3497 | 64 |
| hybrid d192 1l w64 | 84,055 | 58.4 | 9.5102 | 64 |
| simcot 6l w64 lr3e-4 | 79,320 | 54.0 | 2.5678 | 64 |
| v2 d256 1l w64 | 56,298 | 53.0 | 9.9661 | 64 |

### Multi-Layer Models > 100k tok/s Training

| Model | Layers | Train Tok/s | Infer Tok/s | Loss |
|-------|-------:|------------:|------------:|-----:|
| codi 2l w64 | 2 | 278,048 | 133.9 | 2.0553 |
| simcot 2l w64 | 2 | 246,398 | 136.8 | 2.0795 |
| composition 3l w64 | 3 | 205,488 | 63.4 | 1.8225 |
| composition 6l w64 | 6 | 202,010 | 62.0 | 1.8225 |
| composition 1l w64 | 1 | 199,930 | 67.3 | 1.8225 |
| composition 12l w64 | 12 | 198,305 | 70.3 | 1.8225 |
| codi 3l w64 | 3 | 197,750 | 97.2 | 1.9705 |
| composition 4l w64 | 4 | 197,564 | 66.5 | 1.8225 |
| lotus 2l w64 | 2 | 191,006 | 117.2 | 2.3292 |
| simcot 3l w64 | 3 | 176,133 | 100.6 | 2.5213 |
| codi 4l w64 | 4 | 154,003 | 74.1 | 1.9441 |
| lotus 3l w64 | 3 | 136,655 | 73.6 | 2.2206 |
| simcot 4l w64 | 4 | 136,035 | 73.3 | 3.0121 |
| v0-coconut d128 3l | 3 | 125,330 | 50.1 | 10.1464 |
| lotus 4l w64 | 4 | 105,449 | 62.0 | 2.7179 |
| codi 6l w64 | 6 | 92,766 | 50.0 | 2.3497 |

## Context Window Mechanics

### How context is handled in M2R models

The codebase has **two separate mechanisms** that control context window:

1. **`window`** (64, 128, or 256) — the **sliding window attention** parameter. This controls how far back each token can attend. A `window=64` model can only see the previous 64 tokens, regardless of sequence length.
2. **`rope_window`** (optional, integer) — a **RoPE cyclic position extension**. When set, RoPE positions cycle via `pos % rope_window`. This lets the model receive positional embeddings for positions beyond `rope_window` by wrapping them into the same rotation angles.

### Key insight: `rope_window` does NOT extend receptive field

The `rope_window` parameter only affects **positional encoding**, not attention. The actual attention window is still controlled by `window` (via SWA or sliding window cache). So:

- `window=64` + `rope_window=256` = each position attends to 64 tokens back, but positions 0-255 get unique RoPE angles (positions 256+ wrap to angles 0-255)
- `window=64` + `rope_window=None` = positions use their absolute index (0, 1, 2, ..., T-1) with no cycling

### What affects train/infer speed?

**`window` is the dominant factor for speed:**

| Window | Train Throughput (codi 1l) | Infer Throughput | Drop vs w64 |
|--------|---------------------------:|-----------------:|------------:|
| 64     | 638,735 tok/s              | 355 tok/s        | baseline    |
| 128    | 447,344 tok/s              | 203 tok/s        | -30% train  |
| 256    | 423,034 tok/s              | 129 tok/s        | -34% train, -64% infer |

**`seq_len` has minor impact on throughput** (better kernel utilization at larger sizes) but does NOT change the receptive field. With `window=64`, the model sees only 64 tokens back regardless of whether `seq_len=512` or `seq_len=4096`.

### RoPE extension methods in the codebase

The `rope()` function in `tinylab/model/rope.py` supports cyclic position wrapping via `rope_window`:

```python
if rope_window is not None:
    pos = pos % rope_window  # positions cycle: [0,1,...,255,0,1,...,255,...]
```

This is applied in SWA blocks (`swa.py` line 164) and V1 banded SWA (`banded_swa.py` line 81). The same wrapping is applied to both Q and K positions during attention computation.

**Trade-off:** With `rope_window=256`, a model trained on sequences of length 4096 can receive positional embeddings for positions beyond 256 by cycling them back. This means the model can handle longer sequences at inference without retraining, but positions that wrap to the same angle are treated as equivalent by the attention mechanism.

## V2 Model — Pure Linear Attention

The V2 model replaces every layer with `LinearAttentionBlock` — no SWA at all. All attention is O(T) with a recurrent state `S_t = a_t * S_{t-1} + k_t^T * v_t`.

| V2 Config | Layers | Train Tok/s | Infer Tok/s | Loss |
|-----------|-------:|------------:|------------:|-----:|
| d128 1l w64 seq512 | 1 | 108,285 | 38.0 | 10.0234 |
| d128 1l w64 seq1024 | 1 | 102,728 | 31.0 | 10.1308 |
| d192 1l w64 seq4096 | 1 | 66,592 | 47.0 | 10.0382 |
| d256 1l w64 seq4096 | 1 | 56,298 | 53.0 | 9.9661 |
| **d128 3l w64 seq4096** | **3** | **54,262** | **23.0** | **9.9878** |
| d128 4l w64 seq4096 | 4 | 47,403 | 21.0 | 10.0131 |
| d128 6l w64 seq4096 | 6 | 38,994 | 18.0 | 10.0123 |
| d128 12l w64 seq4096 | 12 | 24,980 | 11.0 | 10.0448 |

### V2 key observations

- **Throughput scales inversely with depth**: 1l=108k, 3l=54k, 6l=39k, 12l=25k (roughly 1/layers)
- **Loss is flat across all configs** (~10.0) — the model cannot learn language patterns with pure linear attention
- **Inference degrades with depth**: 1l=38-53 tok/s, 3l=23 tok/s, 12l=11 tok/s
- **V2 is the architectural baseline for context extension**: every layer is already length-agnostic

### V2 as a context extension foundation

V2 proves that pure linear attention can process any sequence length natively. The recurrent state `S_t` is fixed-size and position-agnostic. However, the high loss (~10) shows that linear attention alone is insufficient for language modeling at this scale.

**The hybrid approach** (3 SWA + 3 LinearAttentionBlock) achieves loss ~9.3 at 3 layers — better than V2's ~10 — while retaining the linear attention's O(T) throughput for half the layers.

## Context Extension Strategy for the Pipeline

Using the v0 AMX paper specs (window=256, sequence_length=4096, rope_base=10000.0) and applying the best extension methods:

### Key distinction: context length vs receptive field

- **seq_len (4096)**: sequences the model was trained on. RoPE positions 0-4095.
- **window (64)**: each token attends to window tokens back. This is the **receptive field**.
- **Context extension**: lets the model process sequences longer than 4096 at inference by giving positions beyond 4095 meaningful RoPE angles.

**NTK-Aware does NOT change the receptive field.** It extends the context length the model can handle, but window still limits attention to window tokens back.

### Extension method: NTK-Aware RoPE Scaling

Applied selectively to SWA layers only (linear attention layers are already length-agnostic):

| Model | SWA Layers | Lin Layers | Extension Method | Max Context | Receptive Field |
|-------|-----------:|-----------:|-----------------|-------------:|----------------:|
| codi 1l | 1 (SWA) | 0 | NTK-Aware | 8K | 64 |
| codi 3l | 3 (SWA) | 0 | NTK-Aware | 8K | 64 |
| composition 6l | 6 (SWA) | 0 | NTK-Aware | 8K | 64 |
| composition 12l | 12 (SWA) | 0 | NTK-Aware | 8K | 64 |
| simcot 3l | 3 (SWA) | 0 | NTK-Aware | 8K | 64 |
| v2 3l | 0 | 3 (Lin) | N/A | ∞ | ∞ (no window) |
| v0 1l | 3 (SWA) | 3 (Lin) | NTK-Aware on SWA | 8K | 256 |

### What context extension actually gives you

| Method | Context Length | Receptive Field | Use Case |
|--------|---------------:|----------------:|----------|
| Baseline (seq_len=4096) | 4K | window | Standard training |
| NTK-Aware 2× | 8K | window | Longer documents, 2× |
| YaRN 4× | 16K | window | Very long documents, 4× |
| Increase window to 128 | 4K | 128 | 2× receptive field, -30% throughput |
| Increase window to 256 | 4K | 256 | 4× receptive field, -34% train, -64% infer |

### Upgrade path

1. **Phase 1 — NTK-Aware RoPE on SWA layers:** Extends context length 2× (4K→8K). Receptive field unchanged. Low effort.

2. **Phase 2 — Switch to banded SWA:** +15-20% throughput. Same RoPE compatibility.

3. **Phase 3 — YaRN for 4× context extension:** If 8K context is insufficient, apply YaRN for 4× (4K→16K). Receptive field still unchanged.

4. **Phase 4 — Increase window for longer receptive field:** If you need tokens to see further back, increase window. But this is expensive: w128 = -30% train, w256 = -34% train, -64% infer.

5. **Phase 5 — Hybrid or V2 for 100% linear attention:** Hybrid (3 SWA + 3 Lin) gives 256 receptive field on SWA layers + ∞ on Lin layers. V2 (all Lin) gives ∞ receptive field everywhere. Both lose expressivity (loss ~9-10 vs ~1-2 for SWA models).

### Why NTK-Aware and not cyclic `rope_window`

Cyclic `rope_window` maps position 256 to position 0 — **position aliasing**, not extension. NTK-Aware rescales frequencies so position 8192 gets a unique, meaningful rotation angle (the same distribution as position 4096 during training).

### Comparison: V0 AMX vs Extended Models

| Model | Training Context | Max Context (extended) | Receptive Field | Position Encoding |
|-------|-----------------:|----------------------:|----------------:|------------------:|
| v0 AMX (paper) | 4096 | 4096 | 256 | Standard RoPE |
| v0 + NTK-Aware | 4096 | 8192 | 256 | NTK-rescaled RoPE |
| v0 + YaRN | 4096 | 16384 | 256 | YaRN-rescaled RoPE |
| v0 + w128 | 4096 | 4096 | 128 | Standard RoPE |
| v0 + w256 | 4096 | 4096 | 256 | Standard RoPE |
| v2 (all Lin) | 4096 | ∞ | ∞ | Learned positional embedding |
| hybrid (3+3) | 4096 | 8192 | 256 (SWA) + ∞ (Lin) | NTK on SWA, learned on Lin |

## Completed

All 222 runs finished. No runs in progress.

## Notes

- **codi** and **simcot** are the clear winners for throughput-focused experiments.
- Window size (64 vs 128 vs 256) has the largest throughput impact for single-layer models.
- model `composition` architecture has the most stable loss across configurations (~1.8225 flatline).
- **v0-coconut** variants have unusually high loss (~9-10) — likely a different loss function or early termination.
- **v0-looped-sandwich** is the slowest architecture family, suggesting overhead from looping mechanism.
- Learning rate has minimal impact on throughput but significant impact on loss (especially for simcot: lr1e-4 = 1.50 loss, lr1e-3 = 2.54 loss).
- **v0** models achieve surprisingly low loss (0.2636) but very low throughput (~40k train, 21 infer).
- **v0-rlt** has fast training (139-155k) but extremely low inference (~2 tok/s) — likely because readout is factorized, not tied.

## Known Wiki Conflicts

This experiment's data corrects several claims in existing wiki pages. See [[m2r-train-all-empirical-results]] for the full list of corrections:

1. `attention-architecture-comparison.md` claimed v2 is "~50K tok/s (estimated)" — actual peak is 108,285 tok/s
2. `attention-architecture-comparison.md` claimed v2 is "good for inference speed" — actual peak is only 53 tok/s, slower than codi (355) and simcot (344)
3. `m2r-train-all-results.md` (this file) line 250: hybrid (3+3) throughput claim is misleading — hybrid avg 66k is only 9% faster than v2 avg 60k
4. Whitepaper Table 1: FastSimCoT throughput figures are from separate, older runs (torch.compile ON vs OFF)

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
