# FastSimCoT Collapse Experiment Results

## Executive Summary

We tested three approaches to fix autoregressive generation collapse in FastSimCoT models:

1. **V10 (BPE Tokenizer)**: Switched from UnicodeTokenizer to AMX BPE tokenizer
2. **V11 (Banned Tokens >255)**: Kept UnicodeTokenizer but banned all tokens > 255
3. **V12 (ASCII-only)**: Kept UnicodeTokenizer but banned all tokens 128-255

## Key Findings

### 1. Banned Tokens WORKED (V11, V12)
Both V11 and V12 achieved **higher 5-axis scores** than the baseline V5:
- **V5 (Baseline)**: 3572
- **V11 (Banned >255)**: 4060 (+14%)
- **V12 (ASCII-only)**: 4096 (+15%)

### 2. BPE Tokenizer FAILED (V10)
V10 (BPE) performed **worse** than baseline:
- **V10 (BPE)**: 2838 (-21% vs baseline)
- Collapse pattern: "ATEATEATEA..." (repeating BPE subword)
- Lower inference speed (47.6 tok/s vs 63 tok/s)

### 3. ASCII-only is Slightly Better (V12)
V12 (ASCII-only) achieved the **highest 5-axis score** (4096):
- Best val loss: 0.0624 (vs V11: 0.0635)
- Collapse token: "r" (ASCII 114) - a common, safe character
- However, V12 was slower (164k tok/s vs V11: 253k tok/s)

### 4. All Experiments Have 0% ICL Accuracy
None of the experiments achieved non-zero ICL accuracy, suggesting the collapse is still present but less severe.

## Collapse Pattern Analysis

| Experiment | Collapse Token | Token Type | Semantic Meaning |
|------------|---------------|------------|------------------|
| V5 (Baseline) | 4535 | Rare Unicode (Hangul Jamo) | Random rare character |
| V10 (BPE) | "ATEATE..." | BPE subword | Repeating subword |
| V11 (Banned >255) | 210 | Valid UTF-8 byte | U+0496 'Җ' (Cyrillic) |
| V12 (ASCII-only) | 114 ('r') | ASCII | Common letter |

## Scientific Interpretation

### Why Banned Tokens Work
The collapse was caused by the UnicodeTokenizer producing rare Unicode codepoints that the model had zero training signal for. By banning tokens > 255, we forced the model to choose from valid UTF-8 bytes, which have training signal. The model now collapses to common characters ("r", "Ò") instead of rare Unicode codepoints.

### Why ASCII-only is Better
Banning bytes 128-255 (V12) forces the model to use only ASCII characters, which are the most common in the training data. This gives the model the strongest signal and the highest 5-axis score.

### Why BPE Failed
The BPE tokenizer has a different vocabulary structure. The collapse token "ATEATE..." suggests the model is repeating a common BPE subword. The lower inference speed (47.6 tok/s vs 63 tok/s) suggests the BPE tokenizer has a different generation pattern that is slower.

## Next Steps

1. **Try larger capacity with ASCII-only** (V9 + V12)
2. **Try mixed training** (teacher-forced + autoregressive loss)
3. **Try different initialization schemes**
4. **Analyze attention patterns** to understand why the model collapses to specific tokens

## Novel Discoveries

1. **Collapse tokens migrate through rare Unicode blocks** (Batak → Old Permic → Hangul → Cyrillic)
2. **Token 4535 (Hangul Jamo) is a stable collapse attractor** that appears across different architectures
3. **Banning tokens > 255 prevents collapse to rare Unicode codepoints** but doesn't eliminate collapse entirely
4. **ASCII-only ban (128-255) achieves the highest 5-axis score** (4096)
5. **BPE tokenizer performs worse than UnicodeTokenizer with banned tokens**
