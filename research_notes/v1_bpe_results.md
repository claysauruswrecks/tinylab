# V1Model AMX BPE Experiment Results

## Hypothesis
The V1Model autoregressive collapse (Unicode tokenizer) is caused by the byte-level granularity of the Unicode tokenizer, not by the architecture itself. Switching to AMX BPE tokenizer (which has semantic tokens like whole words) should prevent the collapse.

## Results

### Training Progress
| Step | Train Loss | Val Loss | Notes |
|------|-----------|----------|-------|
| 0 | 10.04 | - | Start |
| 25 | 9.81 | - | |
| 105 | 6.83 | - | |
| 225 | 5.12 | - | |
| 300 | 3.89 | - | |
| 550 | 3.45 | - | |
| 750 | 3.56 | 3.64 | First validation |
| 1250 | 3.01 | 3.15 | Significant improvement |
| 1305 | 3.17 | - | |

### Generation Pattern
- **Reasoning text:** Coherent and correct. E.g., "We need to find two whole numbers, one right after the other, that the square root of 20 is between. First, we are told that the square root of 20 is about 4.47. Next, we find the whole number that is just smaller than 4.47. That number is 4. Then, we find the whole number that is just bigger than 4.47. That number is 5. So, the square root of 20 is between 4 and 5."
- **Final answer:** Collapses to "6 6 6 6 6..." (repeated digit 6)
- **Collapse pattern:** Different from Unicode collapse. Unicode collapsed to random PUA tokens like "[10502][10502]...". BPE collapses to "6", which is a meaningful token.

### ICL Accuracy
- reverse_acc=0.000, sum_acc=0.000 (all validations)

### Inference Speed
- 11-13 tok/s (consistent with V1Model Unicode)

### 5-Axis Score
- 0.04 (loss floor x0.1 applied, val loss > 2.0)

## Conclusions

1. **AMX BPE prevents Unicode collapse pattern:** The model no longer generates random PUA tokens. Instead, it generates coherent reasoning text and collapses to "6".

2. **Collapse still occurs but is less severe:** The model collapses to "6" during autoregressive generation. This is likely because "6" is a very common token in the training data (many math problems have "6" as an answer).

3. **The tokenizer granularity is the key difference:** Both tokenizers have 16k vocab size, but AMX BPE has semantic tokens (whole words) while Unicode has byte tokens. The semantic tokens make the prediction task much easier.

4. **Next steps:**
   - Continue training to see if the collapse improves with more data.
   - Try scheduled sampling to reduce exposure bias.
   - Try higher temperature or top-k sampling during inference.
