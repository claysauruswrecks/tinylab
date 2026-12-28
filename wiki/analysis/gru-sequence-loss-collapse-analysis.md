---
title: GRU Sequence Loss + Scheduled Sampling: Collapse Analysis
created: 2026-10-28
type: analysis
tags: [gru, loss-collapse, scheduled-sampling, training-diagnostics]
sources: []
confidence: medium
state: draft
sources: [raw/analysis/gru-sequence-loss-collapse.md]---
updated: 2026-12-28
---

# GRU Sequence Loss + Scheduled Sampling: Collapse Analysis

## Date: 2026-10-28

## Problem

V35 achieves val loss 0.8208 (best of all experiments) with GRU sequence loss + scheduled sampling, but autoregressive inference STILL collapses to raw byte IDs `[13810][12936]...`.

## Evidence

### Training Quality (Excellent)

| Metric | Value |
|--------|-------|
| Best val loss | 0.8208 (step 2500) |
| Training loss at step 4000 | 1.17 |
| Loss trajectory | 5.70 → 0.93 (random weights to convergence) |
| Throughput | ~360 tok/s |
| Pareto score | 0.02 → 0.34 (improving) |

### Inference Quality (Collapsed)

| Metric | Value |
|--------|-------|
| Collapse type | Raw byte IDs `[13810][12936]...` |
| Inference throughput | 14.0 tok/s |
| ICL accuracy | 0.000 |
| Unique tokens in 16-token gen | 0 (all same) |

### Key Comparison

| Aspect | Teacher Forcing | Autoregressive |
|--------|----------------|----------------|
| GRU input | Ground truth tokens | Model's own predictions |
| GRU state | Clean (correct tokens) | Corrupted (errors compound) |
| Loss | Low (0.82) | N/A (not computed) |
| Output | N/A | Collapsed |

## Root Cause

**Teacher forcing never exposes the GRU to its own errors.** During training, the GRU receives ground truth tokens at each timestep. It learns to map `h_t + m_{t-1}` → `y_t` correctly. During inference, the GRU receives its OWN previous predictions, which contain errors. These errors compound and the GRU state diverges.

This is the **exposure bias problem** (also called "teacher forcing gap"):

1. **Training:** GRU sees `y_0, y_1, y_2, ...` (perfect sequence)
2. **Inference:** GRU sees `ŷ_0, ŷ_1, ŷ_2, ...` (noisy predictions)
3. **Distribution shift:** The GRU state during inference has a completely different distribution from training

**Scheduled sampling (10%→50%) partially addresses this** by occasionally replacing ground truth with predictions, but 50% is not aggressive enough. The GRU still sees ground truth 50% of the time during training.

## Why Scheduled Sampling Was Not Enough

| Scheduled Sampling Rate | % Ground Truth | % Model Predictions | Effect |
|------------------------|---------------|--------------------|--------|
| 0% (V33) | 100% | 0% | GRU never sees errors |
| 10%→50% (V34-V35) | 100%→50% | 0%→50% | Partial exposure, but 50% GT still dominates. V35 val loss 0.82 but still collapses. |
| 0%→100% (V36?) | 100%→0% | 0%→100% | Full exposure at end of training. See Exposure Bias Literature Review. |
| Imitation loss (V36?) | 100%→100% | 0%→0% | Teacher-forced and self-generated modes produce same hidden states. See Exposure Bias Literature Review. |
| Professor forcing (V36?) | 100%→100% | 0%→0% | Adversarial training to match hidden state distributions. See Exposure Bias Literature Review. |
| 0%→0% (hypothetical) | 0% | 100% | Full exposure, but training unstable |

The 50% ceiling in V34-V35 means the GRU still sees ground truth half the time. This creates a **mixture distribution** that the GRU cannot handle during inference (where it only sees predictions).

## Candidates for Fix

### 1. Curriculum Learning
Train with short sequences first, then gradually increase length. This gives the GRU a chance to learn short-horizon autoregressive generation before tackling long sequences.

**Pros:** Simple to implement, no architectural changes
**Cons:** May not generalize to full sequence length
**Estimated effort:** Low

### 2. Exposure Bias Correction
Use more aggressive scheduled sampling (e.g., 0%→100%) or reverse annealing (start with 100% predictions, decrease to 0%).

**Pros:** Directly addresses the distribution shift
**Cons:** Training may be unstable, may require longer training
**Estimated effort:** Low

### 3. GRU Readout Redesign
Change from `concat(h, m) → readout` to `m → readout` (use GRU state directly as the readout). This eliminates the dependency on the encoder hidden state during autoregressive generation.

**Pros:** Cleaner separation between encoder and decoder
**Cons:** May lose encoder information, requires architectural change
**Estimated effort:** Medium

### 4. RL Fine-Tuning
Fine-tune the model with reinforcement learning (e.g., PPO) to optimize for autoregressive stability rather than next-token prediction.

**Pros:** Directly optimizes for inference quality
**Cons:** Complex, requires reward function, may collapse training signal
**Estimated effort:** High

### 5. Architectural Changes
Investigate alternative memory mechanisms (e.g., different recurrent architectures, attention-based memory) that are more robust to error accumulation.

**Pros:** Could fundamentally solve the problem
**Cons:** Requires deep architectural changes, high risk
**Estimated effort:** High

## Recommendation

**Priority order (updated 2026-10-28 after literature review):**

1. **Imitation loss (from DYSI, Lin & Joty 2023):** Add MSE loss between GRU hidden states from teacher-forced vs. self-generated modes. See Exposure Bias Literature Review.
2. **Full free-running training (from "Flipped Classroom"):** Start with 0% teacher forcing, increase over time. See Exposure Bias Literature Review.
3. **Professor forcing (Goyal et al. 2016):** Add discriminator to match hidden state distributions. See Exposure Bias Literature Review.
4. **Inference-time state-space damping:** Detect and prevent GRU hidden state convergence to low-dimensional subspace. See Exposure Bias Literature Review.
5. **Architectural changes:** Alternative memory mechanisms (last resort).

### Key Literature Insights

- **Scheduled sampling alone is insufficient:** V34-V35 showed that 50% self-generated tokens during training does not fix collapse. The GRU still sees ground truth half the time.
- **Imitation loss is the most promising:** DYSI (Lin & Joty 2023) combines scheduled sampling with imitation loss, making the self-generated decoder behave indistinguishably from the teacher-forced decoder.
- **Professor forcing targets the root cause:** Goyal et al. (2016) use adversarial training to match hidden state distributions, not just input token distributions.
- **Perplexity does not capture collapse:** Xu et al. (2022) show that val loss (perplexity) fails to capture error accumulation during autoregressive generation. This explains why V35 achieved val loss 0.82 but still collapses.
- **Starting with free-running may work better:** "Flipped Classroom" (2022) found that starting with 0% teacher forcing and increasing it outperforms all other strategies on chaotic systems.

## See Also
- [[architecture-search-methodology]]
- [[cpu-training-throughput-optimization]]
- [[cpu-native-optimizations]]

- Fastsimcot Collapse Experiment Suite — Full experiment catalog
- Fastsimcot Collapse Experiment Results — Detailed results
- Training Inference Mismatch — Training vs inference gap
- Exposure Bias Literature Review — Exposure bias in sequence models
