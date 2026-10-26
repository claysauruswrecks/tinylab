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

### Phase 5: Completed Experiments (V15-V19)

- **Experiment 10:** Xavier initialization + ASCII-only (V15) — ✅ Complete (partial). Peak 5-axis 4260. Best val loss 0.7675. Better than V12 (4096).
- **Experiment 11:** Xavier init + ASCII-only (V16, full) — ✅ Complete. Best val loss 0.7490. Peak 5-axis ~4120. Confirmed V15 results.
- **Experiment 12:** Xavier + ASCII + d_model=512 (V17) — ✅ Complete (partial). Peak 5-axis 2980. Worse than V16 (4120). Confirms larger capacity does not help.
- **Experiment 13:** Orthogonal init + ASCII-only (V18) — ✅ Complete (partial). Peak 5-axis 4041. Comparable to Xavier (4120). Xavier is slightly better.
- **Experiment 14:** PUA-safe banned tokens + Xavier (V19) — ✅ Complete (2 runs). Best val loss 0.0952 (run 180914). Best val loss of any experiment. PUA-safe banning preserves special token bytes.

### Novel Discoveries (Updated)

1. **Collapse tokens migrate through rare Unicode blocks** (Batak → Old Permic → Hangul → Z Notation → Cyrillic → Latin)
2. **Token 4535 (Hangul Jamo) is a stable collapse attractor** that appears across different architectures (V6, V8)
3. **Banning tokens > 255 prevents collapse to rare Unicode codepoints** but doesn't eliminate collapse entirely
4. **ASCII-only ban (128-255) achieves the highest 5-axis score** (4096)
5. **BPE tokenizer performs worse than UnicodeTokenizer with banned tokens**
6. **All experiments have 0% ICL accuracy**, suggesting the collapse is still present but less severe
7. **Xavier initialization improves over default Kaiming init** — V15 achieves 4260 vs V12's 4096
8. **Larger capacity + ASCII-only (V13) achieves first non-zero ICL accuracy** (0.02)
9. **Larger capacity (d_model=512) with Xavier + ASCII (V17) is worse** than d_model=256 (V16). Peak 5-axis 2980 vs 4120. This confirms that larger capacity does not help.
10. **Orthogonal initialization (V18) achieves comparable 5-axis score** to Xavier (4041 vs 4120), but higher val loss (1.7625 vs 0.7490). Xavier is the best init scheme.
11. **V19 (PUA-safe banned tokens + Xavier) achieves best val loss** (0.0952) of any experiment. Preserving PUA bytes (128-142, 176, 243) for special tokens does not hurt performance. The model generates special tokens correctly during autoregressive generation.

### Hypothesis Status (Updated)

1. **H1 (GRU sequence training) is FALSE.** Collapse persists even with GRU sequence loss.
2. **H2 (KV caching) is N/A.** KV caching is an inference optimization, not a behavioral fix.
3. **H3 (Larger capacity) is FALSE.** Larger models still collapse, just to different tokens. V17 (d_model=512 + Xavier + ASCII) performed worse than V16 (d_model=256 + Xavier + ASCII).
4. **H4 (Autoregressive training) is INFEASIBLE.** Too slow (~500x slower than teacher-forced).
5. **H6 (Tokenizer artifact) is PARTIALLY TRUE.** Banning tokens improves 5-axis score by 14-15%, but collapse persists.
6. **Xavier initialization + ASCII-only achieves the best 5-axis score** (4260 vs V12's 4096).
7. **Larger capacity + ASCII-only (V13) achieves first non-zero ICL accuracy** (0.02).
8. **GRU sequence loss + ASCII-only (V14) is too slow** (11k tok/s) and fails early.
9. **Larger capacity (d_model=512) with Xavier + ASCII (V17) is worse** than d_model=256 (V16). Peak 5-axis 2980 vs 4120. This confirms that larger capacity does not help.
10. **Orthogonal initialization + ASCII-only (V18) achieves comparable 5-axis score** to V16 (4041 vs 4120), but higher val loss (1.7625 vs 0.7490).
11. **V19 (PUA-safe banned tokens) achieves best val loss** (0.0952) of any experiment. PUA-safe banning preserves special token bytes.

## Execution Plan

Run experiments serially (one at a time), document results, then decide next steps.

### Phase 5: Completed Experiments (V15-V19)

- **Experiment 10:** Xavier initialization + ASCII-only (V15) — ✅ Complete (partial). Peak 5-axis 4260. Best val loss 0.7675. Better than V12 (4096).
- **Experiment 11:** Xavier init + ASCII-only (V16, full) — ✅ Complete. Best val loss 0.7490. Peak 5-axis ~4120. Confirmed V15 results.
- **Experiment 12:** Xavier + ASCII + d_model=512 (V17) — ✅ Complete (partial). Peak 5-axis 2980. Worse than V16 (4120). Confirms larger capacity does not help.
- **Experiment 13:** Orthogonal init + ASCII-only (V18) — ✅ Complete (partial). Peak 5-axis 4041. Comparable to Xavier (4120). Xavier is slightly better.
- **Experiment 14:** PUA-safe banned tokens + Xavier (V19) — ✅ Complete (2 runs). Best val loss 0.0952 (run 180914). Best val loss of any experiment. PUA-safe banning preserves special token bytes.

## Validation Criteria

For each experiment, we measure:

1. **Training Loss:** Does loss decrease steadily? (Target: < 2.0 by step 5000)
2. **Token Diversity:** Count unique tokens in 16-token generation (Target: > 10 unique)
3. **Repetition Penalty:** Max consecutive repeated tokens (Target: < 5)
4. **Semantic Coherence:** Manual check of generated text (binary: coherent vs gibberish)
5. **Val Loss:** Held-out validation loss (Target: < 2.0)
6. **5-Axis Score:** Composite metric (train_tok_s × infer_tok_s)^0.5 (Target: > 4000)

## See Also

- [[m2r-mode-collapse-analysis]] — Root cause analysis
- [[m2r-mode-collapse-experiment-design]] — Original experiment design
- [[m2r-architecture]] — Model architecture definitions
- [[training-inference-mismatch]] — Training vs inference gap
- [[inference-quality-assessment]] — How to measure generation quality
- [[fastsimcot-collapse-experiment-results]] — Detailed results

## H5: SWA Padding Bug (Discovered Oct 26)

**Claim:** The `_pad_sequence()` function in `m2r/infer.py` pads sequences with zeros to satisfy the SWA window constraint (T % 128 == 0). During autoregressive generation, this means the last position is always a zero-padded token. The `FastSimCoTModel.body()` takes `h_encoded[:, -1, :]` (last position), which is always the zero-padded token. The GRU memory therefore sees the same input at every generation step, producing identical output.

**Fix:** Pass the last real token to `_pad_sequence()` so padding uses the actual generated token instead of zeros.

**Evidence:**
- Before fix: model generated 1 unique token out of 50, identical logits at every step
- After fix: model generates 39-43 unique tokens out of 50, logits change between steps
- All checkpoints (V11, V19, V18, V16, d512) show 39-43 unique tokens after fix
- Collapse rate dropped from 100% to 4-8%

**Status:** FIXED in commit 987a9d0. The model still generates random bytes (not coherent text), but the collapse-to-constant behavior is resolved.

## Remaining Open Questions

1. **Why random bytes, not coherent text?** The model generates diverse but meaningless byte sequences. It has not learned the structure of the training data. This may require: more training data, BPE tokenizer, longer training, or different architecture.

2. **Banned tokens effect:** Banning tokens > 255 prevents collapse to rare Unicode codepoints. Combined with the padding fix, the model now generates valid UTF-8 bytes with real diversity.

3. **V20 training:** The V20 run (banned tokens properly wired) was started but not yet completed. Results pending.
