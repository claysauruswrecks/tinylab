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

### Phase 6: Training-Time Banned Tokens (V20-V26)

- **V20 (Wired bans during training):** `banned_tokens` was properly wired through the model builder, but the checkpoint config did NOT contain `banned_tokens`, confirming the wiring fix was not applied to saved checkpoints. Best val loss 0.7853. Inference produced empty predictions — model learned to output only masked tokens. Died at 121k tok/s.
- **V21 (PUA-safe banned + training):** Restarted with `nohup`. Died at step 250 with inf loss and 7806 tok/s. Root cause: "pua-safe" ban logic incorrectly banned bytes 128-255 (except PUA bytes), leaving only ~144 allowed tokens. **Fix:** Corrected ban logic to ban only tokens 256-16383, preserving all bytes 0-255.
- **V22 (PUA-safe + training, fixed logic):** Died at step 360 with inf loss. Root cause: `fastsimcot` model family was using `amx_bpe` tokenizer. Banning tokens 256-16383 bans valid BPE subwords, causing inf loss. **Fix:** Reverted `fastsimcot` to `unicode` tokenizer in `m2r/catalog.py`.
- **V23 (PUA-safe + unicode tokenizer + wired bans):** First run with correct config. Model generates valid ASCII and PUA bytes (0-255), preventing collapse to rare Unicode codepoints. Collapses to valid bytes: 227 ('ã'), 254 ('þ'), 187 ('»'), 165 ('¥'), 156 ('œ'), 242 ('ö'), 44 (','). By step 98,320 the model generates recognizable characters ('1', '2', 'a', 'e', ',') but output remains repetitive. Val loss 3.4165 at step 22,500. Throughput ~5,100 tok/s.
- **V24 (BPE tokenizer):** First successful BPE run with dataset tokenizer caching fix. Model generated coherent text initially but collapsed to punctuation (`,` and `.`) by step 2,750. Throughput 6,803 tok/s (below 10k threshold). Process died after ~414 seconds.
- **V25 (BCE loss):** Script hung during initialization. No meaningful output.
- **V26 (Unicode + banned + BCE):** BCE loss + banned tokens together is too restrictive. Model learned to output nothing to avoid high loss or banned tokens. Died at step 2,940 with empty predictions.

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
11. **V19 (PUA-safe banned tokens + Xavier) achieves best val loss** (0.0952) of any experiment. Preserving PUA bytes (128-142, 176, 243) for special tokens does not hurt performance.
12. **Training-time banned tokens cause inf loss** when the model predicts banned target tokens. PUA-safe banning during training is necessary but not sufficient for coherence.
13. **BPE tokenizer + dataset tokenizer caching fix** is required for viable BPE training. Without caching, BPE data loading is too slow.
14. **BCE loss + banned tokens is too restrictive** — the model learns to output nothing. BCE loss alone (V25) hung at initialization.
15. **PUA bytes (128-142, 176, 243) are valid UTF-8** and should not be banned. The "pua-safe" ban logic must preserve these bytes.

### Hypothesis Status (Updated)

1. **H1 (GRU sequence training) is FALSE.** Collapse persists even with GRU sequence loss.
2. **H2 (KV caching) is N/A.** KV caching is an inference optimization, not a behavioral fix.
3. **H3 (Larger capacity) is FALSE.** Larger models still collapse, just to different tokens. V17 (d_model=512 + Xavier + ASCII) performed worse than V16 (d_model=256 + Xavier + ASCII).
4. **H4 (Autoregressive training) is INFEASIBLE.** Too slow (~500x slower than teacher-forced).
5. **H6 (Tokenizer artifact) is PARTIALLY TRUE.** Banning tokens improves 5-axis score by 14-15%, but collapse persists. The model still collapses to valid bytes (e.g., 227 'ã', 254 'þ') but not to rare Unicode.
6. **Xavier initialization + ASCII-only achieves the best 5-axis score** (4260 vs V12's 4096).
7. **Larger capacity + ASCII-only (V13) achieves first non-zero ICL accuracy** (0.02).
8. **GRU sequence loss + ASCII-only (V14) is too slow** (11k tok/s) and fails early.
9. **Larger capacity (d_model=512) with Xavier + ASCII (V17) is worse** than d_model=256 (V16). Peak 5-axis 2980 vs 4120. This confirms that larger capacity does not help.
10. **Orthogonal initialization + ASCII-only (V18) achieves comparable 5-axis score** to V16 (4041 vs 4120), but higher val loss (1.7625 vs 0.7490).
11. **V19 (PUA-safe banned tokens) achieves best val loss** (0.0952) of any experiment. PUA-safe banning preserves special token bytes.
12. **Training-time banned tokens are not sufficient** to prevent collapse — the model still learns to output repetitive bytes. Inference-time banned tokens (V11, V19) are more effective.

## Execution Plan

Run experiments serially (one at a time), document results, then decide next steps.

### Phase 6: DRY Refactoring and Unified Entry Points (Oct 26)

- **Problem:** 26 duplicated training scripts with inconsistent data paths and CLI arguments.
- **Solution:** Created `scripts/train_base.py` to centralize common CMD templates, data paths (`/Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet`), and build logic. Refactored V20-V26 to import from `train_base.py`, reducing lines from ~45 to ~13.
- **Unified Entry Point:** Created `m2r/bench/experiments_fastsimcot.yaml` with 10 fastsimcot experiments. Extended `ExperimentDef` in `m2r/bench/runners/experiment_def.py` to support `banned_tokens`, `bce_loss`, and `init_scheme` fields. Updated `build_train_args()` in `m2r/bench/runners/launch.py` to pass new flags. Added `make train-fastsimcot` target to `m2r/Makefile`.
- **Verification:** `make train-fastsimcot` dry-run generates correct commands for all 10 experiments.
- **Reference:** `scripts/consolidated_experiments.py` documents all 26 experiments, their unique flags, and results summary.

### Phase 7: Next Steps

1. **Investigate V23 collapse to valid bytes:** Model generates valid UTF-8 bytes (0-255) but output remains repetitive. Possible causes: insufficient training data, need for BPE tokenizer with proper vocab, or architectural changes.
2. **Test BPE tokenizer with larger capacity:** V24 collapsed to punctuation at 6.8k tok/s. Try BPE with d_model=512 or larger window.
3. **Evaluate inference-time only banned tokens:** V11 (inference-time banned > 255) achieved 5-axis score 3599 with coherent byte output. This may be the best approach — bans at inference time prevent collapse without training instability.
4. **Consider longer training:** V23 ran 98k steps (~194M tokens). The model is learning specific characters but not coherent text. More data or longer training may be needed.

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

2. **Banned tokens effect:** Banning tokens > 255 prevents collapse to rare Unicode codepoints. Combined with the padding fix, the model now generates valid UTF-8 bytes with real diversity. V23 (PUA-safe + unicode + wired bans) confirms the model can learn to generate recognizable characters ('1', '2', 'a', 'e', ',') but output remains repetitive.

3. **Best approach:** Inference-time banned tokens (V11) achieved the best balance — 5-axis score 3599, valid byte output, no training instability. Training-time banned tokens cause inf loss when the model predicts banned target tokens.
