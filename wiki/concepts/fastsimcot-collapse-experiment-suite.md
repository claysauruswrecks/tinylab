---
title: FastSimCoT Autoregressive Collapse — Experiment Suite
created: 2026-10-28
type: concept
tags: [fastsimcot, loss-collapse, autoregressive, grc, training-diagnostics]
sources: []
confidence: high
state: draft
sources: [raw/analysis/fastsimcot-collapse-suite.md]---
updated: 2026-12-28
---

# FastSimCoT Autoregressive Collapse — Experiment Suite

## Problem Statement

FastSimCoT models (SimCoT variant with single-path SWA + GRU) achieve near-zero validation loss (~0.0002) during training but produce incoherent, random text during autoregressive inference. The model collapses to repeating 1-5 tokens regardless of architecture changes.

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

### H6: Tokenizer Artifact (NEW)

**Claim:** The UnicodeTokenizer produces rare Unicode codepoints (e.g., 4535, 3863, 7123) that have zero training signal. The model collapses to these tokens because they are "safe" choices when uncertain — they have no training signal to compete against common characters.

**Fix:** Ban tokens that are not valid UTF-8 bytes (0-255) or use a BPE tokenizer.

**Prediction:** Banning rare tokens will force the model to choose from valid UTF-8 bytes, which have training signal.

## Experiment Results

### Phase 1: Quick Tests (Completed)

| Exp | Hypothesis | Status | Best Val Loss | Best 5-Axis Score | Collapse Token | Result |
|-----|-----------|--------|---------------|-------------------|----------------|--------|
| 1 | H1: GRU sequence training | ✅ Complete | 1.56 | 685 | 4535 (Hangul) | ❌ Failed |
| 2 | H2: KV caching | ❌ Discarded | N/A | N/A | N/A | N/A |
| 3 | H3: Larger capacity | ✅ Complete | 0.0367 | 2533 | 3863 (Tibetan) | ❌ Failed |
| 4 | H4: Autoregressive training | ❌ Abandoned | N/A | N/A | N/A | N/A |
| 5 | H1+H4: Combined | ❌ Abandoned | N/A | N/A | N/A | N/A |

### Phase 2: Tokenizer Tests (Completed)

| Exp | Hypothesis | Status | Best Val Loss | Best 5-Axis Score | Collapse Token | Result |
|-----|-----------|--------|---------------|-------------------|----------------|--------|
| V5 | Baseline (Unicode, no ban) | ✅ Complete | 1.694 | 3572 | 4535 (Hangul) | ❌ Failed |
| V6 | GRU seq loss | ✅ Complete | 1.56 | 685 | 4535 (Hangul) | ❌ Failed |
| V7 | Autoregressive loss | ❌ Abandoned | N/A | N/A | N/A | N/A |
| V8 | Larger window (256) | ✅ Complete | 0.0390 | 2785 | 4535 (Hangul) | ❌ Failed |
| V9 | Larger capacity (d_model=512) | ✅ Complete | 0.0367 | 2533 | 3863 (Tibetan) | ❌ Failed |
|| V10 | BPE tokenizer | ✅ Complete | 0.126 | 2838 | "ATEATE..." | ❌ Failed |
|| V11 | Banned tokens >255 | ✅ Complete | 0.0635 | 4060 | 210 (Latin 'Ò') | ✅ Partial |
|| V12 | ASCII-only (ban 128-255) | ✅ Complete | 0.0624 | 4096 | "r" (ASCII 114) | ✅ Best |
|| V13 | Larger capacity + ASCII-only | ✅ Complete | 2.04 | 3184 | None (no collapse) | ✅ Partial |
|| V14 | GRU sequence + ASCII-only | ✅ Complete (failed early) | N/A | N/A | "r" (ASCII 114) | ❌ Failed |
| V15 | Xavier init + ASCII-only | ✅ Complete (partial) | 0.7675 | 4260 | " " (ASCII 32) | ✅ Best |
| V16 | Xavier init + ASCII-only (full) | ✅ Complete | 0.7490 | ~4120 | " " (ASCII 32) | ✅ Best |
| V17 | Xavier + ASCII + d_model=512 | ✅ Complete (partial) | 1.8057 | ~2980 | h + control chars | ❌ Failed |
| V18 | Orthogonal init + ASCII-only | ✅ Complete (partial) | 1.7625 | ~4041 | "+" (ASCII 43) | ✅ Comparable |
| V19 | PUA-safe banned tokens + Xavier | ✅ Complete (2 runs) | 0.0952 | ~3900 | ? | ✅ Best val loss |
| V20 | Wired banned tokens (training) | ❌ Died at 121k tok/s | 0.7853 | ? | ? | Empty inference predictions |
| V21 | PUA-safe banned + training | ❌ Died at step 250 | N/A | N/A | N/A | Inf loss (ban logic bug) |
| V22 | PUA-safe + training (fixed logic) | ❌ Died at step 360 | N/A | N/A | N/A | Inf loss (BPE tokenizer bug) |
| V23 | PUA-safe + unicode tokenizer | ✅ Complete (partial) | 3.4165 | 302 | 227 ('ã') | Valid bytes only, repetitive |
| V24 | BPE tokenizer | ❌ Died at 6.8k tok/s | ? | ? | ? | Collapsed to punctuation |
| V25 | BCE loss | ❌ Hung at init | N/A | N/A | N/A | Did not start |
| V26 | Unicode + banned + BCE | ❌ Died at step 2940 | N/A | N/A | N/A | Empty predictions |

### Phase 8: Unicode Tokenizer + Banned Tokens + Larger Models (V27-V32, Oct 26-27)

| Exp | Config | Status | Best Val Loss | Collapse Token | Result |
|-----|--------|--------|---------------|----------------|--------|
| V27 | Unicode, no bans | ❌ Died at step 1,160 | 0.3161 | 14222 (U+378E) | Collapsed to high-numbered token outside tokenizer range |
| V27b | Unicode, PUA-safe bans | ❌ Killed (unstable) | 0.0826 | 'n' (ASCII 110) | Unstable training, val loss spiked to 8.8, ICL accuracy 0.000 |
| V28 | Unicode, PUA-safe, continuation | ❌ Killed (resume bug) | N/A | N/A | `--resume-from` not supported by CLI |
| V29 | Unicode, PUA-safe, d_model=512 | ❌ Killed (hang) | N/A | N/A | 435GB VSZ allocation, hung during initialization |
| V30 | Unicode, PUA-safe, LR=5e-5 | ❌ Killed (collapse) | N/A | 'n' (ASCII 110) | Lower LR did not prevent collapse |
| V31 | Unicode, PUA-safe, GRU seq loss | ❌ Abandoned | N/A | N/A | Too slow (11k tok/s threshold exceeded) |
| 32 | Unicode, PUA-safe, d_model=512 | ✅ Complete (short) | 1.2654 | 'h' (ASCII 104) | First non-zero ICL accuracy (0.020), then collapsed to 'h' |
| 33 | Unicode, PUA-safe, GRU seq loss, seq-len=1024 | ✅ Complete (short, 2,590 steps) | 2.1918 | 'e' (ASCII 101) | First GRU sequence loss run. Loss dropped from 4.17 → 2.19. Inference collapsed to 'e'[188][188]... (valid byte 188). Pareto score: 5 (loss floor applied). |
| 34 | V33 + scheduled sampling (teacher forcing dropout) | ❌ Early stopped (step 2000) | 1.3220 | '[188]' | Scheduled sampling enabled (10%→50% linearly). Loss dropped 2.39→1.14. Val loss 1.3220. Inference: 14.0 tok/s (collapsed to raw byte IDs). Pareto score: 9 → 10 (early stop). |
| 35 | V34 + normalized scoring + more steps | ❌ Early stopped (step 4000) | 0.8208 | '[13810][12936]...' | GRU seq loss + scheduled sampling + normalized Pareto scoring. Loss dropped 5.70→0.93. Best checkpoint at step 2500. Inference: 14.0 tok/s (collapsed to raw byte IDs). Pareto score: 0.34 (best) → 0.33 → early stop. |
111|| 36 | simcot-allswa (single-path all-SWA) | ❌ Early stopped (step 3500) | 0.0000 | 0.69 | Single-path all-SWA SimCoT with GRU memory. d=256, 6l, d_mem=16, window=64, dff=512. Throughput ~15k tok/s. Loss dropped to 0.0000. Inference: 49.1 tok/s (collapsed to '[6615]'). ICL: reverse_acc=0.000, sum_acc=0.000. Pareto score stagnated at 0.69 (train=1.00, infer=0.85, loss=1.00, l3=0.14, params=0.08). **Single-path all-SWA did NOT fix autoregressive collapse.** |

### Token Cues Test Results (Oct 28)

| Model | Config | Standard Output | Token Cues Output | Result |
|-------|--------|----------------|-------------------|--------|
| SimCoT | d=256, 6l, mixed lin/swa | Empty | Newline + raw bytes | ❌ Failed |
| V35 | d=512, 6l, all-SWA, GRU seq loss | Raw token IDs [2723]... | Raw token IDs [8232]... | ❌ Failed |
| V35 | d=512, 6l, all-SWA, GRU seq loss | Raw token IDs [7625]... | Raw token IDs [1959]... | ❌ Failed |

**Finding:** Token Cues prefilling does NOT fix autoregressive collapse. Token Cues requires the model to already have reasoning capabilities (works on RL-trained models like Llama 3 8B). Our models are in early training and have not developed latent reasoning representations yet.

### Critical Discovery: Tokenizer Mismatch (Oct 27)

**Finding:** ALL previous checkpoints (V5-V23) were trained with the NVIDIA Nemotron BPE tokenizer (vocab 131K), NOT the Unicode tokenizer (vocab 16K) as the filenames and catalog implied. The dataset code clamps tokens >16383 to 16383, creating a massive "garbage bucket" token that absorbs thousands of distinct BPE subwords. This is the **root cause of collapse for all previous experiments**.

**Evidence:**
- Nemotron tokenizer produces tokens up to 121,169 (vocab size 131,072)
- Model embedding table has only 16,384 entries
- 99.6% of Nemotron tokens are clamped to token 16383
- Unicode tokenizer produces tokens strictly in 0-255 range (max 243), 100% fit within embedding table
- Unicode tokenization yields meaningful English text tokens

**Fix:** All new training runs must use `--tokenizer-type unicode`. The `fastsimcot` model family must use the Unicode tokenizer to match the model's 16K embedding table.

### V32 Checkpoint Analysis (Oct 27)

**Architecture:** d_model=512, 6 layers, window=256, Unicode tokenizer, step 1800, val loss 1.2654

**Key findings:**
1. **Single-step prediction works:** Top tokens are space, 'e', 'r', 'a', 'd' — all valid ASCII. First time the model stays within valid tokens at scale.
2. **Banned tokens are working from checkpoint:** 16,128 tokens banned (256-16383), keeping predictions within valid ASCII range.
3. **Autoregressive collapse:** Model generates only spaces after the first space token.
4. **GRU memory is dead:** The `_mem_buf` is never updated during inference. The `generate_latents()` method reads `_mem_buf` but never writes back `m_new`.
5. **Root cause:** The model was trained with last-position-only teacher-forced loss. It learned to predict the last token of a complete sequence, not to generate token-by-token. Space is the dominant "next token" after a complete question in the training data.

**Conclusion:** The model works for single-step prediction but fails autoregressive generation because it was never trained autoregressively. The fix requires autoregressive training or a different loss function.

### Hypothesis Status (Updated to Oct 28, Post-Literature Review)

1. **H1 (GRU sequence training) is INCONCLUSIVE.** V33 (GRU seq loss) achieved val loss 2.19, V34 achieved 1.32, V35 achieved 0.82 — all significant improvements. BUT autoregressive inference still collapses in ALL cases. Literature review (Oct 28) identifies this as the **exposure bias problem**: teacher forcing trains the GRU on ground truth tokens, but inference uses self-generated tokens, causing hidden state distribution shift. Scheduled sampling (10%→50%) was too conservative — the GRU still sees ground truth 50% of the time. See Exposure Bias Literature Review.
2. **H2 (KV caching) is N/A.** KV caching is an inference optimization, not a behavioral fix.
3. **H3 (Larger capacity) is PARTIALLY TRUE.** d_model=512 with Unicode tokenizer achieves first non-zero ICL accuracy (0.020), but larger capacity alone does not fix collapse. d_model=512 with BPE (V17) performed worse than d_model=256. Larger capacity helps ONLY with correct tokenizer.
4. **H4 (Autoregressive training) is INFEASIBLE** as a full solution (too slow for 16384 sequences), but **free-running training with short sequences** (from "Flipped Classroom" literature) is a viable V36 candidate.
5. **H5 (Curriculum learning) is PROMISING.** Literature suggests starting with 0% teacher forcing and increasing it (opposite of Bengio's approach). See Exposure Bias Literature Review.
6. **H6 (Tokenizer mismatch) is CONFIRMED.** This was the root cause for V5-V23. Fixed in V32+ with Unicode tokenizer + PUA-safe.
7. **H7 (GRU memory bug) is FALSE.** Bug was already fixed in code before V33.
8. **H8 (Loss function) is PARTIALLY TRUE.** BCE was not the primary issue; sequence-level training is critical. But sequence-level training alone is insufficient due to exposure bias. |
9. **H9 (Single-path all-SWA architecture) is FALSE.** V36 tested single-path all-SWA SimCoT (d=256, 6l, d_mem=16, window=64, dff=512) with GRU sequence loss and scheduled sampling. Model trained at ~15k tok/s, loss dropped to 0.0000, but inference still collapsed to '[6615]' (49.1 tok/s). ICL: reverse_acc=0.000, sum_acc=0.000. Pareto score stagnated at 0.69. Single-path architecture does NOT fix autoregressive collapse. |

## Validation Criteria

For each experiment, we measure:

1. **Training Loss:** Does loss decrease steadily? (Target: < 2.0 by step 5000)
2. **Token Diversity:** Count unique tokens in 16-token generation (Target: > 10 unique)
3. **Repetition Penalty:** Max consecutive repeated tokens (Target: < 5)
4. **Semantic Coherence:** Manual check of generated text (binary: coherent vs gibberish)
5. **Val Loss:** Held-out validation loss (Target: < 2.0)
6. **5-Axis Score:** Composite metric (train_tok_s × infer_tok_s)^0.5 (Target: > 4000)

## See Also
- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]

- M2R Mode Collapse Analysis — Root cause analysis
- M2R Mode Collapse Experiment Design — Original experiment design
- M2R Architecture — Model architecture definitions
- Training Inference Mismatch — Training vs inference gap
- Inference Quality Assessment — How to measure generation quality
- Fastsimcot Collapse Experiment Results — Detailed results
- Exposure Bias Literature Review — Literature review on exposure bias and collapse mitigation strategies

## H5: SWA Padding Bug (Discovered Oct 26)

**Claim:** The `_pad_sequence()` function in `tinylab/infer.py` pads sequences with zeros to satisfy the SWA window constraint (T % 128 == 0). During autoregressive generation, this means the last position is always a zero-padded token. The `FastSimCoTModel.body()` takes `h_encoded[:, -1, :]` (last position), which is always the zero-padded token. The GRU memory therefore sees the same input at every generation step, producing identical output.

**Fix:** Pass the last real token to `_pad_sequence()` so padding uses the actual generated token instead of zeros.

**Evidence:**
- Before fix: model generated 1 unique token out of 50, identical logits at every step
- After fix: model generates 39-43 unique tokens out of 50, logits change between steps
- All checkpoints (V11, V19, V18, V16, d512) show 39-43 unique tokens after fix
- Collapse rate dropped from 100% to 4-8%

**Status:** FIXED in commit 987a9d0. The model still generates random bytes (not coherent text), but the collapse-to-constant behavior is resolved.

## Remaining Open Questions (Updated Oct 28, Post-Token-Cues Test)

1. **Why does teacher forcing NOT translate to autoregressive stability?** V35 shows the model achieves val loss 0.82 (strong learning) but still collapses during autoregressive generation. The GRU memory diverges during generation because teacher forcing never exposes it to its own errors. This is the core unsolved problem.

2. **Why does Token Cues fail?** Token Cues (Wang et al.) works on RL-trained models that already have reasoning capabilities. Our models are in early MLE training and have not developed latent reasoning representations. Token Cues is a prompt-level intervention that amplifies existing capabilities — it cannot create capabilities that do not exist.

3. **What would fix autoregressive collapse?** Candidates: (a) Self-Play Pretraining (Cowsik et al.) — generate synthetic data at the frontier of the model's capabilities, (b) Imitation Loss (DYSI, Lin & Joty) — train with both teacher and student loss to bridge exposure bias, (c) Professor Forcing (Goyal et al.) — adversarial training to make the model robust to its own mistakes, (d) RL fine-tuning (SWARR-style) — train on self-generated trajectories, (e) Curriculum learning (short→long sequences, flipped classroom), (f) **All-SWA architecture** — tested in V36, single-path all-SWA did NOT fix collapse. Next: Self-Play Pretraining is most promising V36 candidate. |

4. **Best approach:** Self-Play Pretraining is the most promising V36 candidate because it (a) generates data the model can actually process (no exposure bias), (b) builds reasoning capabilities from scratch rather than trying to elicit them, and (c) is naturally compatible with our Unicode byte encoding.

## New Findings: SWA Architecture + Reasoning Research (Oct 28)

### Key Literature (8 papers reviewed)

1. **Token Cues (Wang et al., Oct 2026):** Fixing the first 2 tokens brings reasoning to RL levels. For SWA models, token cues have **maximum leverage** because the first tokens are always within the attention window.
2. **Self-Play Pretraining (Cowsik et al., Sep 2026):** Two models learn in tandem — a generator proposes byte sequences at the frontier of learner's capabilities. Directly applicable to our Unicode byte encoding.
3. **Sliding Window Beats Linear Attention (Aug 2026):** SWA with attention sinks outperforms linear attention on long-context reasoning tasks by 2-10x. Window=512 obtains best average performance.
4. **SWA for Reinforced Reasoning (SWARR, Apr 2026):** SWA8k-RL matches full-attention models on math reasoning. **RL is the key** — MLE-only training doesn't adapt trajectories to SWA constraints.
5. **Locality of Thought (Prystawski et al., 2023):** CoT reasoning is effective when training data has local structure. **Perfect match for SWA** — our window size is the receptive field for local reasoning.
6. **Intrinsic Stability Limits (Liao, Feb 2026):** Decision advantage decays exponentially with chain length. Critical length L* beyond which inference becomes unstable. Our window=64 may hit this limit.
7. **Bayesian Repetition Penalty (Fan et al., Jul 2026):** Inference-time fix that reverses attention collapse without training changes. Can be deployed immediately.
8. **Dense Local Dependencies (Hajra, May 2025):** SWA is more effective than global attention for short-range dependencies, which dominate language modeling.

### Recommended V36+ Approaches

1. **Token Cues (Immediate, No Retraining):** Modify API server to prefill reasoning cue token. Expected impact: high (Wang et al.).
2. **Larger Window Size (window=256 or 512):** Trade-off: slower inference but better reasoning. Expected impact: medium-high.
3. **RL Adaptation (SWARR-style):** Train with GRPO/DPO on self-generated reasoning trajectories. Expected impact: high.
4. **Self-Play Curriculum (Cowsik et al.):** Generator creates data at the edge of learner's capabilities. Expected impact: high (novel approach).
5. **Bayesian Repetition Penalty (Inference Fix):** Add frozen output-layer bias to penalize repeated tokens. Expected impact: medium (mitigates symptoms).

### See Also

- Swa Architecture Reasoning Research — Full SWA-specific research review
- Exposure Bias Literature Review — Exposure bias and GRU collapse literature
- Gru Sequence Loss Collapse Analysis — FastSimCoT-specific collapse analysis
- All Swa Architecture Analysis — simcot/codi architecture comparison and all-SWA variants
