---
title: FastSimCoT Autoregressive Collapse — Experiment Suite
created: 2026-10-23
updated: 2026-10-23
type: concept
tags: [experiment-design, mode-collapse, autoregressive, fastsimcot, scientific-method]
confidence: high
state: current
---

# FastSimCoT Autoregressive Collapse — Experiment Suite

## Problem Statement

FastSimCoT models (SimCoT variant with single-path SWA + GRU) achieve near-zero validation loss (~0.0002) during training but produce incoherent, random text during autoregressive inference. The model collapses to repeating 1-5 tokens regardless of architecture changes (last-position loss, full-sequence loss, seq_readout bypass).

## Root Cause Hypotheses

We have **5 competing hypotheses** for why autoregressive generation fails. Each hypothesis proposes a different fix, and we will test them empirically.

### H1: GRU Readout Never Sees Sequence Data

**Claim:** The GRU readout is trained only on last-position hidden states (h_T), but autoregressive generation feeds it one token at a time. The distribution shift between training (single-step from h_T) and inference (multi-step autoregressive) causes collapse.

**Fix:** Train the GRU readout with sequence loss — feed it all encoder hidden states, not just the last one. The GRU should process the sequence position-by-position, mimicking autoregressive generation.

**Prediction:** GRU will learn to handle multi-step input and produce coherent output during autoregressive generation.

### H2: SWA Blocks Lack KV Caching

**Claim:** SWA blocks have a fixed window (128 tokens). During autoregressive generation, the sequence grows beyond the training window. Without KV caching, the model cannot attend to tokens outside the window, causing degradation.

**Fix:** Implement KV caching for SWA blocks so the model can handle sequences longer than the training window.

**Prediction:** With KV caching, the model will maintain coherence beyond the window size.

### H3: Model Capacity Is Insufficient

**Claim:** The model has ~8M parameters but needs more capacity to learn both the encoder representations AND the autoregressive generation policy simultaneously.

**Fix:** Increase d_model to 512 or add more layers (8-10 layers).

**Prediction:** Larger models will produce more diverse and coherent output.

### H4: Training-Task Mismatch

**Claim:** The model is trained for offline sequence-to-one prediction (all tokens at once), but we are evaluating it for autoregressive generation (one token at a time). These are fundamentally different tasks.

**Fix:** Train the model autoregressively — feed it tokens one at a time during training, just like inference. This is teacher forcing with the model's own predictions.

**Prediction:** Autoregressive training will align the training distribution with the inference distribution.

### H5: Readout Path Is Undertrained

**Claim:** The seq_readout layer (trained with sequence loss) works fine for offline prediction, but the original readout (concat(h, m) → d_model) is undertrained because it only sees last-position data. The seq_readout path is not being used during inference.

**Fix:** Replace the body() readout with seq_readout for inference. (Already tried — didn't work because seq_readout is not autoregressive either.)

**Prediction:** This fix alone is insufficient; we need both a trained readout AND autoregressive training.

## Experiment Matrix

| Exp | Hypothesis | What Changes | Training Mode | Inference Mode | Cost |
|-----|-----------|--------------|---------------|----------------|------|
| 1 | H1: GRU sequence training | Train GRU with sequence loss | Full-sequence (GRU + seq_readout) | body() (GRU readout) | Low (1 run) |
| 2 | H2: KV caching | Add KV cache to SWA blocks | Same as baseline | Autoregressive with cache | Low (inference-only) |
| 3 | H3: Larger capacity | d_model=512, 6 layers | Same as v5 | Same as v5 | Medium (2 runs) |
| 4 | H4: Autoregressive training | Teacher-forced autoregressive loss | Autoregressive (self-predicted) | Same as v5 | Medium (2 runs) |
| 5 | H1+H4: Combined | GRU sequence + autoregressive training | Both GRU and seq_readout with seq loss | Same as v5 | Medium (1 run) |

## Validation Criteria

For each experiment, we measure:

1. **Training Loss:** Does loss decrease steadily? (Target: < 2.0 by step 5000)
2. **Token Diversity:** Count unique tokens in 16-token generation (Target: > 10 unique)
3. **Repetition Penalty:** Max consecutive repeated tokens (Target: < 5)
4. **Semantic Coherence:** Manual check of generated text (binary: coherent vs gibberish)
5. **Val Loss:** Held-out validation loss (Target: < 2.0)

## Execution Plan

Run experiments serially (one at a time), document results, then decide next steps.

### Phase 1: Quick Tests (Low Cost)
- **Experiment 1:** Fix GRU readout training (highest priority — lowest cost, highest leverage)
- **Experiment 2:** KV caching test (inference-only, no training needed)

### Phase 2: Capacity Tests (Medium Cost)
- **Experiment 3:** Larger model (d_model=512)
- **Experiment 4:** Autoregressive training

### Phase 3: Combined (If Phase 1-2 succeed partially)
- **Experiment 5:** Combine best fixes from Phase 1-2

## See Also

- [[m2r-mode-collapse-analysis]] — Root cause analysis
- [[m2r-mode-collapse-experiment-design]] — Original experiment design
- [[m2r-architecture]] — Model architecture definitions
- [[training-inference-mismatch]] — Training vs inference gap
- [[inference-quality-assessment]] — How to measure generation quality
