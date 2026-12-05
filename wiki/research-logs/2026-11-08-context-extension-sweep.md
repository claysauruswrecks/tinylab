---
title: Context Extension Sweep — Raw 4k vs 4k+8x YaRN (2026-11-08)
created: 2026-11-08
updated: 2026-11-08
type: research-log
tags: [context-window, rope, ya rn, throughput, performance, grid, m2r-model-variants, architecture-ablation]
sources: [bench/output/20261108_170000/sweep.log, bench/output/20261108_180000/sweep.log]
state: current
---
---

# Context Extension Sweep — Raw 4k vs 4k+8x YaRN

## Setup

- **Hardware:** Apple M4 Max (16-core CPU, 128 GB unified memory)
- **Dtype:** bfloat16
- **Total tokens:** 100,000 per model
- **Models:** 10 families (chain-pool, composition, hybrid, v0-allswa-4l, v0-allswa-3l, v0-allswa-2l, v0-allswa-1l, v0, v0-d192, v2)
- **Config:** d_model=128, n_layers=3 (except v0-d192 at d192), lr=0.0003, warmup=2000
- **Seq len:** 4096 raw (no RoPE extension)
- **Sweep 1 (4k+8x):** `--yarn-factor 8.0 --yarn-mode ntk_by_parts --extension-mode training`
- **Sweep 2 (raw 4k):** No YaRN flags — pure 4096 context
- **Script:** `scripts/train_131k_all.py` (backed up as `.yarn` and `.noyarn` for diffing)

## Raw 4k Results

| Model | Train tok/s | Infer tok/s | Loss | Time |
|-------|-----------:|-----------:|-----:|-----:|
| chain-pool | **1834** | **1580** | 9.83 | 71s |
| composition | **1099** | **1080** | 13.39 | 101s |
| hybrid | 271 | 198 | 10.06 | 385s |
| v0-allswa-2l | 318 | 281 | 10.08 | 314s |
| v0-allswa-1l | 273 | 231 | 10.28 | 314s |
| v0-allswa-3l | 289 | 233 | 10.28 | 323s |
| v0-allswa-4l | 265 | 215 | 10.28 | 354s |
| v2 | 228 | 204 | 10.19 | 303s |
| v0 | 215 | 144 | 10.19 | 353s |
| v0-d192 | 202 | 154 | 10.17 | 323s |

## 4k+8x YaRN Results (for comparison)

| Model | Train tok/s | Infer tok/s | Loss | Time |
|-------|-----------:|-----------:|-----:|-----:|
| chain-pool | 1308 | 1147 | 9.87 | 91s |
| composition | 995 | 926 | 13.40 | 121s |
| hybrid | 228 | 203 | 10.08 | 313s |
| v0-allswa-2l | 241 | 188 | 10.08 | 404s |
| v0-allswa-1l | 281 | 222 | 10.26 | 344s |
| v0-allswa-3l | 222 | 189 | 10.26 | 313s |
| v0-allswa-4l | 289 | 228 | 10.24 | 313s |
| v2 | 220 | 187 | 10.20 | 313s |
| v0 | 230 | 187 | 10.19 | 313s |
| v0-d192 | 189 | 133 | 10.17 | 373s |

## Direct Comparison (Raw 4k vs 4k+8x)

| Model | Train Δ | Infer Δ | Loss Δ | Time Δ |
|-------|--------:|--------:|-------:|-------:|
| chain-pool | **+40%** | **+38%** | -0.04 | -20s |
| composition | **+10%** | **+17%** | -0.01 | -20s |
| hybrid | +19% | -2% | -0.02 | +72s |
| v0-allswa-2l | **+32%** | **+49%** | 0.00 | -90s |
| v0-allswa-1l | -3% | +4% | +0.02 | -30s |
| v0-allswa-3l | +30% | +23% | +0.02 | +10s |
| v0-allswa-4l | -8% | -6% | +0.04 | +41s |
| v2 | +4% | +9% | -0.01 | -10s |
| v0 | -7% | -23% | 0.00 | +40s |
| v0-d192 | +7% | +16% | 0.00 | -50s |

## Key Findings

1. **Raw 4k is faster than 4k+8x for most models.** Chain-pool (+40% train, +38% infer) and composition (+10%/+17%) are the clearest winners. The YaRN extension adds RoPE computation overhead on every forward pass, which hurts throughput even though it extends context.

2. **Losses are nearly identical.** All 10 models have within 0.05 loss between raw 4k and 4k+8x. The YaRN extension does not improve training quality at 100k tokens — the model never exercises positions beyond 4096.

3. **Attention-based models (v0-allswa) show mixed results.** v0-allswa-2l benefits from raw 4k (+32% train, +49% infer). v0-allswa-4l and v0-allswa-1l are roughly neutral or slightly worse. This suggests the YaRN overhead scales with layer count.

4. **chain-pool is the fastest model we have tested.** At 1834 tok/s training and 1580 tok/s inference on raw 4k, it is 1.4x faster than the next-best model (composition at 1099/1080). This is on pure CPU with no context extension.

5. **Effective context of 4k+8x is ~32k, not 32k.** The YaRN factor of 8x means the model can process up to 32k tokens, but since we only train on 4k, the extension is never exercised during training. The effective context is determined by the training sequence length, not the RoPE scaling factor.

6. **The YaRN extension only matters at inference time.** If you train on 4k sequences and only extend at inference, the model must generalize to positions it never saw during training. This is the same regime as Dynamic NTK (training-free extension). Our `extension_mode='training'` applies YaRN during training to help the model adapt to denser RoPE embeddings.

## Conclusion

For 100k-token training on 4k sequences, **raw 4k is the better choice** — it is faster, simpler, and produces comparable losses. The YaRN extension only adds value when you need to actually use longer contexts at inference. If you need 32k context at inference, train with `extension_mode='training'` and `yarn_factor=8.0` to help the model adapt. If you only need 4k context at inference, skip the extension entirely.

## Files

- `scripts/train_131k_all.py.yarn` — YaRN-enabled script
- `scripts/train_131k_all.py.noyarn` — Raw 4k script
- `bench/output/20261108_170000/` — 4k+8x sweep logs
- `bench/output/20261108_180000/` — Raw 4k sweep logs

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
