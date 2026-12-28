---
source_url: local ingest (no URL recorded)
ingested: 2026-11-27
sha256: 353786e5b7ac677609bc055b8689da5902372c53636418387f460ee06ee61f7e
---
# Resonance RoPE: Improving Context Length Generalization of Large Language Models

Source: Findings of ACL 2024 (Findings SIG), "Resonance RoPE: Improving Context Length Generalization of Large Language Models"

Authors: Suyuchen Wang (Univ. Montreal / Mila), Ivan Kobyzev (Huawei Noah's Ark), Peng Lu (Univ. Montreal), Mehdi Rezagholizadeh (Huawei), Bang Liu (Univ. Montreal / Mila)

## Problem

In train-short-test-long (TSTL) scenarios, models pre-trained on shorter sequences face difficulty with out-of-distribution (OOD) token positions in longer sequences. Previous methods focus on minimizing extrapolation on OOD positions but ignore the **interpolation** of RoPE features at OOD positions.

## Method

Resonance RoPE slightly scales each RoPE feature to correspond to an **integer wavelength**. This aligns each RoPE feature's wavelength with a specific token span length, enabling it to "resonate" with a particular local context length.

- Reduces the generalization gap for over half of RoPE features in LLaMA and LLaMA2 under TSTL scenarios
- Compatible with any RoPE-based scaling technique (YaRN, NTK-aware, etc.)
- No additional computational costs during training or inference
- Applies to pre-critical dimensions (high-frequency RoPE dims) only

## Key Insight

RoPE's wavelength λ_j = 2π/θ_j = 2π·b^(2j/d) determines the token length for a RoPE feature to encounter approximately the same rotary angle. By scaling features to integer wavelengths, each feature resonates with a specific local context length.

## Limitations (from paper)

Resonance RoPE focuses on reducing interpolation of only RoPE's **pre-critical dimensions**. It does not solve extrapolation on RoPE's **post-critical dimensions**, which is also detrimental to length extrapolation. The paper explicitly states: "RESONANCE ROPE needs to be combined with another RoPE scaling method that can reduce extrapolation on RoPE's post-critical dimensions, e.g., YaRN, to achieve the full potential."

## LLM Evaluation (LLaMA2-Chat 7B/13B, fine-tuned on ~100M tokens)

Resonance RoPE + YaRN further improves LLaMA2's length extrapolation over YaRN alone:
- Lower perplexity on long-sequence language modeling
- Enhanced outcomes on downstream long-text applications
- Tested with two fine-tuning strategies: (1) fine-tune on long sequences, (2) fine-tune on short sequences with scaled embeddings

## Relevance to M2R

Resonance RoPE is a **complementary enhancement** to YaRN, not a replacement. It improves the pre-critical dimensions while YaRN handles the post-critical dimensions. Together they cover the full RoPE spectrum.

For our M2R implementation:
- The `rope_with_ntk_by_parts()` in `tinylab/model/rope.py` already handles the NTK-by-parts interpolation for YaRN
- Resonance RoPE would add a wavelength-scaling step to the pre-critical dimensions
- This could be implemented as a post-processing step on the RoPE features

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
