# V1Model Autoregressive Collapse — Diagnosis Report

## Summary

The V1Model architecture (mixed SWA/Linear attention, 19M params, d=256, 6 layers) fails to generate coherent text during autoregressive inference, regardless of tokenizer type (Unicode or AMX BPE). The model produces random tokens during generation, even though it generates coherent text during teacher-forced training snapshots.

## Experiments Conducted

### Experiment 1: V1Model + Unicode Tokenizer (steps 0-1290)
- **Training loss:** Decreased from 10.0 to 1.35 (positive, decreasing)
- **Inference output:** Collapsed to `[10502][10502]...` (PUA token) or "tttttt..."
- **Val loss:** 1.88 at step 750
- **ICL accuracy:** 0% on reverse/sum tasks
- **Conclusion:** Random token collapse with Unicode tokenizer

### Experiment 2: V1Model + AMX BPE Tokenizer (steps 0-1750)
- **Training loss:** Decreased from 10.0 to 3.05 (positive, decreasing)
- **Inference output:** Collapsed to "6 6 6...", "deli deli...", "movies movies..." (frequent tokens)
- **Val loss:** 3.05 at step 1500 (best), then increased to 3.45 (overfitting)
- **ICL accuracy:** 0% on reverse/sum tasks
- **Coherent generation:** Yes at step 300 (generated "We need to find two whole numbers...")
- **Conclusion:** Exposure bias collapse to frequent tokens

### Experiment 3: V1Model + Pure Linear Attention (steps 0-750)
- **Training loss:** Decreased to 6.38
- **Inference output:** Collapsed to `[7213]`
- **Conclusion:** Pure linear attention also fails

### Experiment 4: SimCoT + Last-Position Loss
- **Inference output:** Collapsed to `[5092]`
- **Conclusion:** Last-position-only training universally fails for autoregressive generation

### Experiment 5: FastSimCoT Checkpoints (all)
- **Inference output:** Collapsed to `[4673]`
- **Conclusion:** FastSimCoT also fails autoregressive generation

## Root Cause Analysis

### Primary Cause: Exposure Bias
The model is trained with teacher forcing (input = ground truth) but generates autoregressively (input = previous prediction). When the model makes an error during generation, that error propagates and causes a cascade of incorrect predictions. This is the classic exposure bias problem in sequence-to-sequence models.

### Secondary Cause: Vocabulary Size and Encoding
- **Unicode tokenizer:** 16,384 tokens, byte-level encoding. Each character is 1-4 tokens. The model has high ambiguity per token.
- **AMX BPE tokenizer:** 16,384 tokens, word-level encoding. Common words (like "the", "and", "6") are single tokens. The model collapses to these frequent tokens.
- **Both tokenizers have the same vocabulary size** (16,384), but different granularity. The BPE tokenizer prevents random PUA token collapse but reveals exposure bias collapse to frequent tokens.

### Why v0 amx works (user's claim)
The user claims v0 amx model works. However, no v0 checkpoint was found in the checkpoints directory. The user may be referring to a different model or a trained model outside this workspace.

### Model Capacity
The V1Model has 19M parameters (d=256, 6 layers, d_ff=640). This is very small for a reasoning model. The training data (LittleCurriculum-Chat, math subset) requires the model to:
1. Parse the problem
2. Generate step-by-step reasoning
3. Produce the correct answer

With only 19M parameters and 16k vocabulary, the model may not have enough capacity to learn this mapping.

## Key Findings

1. **Next-token loss alone does not prevent autoregressive collapse.** Despite correct next-token loss (positive, decreasing), the model still collapses during autoregressive generation.

2. **Token granularity matters.** AMX BPE prevents random PUA token collapse but reveals exposure bias collapse to frequent tokens.

3. **The model memorizes during training but cannot generalize.** The model generates coherent text during teacher-forced training snapshots but produces random tokens during autoregressive generation.

4. **Scheduled sampling was tested in previous experiments (V34/V35) and did not fix collapse.**

5. **The model is overfitting.** Val loss increased from 3.05 to 3.45, indicating the model is memorizing training data rather than generalizing.

## Recommendations

1. **Increase model size.** The current model (19M params) is too small. Try d=512 or d=768 with more layers.

2. **Use a larger tokenizer.** The AMX BPE tokenizer has 16,384 tokens, which is small. Consider using a 50k+ token vocabulary (e.g., the Nemotron tokenizer).

3. **Train for more steps.** The model has only been trained on 195M tokens (~0.14 epochs). It may need more training to learn the reasoning task.

4. **Implement scheduled sampling.** During training, randomly replace teacher-forced tokens with the model's own predictions. This bridges the gap between training and inference.

5. **Try curriculum learning.** Start with simpler tasks (arithmetic) and gradually increase complexity.

6. **Consider a different architecture.** The V1Model's mixed SWA/Linear attention may not be well-suited for autoregressive reasoning. Consider using standard Transformer architecture.

7. **Test with a simpler task.** Train on a small dataset (e.g., addition problems) to verify that the model can learn ANY pattern before scaling up.

## Files Modified

- `tinylab/catalog.py`: Added `Family("v1", "amx_bpe")`
- `tinylab/train/models.py`: Updated `build_v1` to handle AMX BPE tokenizer
- `tinylab/train/main.py`: Updated tokenizer check to allow V1 with AMX BPE
- `scripts/train_v1_bpe.py`: Rewritten for AMX BPE
- `tinylab/model/v1/core.py`: Fixed loss sign bug (spurious negative sign)

## Next Steps

The user should decide:
1. Should we continue training V1Model with more steps and larger size?
2. Should we try scheduled sampling?
3. Should we try a simpler task to verify the model can learn?
4. Should we switch to a different architecture?
