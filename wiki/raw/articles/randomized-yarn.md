---
source_url: local ingest (no URL recorded)
ingested: 2026-11-27
sha256: cf5aefe5e1d9753192b6a2cc2d07ee4905bb9e473a94332a28f5ce9248c08d12
---
# Randomized YaRN: Improving Length Generalization for Long-Context Reasoning

Source: arXiv 2606.23687 (Jun 2026), published EMNLP 2026 Findings as "Randomized YaRN Improves Length Generalization for Long-Context Reasoning"

Authors: Manas Mehta et al.

## Method

Combines YaRN positional extrapolation with randomized positional encoding and a length curriculum during fine-tuning on short data.

- **YaRN during training:** Tokens get YaRN positional encodings with scale factor s as a hyperparameter
- **Randomized position sampling:** Each batch samples a subset of positions I from {1,...,Lt} without replacement, sorts them ascending, and assigns the j-th token the YaRN encoding of position i_j. The sequence order is preserved but absolute indices span a much larger range.
- **Length-generalization curriculum:** The maximum sampling length Lt increases gradually across epochs: L_1 ≤ L_2 ≤ ... ≤ L_T, e.g., 8K → 16K → 24K → ...
- **Inference:** Standard YaRN with scale s' (usually s' = s, but s' > s can unlock generalization beyond s·L_pre)

## Results (BABILong 3-hop reasoning, OOD 16K-128K)

| Method | Qwen2.5-7B | Olmo3-7B | Qwen3-14B |
|---|---|---|---|
| 0-shot | 34.9 | 28.2 | — |
| 0-shot + YaRN | 37.9 | 31.0 | — |
| Trained YaRN | 42.4 | 29.6 | — |
| **Randomized YaRN** | **90.3** | **88.0** | **92.6** |

## Results (MRCR, OOD)

| Method | Qwen2.5-7B | Olmo3-7B |
|---|---|---|
| RPE (no YaRN) | 61.1 | — |
| RPE w/o curriculum | 57.0 | — |
| **Randomized YaRN** | **72.7** | **37.1** |

## Ablation: Length Curriculum

Without the curriculum, OOD performance substantially decreases:
- RPE: 22.9% drop on MRCR
- Randomized YaRN: 6.2% drop on MRCR

## Key Insights

1. **YaRN at inference time alone is limited:** Only improves OOD accuracy by ~1% over 0-shot. Training is necessary for better length generalization.
2. **Randomized YaRN outperforms Trained YaRN:** +4.4 points on Olmo3-7B, +1.5 points on Qwen2.5-7B on OOD context lengths.
3. **Gains largest at far OOD lengths:** Randomized YaRN performs particularly well at 128K for BABILong and 64-128K for MRCR.
4. **Curriculum is critical:** Gradually increasing the sampling range is essential — the model first learns to use extrapolated encodings on moderate position ranges, then generalizes to larger OOD indices.

## Relevance to M2R

Randomized YaRN is the most relevant method for combining YaRN with staged context extension. It directly addresses our gap: we don't use YaRN during training at all.

The key takeaway for our ramped training:
- During the 8K→16K→32k stages, use YaRN with randomized position sampling
- The length curriculum should increase the max sampling length gradually across epochs
- This exposes the model to OOD positional representations even on short-context inputs

The `extension_mode='training'` in our codebase is related but different — it applies YaRN only during training. Randomized YaRN applies YaRN + random position sampling during training, and standard YaRN at inference.

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
