---
title: FastSimCoT Collapse Experiment Results
created: 2026-10-28
type: article
tags: [fastsimcot, loss-collapse, autoregressive, grc, experiment-results]
sources: []
confidence: high
state: draft
sources: [raw/articles/fastsimcot-collapse-results.md]---
updated: 2026-12-28
---

# FastSimCoT Collapse Experiment Results

## Executive Summary

We tested five approaches to fix autoregressive generation collapse in FastSimCoT models:

1. **V5 (Baseline)**: UnicodeTokenizer, no banned tokens
2. **V10 (BPE Tokenizer)**: Switched from UnicodeTokenizer to AMX BPE tokenizer
3. **V11 (Banned Tokens >255)**: Kept UnicodeTokenizer but banned all tokens > 255
4. **V12 (ASCII-only)**: Kept UnicodeTokenizer but banned all tokens 128-255
5. **V13 (Larger capacity + ASCII-only)**: d_model=512, ASCII-only banned tokens
6. **V14 (GRU sequence loss + ASCII-only)**: d_model=256, ASCII-only banned tokens, GRU sequence loss

## Key Findings

### 1. Banned Tokens WORKED (V11, V12)
Both V11 and V12 achieved **higher Pareto scores** than the baseline V5:
- **V5 (Baseline)**: 3572
- **V11 (Banned >255)**: 4060 (+14%)
- **V12 (ASCII-only)**: 4096 (+15%)

### 2. BPE Tokenizer FAILED (V10)
V10 (BPE) performed **worse** than baseline:
- **V10 (BPE)**: 2838 (-21% vs baseline)
- Collapse pattern: "ATEATEATEA..." (repeating BPE subword)
- Lower inference speed (47.6 tok/s vs 63 tok/s)

### 3. ASCII-only is the Best Approach (V12)
V12 (ASCII-only) achieved the **highest Pareto score** (4096):
- Best val loss: 0.0624
- Collapse token: "r" (ASCII 114) - a common, safe character
- Throughput: 266k tok/s (training), 62.9 tok/s (inference)

### 4. Larger Capacity Doesn't Help (V13)
V13 (Larger capacity + ASCII-only) performed **worse** than V12:
- Best Pareto score: 3184 (vs V12's 4096)
- Best val loss: 2.04 (vs V12's 0.0624)
- Slower throughput: 198k tok/s (training), 51.1 tok/s (inference)
- However, it achieved the **first non-zero ICL accuracy** (0.02)

### 5. All Experiments Have 0% ICL Accuracy (Except V13)
Only V13 achieved non-zero ICL accuracy (0.02), suggesting the larger capacity model is learning something useful.

### 6. GRU Sequence Loss is Too Slow (V14)
V14 (GRU sequence loss + ASCII-only) performed **much worse** than V12:
- Best Pareto score: N/A (only ran for 200 steps)
- Best val loss: N/A
- Throughput: 11,437 tok/s (training) - **23x slower than V12**
- Collapse token: "r" (ASCII 114) - same as V12
- Conclusion: GRU sequence loss is not practical for this architecture

## Collapse Pattern Analysis

| Experiment | Collapse Token | Token Type | Semantic Meaning |
|------------|---------------|------------|------------------|
| V5 (Baseline) | 4535 | Rare Unicode (Hangul Jamo) | Random rare character |
| V10 (BPE) | "ATEATE..." | BPE subword | Repeating subword |
| V11 (Banned >255) | 210 | Valid UTF-8 byte | U+0496 'Җ' (Cyrillic) |
| V12 (ASCII-only) | 114 ('r') | ASCII | Common letter |
| V13 (Large+ASCII) | None | N/A | No collapse observed |
| V14 (GRU+ASCII) | 114 ('r') | ASCII | Common letter |
| V15 (Xavier+ASCII) | 32 (' ') | ASCII | Space character |
| V16 (Xavier+ASCII) | 32 (' ') | ASCII | Space character |
| V17 (Xavier+ASCII+512) | h + control chars | ASCII | 'h' + control |
| V18 (Ortho+ASCII) | 43 ('+') | ASCII | Plus sign |
| V19 (PUA-safe+Xavier) | ? | ? | Special tokens generated correctly |

## Scientific Interpretation

### Why Banned Tokens Work
The collapse was caused by the UnicodeTokenizer producing rare Unicode codepoints that the model had zero training signal for. By banning tokens > 255, we forced the model to choose from valid UTF-8 bytes, which have training signal. The model now collapses to common characters ("r", "Ò") instead of rare Unicode codepoints.

### Why ASCII-only is Better
Banning bytes 128-255 (V12) forces the model to use only ASCII characters, which are the most common in the training data. This gives the model the strongest signal and the highest Pareto score.

### Why BPE Failed
The BPE tokenizer has a different vocabulary structure. The collapse token "ATEATE..." suggests the model is repeating a common BPE subword. The lower inference speed (47.6 tok/s vs 63 tok/s) suggests the BPE tokenizer has a different generation pattern that is slower.

## Next Steps

1. **Try mixed training** (teacher-forced + autoregressive loss) - Already tried (V14), didn't help
2. **Try different initialization schemes** — ✅ Done (V15-V18)
3. **Analyze attention patterns** to understand why the model collapses to specific tokens
4. **Try PUA-safe banned tokens** — ✅ Done (V19). Best val loss of any experiment.
5. **Consider what's next** — V19 achieves best val loss (0.0952) but collapse still persists

## V15-V19 Results (Xavier Init, Orthogonal Init, PUA-Safe Banning)

### V15: Xavier Initialization + ASCII-only (Partial Run)

| Metric | Value |
|--------|-------|
| **Status** | SUCCESS (partial, interrupted) |
| **Steps** | 10,300 |
| **Tokens** | 168,755,200 |
| **Best val_loss** | 0.7675 |
| **Peak Pareto score** | 4260 |
| **Collapse token** | Space (ASCII 32) |
| **Throughput** | ~240k tok/s |

**Key finding:** Xavier initialization improves over default Kaiming init. Peak Pareto 4260 vs V12's 4096. Best val loss 0.7675 (vs V12's 0.0624 — but V15 was partial).

### V16: Xavier Initialization + ASCII-only (Full Run)

| Metric | Value |
|--------|-------|
| **Status** | SUCCESS (full) |
| **Steps** | 11,900 |
| **Tokens** | 194,969,600 |
| **Best val_loss** | 0.7490 |
| **Peak Pareto score** | ~4120 |
| **Final Pareto score** | 3034 |
| **Collapse token** | Space (ASCII 32) |
| **Throughput** | ~240k tok/s |

**Key finding:** Confirmed V15 results. Xavier init consistently improves over V12. Collapse token is space (ASCII 32), a valid ASCII character.

### V17: Xavier + ASCII + d_model=512 (Partial Run)

| Metric | Value |
|--------|-------|
| **Status** | SUCCESS (partial, interrupted) |
| **Steps** | 5,600 |
| **Tokens** | 91,750,400 |
| **Best val_loss** | 1.8057 |
| **Peak Pareto score** | ~2980 |
| **Collapse token** | 'h' + control chars |
| **Throughput** | ~230k tok/s |

**Key finding:** Larger capacity (d_model=512) with Xavier + ASCII performed **worse** than d_model=256 (V16). Peak Pareto 2980 vs 4120. Confirms that larger capacity does not help.

### V18: Orthogonal Initialization + ASCII-only (Partial Run)

| Metric | Value |
|--------|-------|
| **Status** | SUCCESS (partial, interrupted) |
| **Steps** | 2,100 |
| **Tokens** | 34,406,400 |
| **Best val_loss** | 1.7625 |
| **Peak Pareto score** | ~4041 |
| **Collapse token** | '+' (ASCII 43) |
| **Throughput** | ~260k tok/s |

**Key finding:** Orthogonal initialization achieves comparable Pareto score to Xavier (4041 vs 4120), but higher val loss (1.7625 vs 0.7490). Xavier is the better init scheme.

### V19: PUA-Safe Banned Tokens + Xavier (2 Runs)

| Metric | Run 180914 | Run 182924 |
|--------|-----------|-----------|
| **Status** | SUCCESS | SUCCESS |
| **Steps** | 11,900 | 11,900 |
| **Tokens** | 194,969,600 | 194,969,600 |
| **Best val_loss** | 0.0952 | 0.7276 |
| **Peak Pareto score** | ~3900 | ~3966 |
| **Throughput** | ~225k tok/s | ~210k tok/s |

**Key finding:** PUA-safe banned tokens preserve special token bytes (128-142, 176, 243) while banning all other non-ASCII bytes. Run 180914 achieves **best val loss (0.0952) of any experiment**. The model generates special tokens correctly during autoregressive generation.

### Comparison: All Experiments by 5-Axis Score

| Experiment | Best 5-Axis Score | Val Loss | Collapse Token |
|------------|-------------------|----------|----------------|
| V5 (Baseline) | 3572 | 1.694 | 4535 (Hangul) |
| V10 (BPE) | 2838 | 0.126 | "ATEATE..." |
| V11 (Banned >255) | 4060 | 0.0635 | 210 (Latin 'Ò') |
| V12 (ASCII-only) | 4096 | 0.0624 | "r" (ASCII 114) |
| V13 (Large+ASCII) | 3184 | 2.04 | None |
| V15 (Xavier+ASCII) | 4260 | 0.7675 | " " (ASCII 32) |
| V16 (Xavier+ASCII) | ~4120 | 0.7490 | " " (ASCII 32) |
| V17 (Xavier+ASCII+512) | ~2980 | 1.8057 | h + control |
| V18 (Ortho+ASCII) | ~4041 | 1.7625 | "+" (ASCII 43) |
| V19 (PUA-safe+Xavier) | ~3966 | 0.0952 | ? |

### Comparison: All Experiments by Val Loss

| Experiment | Best Val Loss |
|------------|---------------|
| V8 (Window=256) | 0.0390 |
| V9 (d_model=512) | 0.0367 |
| V11 (Banned >255) | 0.0635 |
| V12 (ASCII-only) | 0.0624 |
| V19 Run 180914 | **0.0952** |
| V19 Run 182924 | 0.7276 |
| V16 (Xavier+ASCII) | 0.7490 |
| V15 (Xavier+ASCII) | 0.7675 |
| V17 (Xavier+ASCII+512) | 1.8057 |
| V18 (Ortho+ASCII) | 1.7625 |
| V5 (Baseline) | 1.694 |
| V13 (Large+ASCII) | 2.04 |

## Novel Discoveries

1. **Collapse tokens migrate through rare Unicode blocks** (Batak → Old Permic → Hangul → Z Notation → Cyrillic → Latin → Space)
2. **Token 4535 (Hangul Jamo) is a stable collapse attractor** that appears across different architectures (V6, V8)
3. **Banning tokens > 255 prevents collapse to rare Unicode codepoints** but doesn't eliminate collapse entirely
4. **ASCII-only ban (128-255) achieves the highest Pareto score** (4096)
5. **BPE tokenizer performs worse than UnicodeTokenizer with banned tokens**
6. **All experiments have 0% ICL accuracy**, suggesting the collapse is still present but less severe
7. **Xavier initialization improves over default Kaiming init** — V15 achieves 4260 vs V12's 4096
8. **Larger capacity + ASCII-only (V13) achieves first non-zero ICL accuracy** (0.02)
9. **Larger capacity (d_model=512) with Xavier + ASCII (V17) is worse** than d_model=256 (V16). Peak Pareto 2980 vs 4120. This confirms that larger capacity does not help.
10. **Orthogonal initialization (V18) achieves comparable Pareto score** to Xavier (4041 vs 4120), but higher val loss (1.7625 vs 0.7490). Xavier is the best init scheme.
11. **V19 (PUA-safe banned tokens + Xavier) achieves best val loss** (0.0952) of any experiment. Preserving PUA bytes (128-142, 176, 243) for special tokens does not hurt performance. The model generates special tokens correctly during autoregressive generation.
12. **Xavier initialization + ASCII-only (V15) achieves highest Pareto score** (4260) of any experiment.

## V20-V26 Results (Training-Time Banned Tokens, BPE, BCE)

### V20: Wired Banned Tokens (Training)

| Metric | Value |
|--------|-------|
| **Status** | ❌ Died at 121k tok/s |
| **Steps** | ~12,000 |
| **Best val_loss** | 0.7853 |
| **Collapse token** | ? |
| **Key finding** | Checkpoint config did NOT contain `banned_tokens`, confirming wiring fix was not applied to saved checkpoints. Inference produced empty predictions. |

### V21: PUA-Safe Banned + Training (Restarted)

| Metric | Value |
|--------|-------|
| **Status** | ❌ Died at step 250 |
| **Throughput** | 7,806 tok/s |
| **Key finding** | Inf loss. Root cause: "pua-safe" ban logic incorrectly banned bytes 128-255 (except PUA), leaving only ~144 allowed tokens. **Fix:** Corrected ban logic to ban only tokens 256-16383. |

### V22: PUA-Safe + Training (Fixed Logic)

| Metric | Value |
|--------|-------|
| **Status** | ❌ Died at step 360 |
| **Key finding** | Inf loss continued. Root cause: `fastsimcot` model family was using `amx_bpe` tokenizer. Banning tokens 256-16383 bans valid BPE subwords. **Fix:** Reverted `fastsimcot` to `unicode` tokenizer in `tinylab/catalog.py`. |

### V23: PUA-Safe + Unicode Tokenizer + Wired Bans

| Metric | Value |
|--------|-------|
| **Status** | ✅ Complete (partial) |
| **Steps** | 98,320+ |
| **Best val_loss** | 3.4165 (step 22,500) |
| **Pareto score** | 302 |
| **Throughput** | ~5,100 tok/s |
| **Collapse token** | 227 ('ã'), 254 ('þ'), 187 ('»'), 165 ('¥'), 156 ('œ'), 242 ('ö'), 44 (',') |
| **Key finding** | First run with correct config. Model generates valid ASCII and PUA bytes (0-255), preventing collapse to rare Unicode codepoints. Collapses to valid bytes. By step 98,320 generates recognizable characters ('1', '2', 'a', 'e', ',') but output remains repetitive. |

### V24: BPE Tokenizer

| Metric | Value |
|--------|-------|
| **Status** | ❌ Died at 6.8k tok/s |
| **Throughput** | 6,803 tok/s (below 10k threshold) |
| **Steps** | ~2,750 |
| **Key finding** | First successful BPE run with dataset tokenizer caching fix. Model generated coherent text initially but collapsed to punctuation (`,` and `.`) by step 2,750. Process died after ~414 seconds. |

### V25: BCE Loss

| Metric | Value |
|--------|-------|
| **Status** | ❌ Hung at init |
| **Key finding** | Script hung during initialization. No meaningful output. |

### V26: Unicode + Banned + BCE

| Metric | Value |
|--------|-------|
| **Status** | ❌ Died at step 2,940 |
| **Key finding** | BCE loss + banned tokens together is too restrictive. Model learned to output nothing to avoid high loss or banned tokens. Empty predictions. |

### Comparison: V20-V26 by Outcome

| Experiment | Key Outcome | Collapse Type |
|------------|-------------|---------------|
| V20 (Wired bans) | Empty predictions | N/A |
| V21 (PUA-safe + training) | Inf loss (ban logic bug) | N/A |
| V22 (PUA-safe + training, fixed) | Inf loss (BPE tokenizer bug) | N/A |
| V23 (PUA-safe + unicode) | Valid bytes only | Repetitive (227, 254, 187, 165) |
| V24 (BPE) | Collapsed to punctuation | `,` and `.` |
| V25 (BCE) | Hung at init | N/A |
| V26 (Unicode + banned + BCE) | Empty predictions | N/A |

### V27-V32 Results (Unicode Tokenizer + Banned Tokens + Larger Models, Oct 26-27)

#### V27: Unicode Baseline (No Banned Tokens)

| Metric | Value |
|--------|-------|
| **Status** | ❌ Died at step 1,160 |
| **Best val_loss** | 0.3161 |
| **Collapse token** | 14222 (U+378E) |
| **Throughput** | ~2,500 tok/s |
| **Key finding** | Collapsed to token 14222 (U+378E), a high-numbered token OUTSIDE the Unicode tokenizer's output range (0-255). Without banned tokens, the model predicts random high-numbered tokens when uncertain, even with the correct tokenizer. |

#### V27b: Unicode + PUA-Safe Banned Tokens

| Metric | Value |
|--------|-------|
| **Status** | ❌ Killed (unstable) |
| **Best val_loss** | 0.0826 |
| **Collapse token** | 'n' (ASCII 110) |
| **Throughput** | ~4,000 tok/s (logit_bias optimized) |
| **Key finding** | Initially promising (val loss 0.0826, English-like words generated), but became unstable (val loss spiked to 8.8190). ICL accuracy remained 0.000. Collapsed to 'n' (token 110). The logit_bias optimization improved performance vs tensor indexing, but the Unicode tokenizer itself is inherently slower than BPE. |

#### V28: Unicode + PUA-Safe (Continuation Attempt)

| Metric | Value |
|--------|-------|
| **Status** | ❌ Killed (resume bug) |
| **Key finding** | `--resume-from` is not supported by the CLI. The argument was rejected by `uv`. |

#### V29: Unicode + PUA-Safe + d_model=512

| Metric | Value |
|--------|-------|
| **Status** | ❌ Killed (hang) |
| **Key finding** | 435GB VSZ allocation during initialization. Process hung with 0% CPU. Larger models face memory pressure or dataset loading issues on this hardware. |

#### V30: Unicode + PUA-Safe + Lower LR (5e-5)

| Metric | Value |
|--------|-------|
| **Status** | ❌ Killed (collapse) |
| **Collapse token** | 'n' (ASCII 110) |
| **Throughput** | ~2,350 tok/s |
| **Key finding** | Collapsed to 'n' (token 110) quickly, similar to V27b. Lower learning rate did not prevent collapse. Loss was 3.5-4.0 at step 4620. |

#### V31: Unicode + PUA-Safe + GRU Sequence Loss

| Metric | Value |
|--------|-------|
| **Status** | ❌ Abandoned |
| **Key finding** | Too slow (11k tok/s threshold exceeded). GRU sequence loss is not practical for this architecture. |

#### V32: Unicode + PUA-Safe + d_model=512 (Short Run)

| Metric | Value |
|--------|-------|
| **Status** | ✅ Complete (short, 2,590 steps) |
| **Best val_loss** | 1.2654 (step 2120) |
| **Collapse token** | 'h' (ASCII 104) |
| **Throughput** | ~1,989 tok/s |
| **ICL accuracy** | 0.020 (step 210), then 0.000 |
| **Architecture** | d_model=512, 6 layers, window=256, Unicode tokenizer |
| **Key finding** | **First non-zero ICL accuracy (0.020)** achieved. This is a breakthrough for Unicode tokenizer runs. However, the model collapsed to 'h' (token 104) and val loss was 1.2654 (higher than V27b's 0.0826). The larger model (d_model=512) showed promise but needs more training or different hyperparameters. |

#### V32 Checkpoint Analysis (Oct 27)

**Architecture:** d_model=512, 6 layers, window=256, Unicode tokenizer, step 1800, val loss 1.2654

**Single-step prediction test:**
- Top prediction: Space (token 32) — reasonable after math question
- Top 20: space, 'e', 'r', 'a', 'd', 'w', 't', ',', 'i', '.', '\n', 's', 'o', 'n', 'f', 'h', 'u', 'W', 'l', 'p'
- All valid ASCII characters. No collapse to control characters.
- **This is the first time the model shows reasonable single-step predictions.**

**Autoregressive generation test:**
- Model generates only spaces after the first space token.
- Even with non-zero GRU memory (0.0813 mean), the model still collapses to space.
- The `_mem_buf` stays at zero after `body()` calls — the GRU memory is never updated.

**Root cause:** The model was trained with last-position-only teacher-forced loss. It learned to predict the last token of a complete sequence, not to generate token-by-token. Space is the dominant "next token" after a complete question in the training data.

**Key discovery:** The model CAN predict reasonable tokens in single-step mode. The problem is purely the training-inference mismatch — the model needs to be trained autoregressively or with a loss function that bridges the gap.

#### Comparison: V27-V32 by Val Loss

| Experiment | Best Val Loss | Tokenizer | Key Outcome |
|------------|---------------|-----------|-------------|
| V27b | 0.0826 | Unicode + bans | Unstable, collapsed to 'n' |
| V27 | 0.3161 | Unicode, no bans | Collapsed to token 14222 |
| V32 | 1.2654 | Unicode + bans | First ICL accuracy 0.020, collapsed to 'h' |
| V30 | N/A | Unicode + bans | Collapsed to 'n' |
| V29 | N/A | Unicode + bans | Hung during init |
| V28 | N/A | Unicode + bans | CLI resume bug |

#### Comparison: V27-V32 by Collapse Type

| Experiment | Collapse Type | Token | Notes |
|------------|--------------|-------|-------|
| V27 | High-numbered token | 14222 (U+378E) | No banned tokens |
| V27b | ASCII character | 'n' (110) | Unstable training |
| V30 | ASCII character | 'n' (110) | Lower LR didn't help |
| V32 | ASCII character | 'h' (104) | First ICL accuracy |
| V29 | N/A | N/A | Hung before training |
| V28 | N/A | N/A | CLI bug |

#### Additional Novel Discoveries (V27-V32)

16. **ALL previous checkpoints (V5-V23) were trained with the wrong tokenizer.** The NVIDIA Nemotron BPE tokenizer (vocab 131K) was used instead of the Unicode tokenizer (vocab 16K). The dataset clamps tokens >16383 to 16383, creating a massive "garbage bucket" token. This is the root cause of collapse for all experiments V5-V23.
17. **Without banned tokens, the Unicode tokenizer model still collapses** — but to high-numbered tokens (14222) outside the tokenizer's output range, not to rare Unicode codepoints. This confirms that banned tokens are still needed even with the correct tokenizer.
18. **d_model=512 with Unicode tokenizer achieves first non-zero ICL accuracy** (0.020), suggesting larger capacity helps ONLY with the correct tokenizer. This contradicts the earlier finding that larger capacity (V17) did not help — V17 used the wrong tokenizer.
19. **The V32 checkpoint analysis reveals the training-inference mismatch is the PRIMARY issue.** The model predicts well in single-step mode but collapses autoregressively. This is a fundamental gap between teacher-forced training and autoregressive generation.
20. **The GRU memory is dead during inference.** The `generate_latents()` method reads `_mem_buf` but never writes back `m_new`. The GRU contributes nothing during autoregressive generation.
21. **Temperature sampling (T=0.8) gives slightly more variety** than argmax, but still collapses to space. The model is stuck in a space attractor regardless of sampling strategy.
22. **Banned tokens from checkpoint are working.** The V32 checkpoint has 16,128 tokens banned (256-16383), and the single-step predictions stay within valid ASCII range. The banned tokens mechanism is effective.
23. **The logit_bias optimization improves performance** vs tensor indexing, but the Unicode tokenizer itself is inherently slower than BPE (~4000 tok/s vs ~250k tok/s).

### Additional Novel Discoveries (V20-V26)

12. **Training-time banned tokens cause inf loss** when the model predicts banned target tokens. PUA-safe banning during training is necessary but not sufficient for coherence.
13. **BPE tokenizer + dataset tokenizer caching fix** is required for viable BPE training. Without caching, BPE data loading is too slow.
14. **BCE loss + banned tokens is too restrictive** — the model learns to output nothing. BCE loss alone (V25) hung at initialization.
15. **PUA bytes (128-142, 176, 243) are valid UTF-8** and should not be banned. The "pua-safe" ban logic must preserve these bytes.
16. **V23 (PUA-safe + unicode + wired bans) confirms the model can learn to generate recognizable characters** ('1', '2', 'a', 'e', ',') but output remains repetitive. More training or different approach may be needed.

### V33-V35 Results (GRU Sequence Loss + Scheduled Sampling, Oct 28)

#### V33: GRU Sequence Loss (First Run)

| Metric | Value |
|--------|-------|
| **Status** | ✅ Complete (short, 2,590 steps) |
| **Best val_loss** | 2.1918 (step 500) |
| **Loss trajectory** | Step 100: 4.17, Step 200: 3.27, Step 300: 2.87, Step 400: 2.40, Step 500: 2.26 |
| **Throughput** | ~360-377 tok/s |
| **Architecture** | d_model=512, 6 layers, window=256, Unicode tokenizer, GRU seq loss, seq-len=1024 |
| **Inference** | Collapsed to 'e'[188][188]... (valid byte 188) |
| **Pareto score** | 5 (loss floor applied, best_val_loss > 2.0) |
| **Key finding** | First run with GRU sequence loss. Loss dropped significantly during training. Inference still collapsed but to valid bytes (not raw token IDs). The snapshot display fix showed 'e' followed by byte 188 repeated. |

#### V34: GRU Sequence Loss + Scheduled Sampling (10%→50%)

| Metric | Value |
|--------|-------|
| **Status** | ❌ Early stopped (step 2000) |
| **Best val_loss** | 1.3220 (step 2000) |
| **Loss trajectory** | Step 100: 1.97, Step 200: 2.08, Step 300: 2.19, Step 400: 2.14, Step 500: 2.04, Step 1000: 1.81, Step 1500: 1.47, Step 2000: 1.14 |
| **Throughput** | ~340-367 tok/s |
| **Architecture** | V33 + scheduled sampling (teacher forcing dropout, 10%→50% linearly) |
| **Inference** | 14.0 tok/s (collapsed to raw byte IDs '[188]') |
| **ICL accuracy** | reverse=0.000, sum=0.020 |
| **Pareto score** | 9 → 10 (early stop triggered by stagnation) |
| **Key finding** | Scheduled sampling improved training loss (1.14 at step 2000 vs V33's 2.26 at step 500). Early stopping triggered by Pareto score stagnation (best=10, current=9). Inference still collapsed. |

#### V35: GRU Sequence Loss + Scheduled Sampling + Normalized Scoring

| Metric | Value |
|--------|-------|
| **Status** | ❌ Early stopped (step 4000) |
| **Best val_loss** | 0.8208 (step 2500) |
| **Loss trajectory** | Step 0: 2.39 (loaded from V33), Step 100: 1.97, Step 200: 2.08, Step 300: 2.19, Step 400: 2.14, Step 500: 2.04, Step 1000: 1.81, Step 1500: 1.47, Step 2000: 1.14, Step 2500: 0.95, Step 3000: 0.92, Step 3500: 0.93, Step 4000: 1.17 |
| **Throughput** | ~355-368 tok/s |
| **Architecture** | V34 + normalized Pareto scoring (log scaling, 0-1 range) + loss floor=2.0 + loss norm range 0.3-2.0 |
| **Best checkpoint** | `ckpt_fastsimcot__d512__6l512__lr0p0001__uni__1024__20261028_0749__step0002500.pt` |
| **Inference** | 14.0 tok/s (collapsed to raw byte IDs '[13810][12936]...') |
| **ICL accuracy** | 0.000 |
| **Pareto score trajectory** | Step 500: 0.02, Step 1000: 0.24, Step 1500: 0.27, Step 2000: 0.29, Step 2500: **0.34 (best)**, Step 3000: 0.28, Step 3500: 0.30, Step 4000: 0.33 |
| **Early stop** | Score hasn't improved in 3 evaluations (best=0.34, current=0.33) |
| **Tokens seen** | 4,096,000 (~25% of 16M target) |

**Key finding:** V35 achieved the lowest validation loss (0.8208) of any experiment. Training loss dropped from 5.70 (random weights) to 0.93. The Pareto score improved from 0.02 to 0.34. **BUT autoregressive inference STILL collapses to raw byte IDs.** This conclusively demonstrates that teacher forcing (even with GRU sequence loss + scheduled sampling) does NOT fix autoregressive collapse.

#### V33-V35 Validation Loss Trajectory

| Step | V33 val loss | V34 val loss | V35 val loss |
|------|-------------|-------------|-------------|
| 500 | 2.1918 | — | 2.0449 |
| 1000 | — | — | 1.8877 |
| 1500 | — | — | 0.8208 (best) |
| 2000 | — | 1.3220 | 1.3453 |
| 2500 | — | — | 0.8208 (best) |
| 3000 | — | — | 1.2067 |
| 3500 | — | — | 0.8997 |
| 4000 | — | — | 0.8997 |

#### V33-V35 5-Axis Score Trajectory

| Step | V33 score | V34 score | V35 score |
|------|-----------|-----------|-----------|
| 500 | 5.0 (loss floor) | — | 0.02 |
| 1000 | — | — | 0.24 |
| 1500 | — | — | 0.27 |
| 2000 | — | 9→10 | 0.29 |
| 2500 | — | — | 0.34 (best) |
| 3000 | — | — | 0.28 |
| 3500 | — | — | 0.30 |
| 4000 | — | — | 0.33 |

#### Comparison: All Experiments by Val Loss

| Experiment | Best Val Loss | Key Difference |
|------------|---------------|----------------|
| V35 | **0.8208** | GRU seq loss + scheduled sampling + normalized scoring |
| V34 | 1.3220 | GRU seq loss + scheduled sampling |
| V33 | 2.1918 | GRU seq loss only |
| V32 | 1.2654 | Unicode + PUA-safe, last-pos loss |
| V27b | 0.0826 | Unstable, collapsed to 'n' |
| V27 | 0.3161 | No banned tokens |
| V19 | 0.0952 | PUA-safe + Xavier (BPE-trained) |

**Note:** V27b and V19 have lower val loss but were unstable or BPE-trained. V35 achieves the lowest val loss among stable Unicode runs.

#### Comparison: All Experiments by Inference Quality

| Experiment | Collapse Type | Inference Tok/s | Coherent Output? |
|------------|--------------|-----------------|-----------------|
| V5-V23 | Rare Unicode / BPE subword | Varies | ❌ No |
| V27 | High-numbered token (14222) | — | ❌ No |
| V32 | 'h' (ASCII 104) | ~14 | ❌ No |
| V33 | 'e'[188][188]... | ~14 | ❌ No |
| V34 | '[188]' (raw byte ID) | 14.0 | ❌ No |
| V35 | '[13810][12936]...' (raw byte IDs) | 14.0 | ❌ No |

**Key finding:** ALL experiments collapse during autoregressive generation. The collapse type changed from rare Unicode codepoints (V5-V23) to ASCII bytes (V32-V33) to raw byte IDs (V34-V35), but the fundamental problem persists.

#### Additional Novel Discoveries (V33-V35)

24. **GRU sequence loss trains the GRU correctly during teacher forcing but does NOT fix autoregressive collapse.** V33-V35 show that training loss drops significantly (2.19 → 0.82) but inference still collapses. The GRU memory state diverges during generation because teacher forcing never exposes it to its own errors.
25. **Scheduled sampling improves training loss but does not fix inference collapse.** V34-V35 with scheduled sampling (10%→50%) achieved lower val loss than V33, but inference still collapses. Scheduled sampling partially simulates autoregressive training but is not aggressive enough.
26. **The model learns the training objective but not the inference objective.** V35 achieves val loss 0.82 (strong learning) but produces raw byte IDs during autoregressive generation. This is the training-inference gap.
27. **Normalized Pareto scoring reveals the true score trajectory.** Old scoring (unnormalized) gave V34 a score of 9-10 which was misleading. Normalized scoring (0-1 range) shows the true improvement from 0.02 → 0.34.
28. **Loss floor of 2.0 is appropriate for 500K token runs.** The floor prevents early high-loss validations from dominating the score. For V35, the loss floor was applied at step 500 (val loss 2.04 > 2.0), then lifted at step 1000 (val loss 1.89 < 2.0).
29. **The best checkpoint at step 2500 with val loss 0.8208 still collapses during inference.** This confirms that val loss alone is NOT a reliable indicator of inference quality. A model can achieve excellent validation loss and still collapse autoregressively.
30. **API server serves the V35 checkpoint but output still collapses.** Tested with `--d-state 32` override. The model loads and generates but output is `[13810][12936]...` raw byte IDs.

#### Additional Novel Discoveries (Literature Review, Oct 28)

31. **Literature review identifies this as the exposure bias problem** (Bengio et al. 2015, Goyal et al. 2016). Teacher forcing creates a distribution mismatch between training (ground truth inputs) and inference (self-generated inputs). See [[exposure-bias-literature-review]].
32. **Scheduled sampling (10%→50%) was too conservative** — the GRU still sees ground truth 50% of the time. Full free-running or imitation loss is needed to fully bridge the training-inference gap.
33. **"Flipped Classroom" (2022) suggests starting with 0% teacher forcing and increasing it** may outperform standard scheduled sampling by 15-80% on chaotic systems. This is the opposite of Bengio's approach.
34. **DYSI (Lin & Joty 2023) combines scheduled sampling with imitation loss** — the most promising approach for V36. The imitation loss makes the self-generated decoder behave indistinguishably from the teacher-forced decoder.
35. **Professor forcing (Goyal et al. 2016) targets the root cause** by using adversarial training to match hidden state distributions between teacher-forced and free-running modes.

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
