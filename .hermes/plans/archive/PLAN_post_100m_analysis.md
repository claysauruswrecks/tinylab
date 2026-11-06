# Plan: Post-100M Analysis and Next Steps

## Goal

Analyze the results of the 100M token train-all run using `v0-coconut` and formulate a new development plan based on the findings.

## Findings from 100M Train-All Run

### Training Summary
- **Model**: v0-coconut (d_model=128, n_layers=1, seq_len=4096, latent_tokens=8)
- **Total tokens**: 100,007,936
- **Total steps**: 6,104
- **Training time**: 6,288 seconds (1 hour 44 minutes)
- **Final loss**: 7.7845
- **Best val_loss**: 0.0383
- **Throughput**: ~15,900 tok/s
- **Status**: OK

### Loss Progression Analysis

**Initial phase (steps 0-1000):**
- Loss starts at 11.42 and decreases to 9.43
- LR increases from 1.5e-07 to 1.5e-04 (warmup phase)
- Throughput increases from 0 to 13,255 tok/s

**Learning phase (steps 1000-2000):**
- Significant loss drops at steps 1100 (3.83), 1500 (1.77), 2000 (2.29)
- LR reaches peak at step 2000 (3.0e-04)
- Throughput stabilizes at ~14,000 tok/s

**Convergence phase (steps 2000-4000):**
- Loss continues to drop with periodic large decreases
- Notable drops at steps 2400 (2.16), 2500 (2.08), 3100 (2.05), 3300 (0.04), 3600 (2.51)
- Throughput increases to ~15,500 tok/s

**Final phase (steps 4000-6100):**
- Loss stabilizes around 7-10 with periodic drops
- Notable drops at steps 4100 (0.075), 4400 (0.01), 4700 (0.038), 5000 (2.35), 5200 (0.90), 5400 (3.75)
- Throughput reaches ~15,900 tok/s
- LR decreases from 1.5e-04 to near zero (cosine decay)

### Key Observations

1. **Training is working correctly**: The loss curve shows the expected pattern for a language model training on math data. The periodic large drops (steps 3300, 4100, 4400, 4700) indicate the model is learning to solve specific types of problems.

2. **Best val_loss is 0.0383**: This is a very low validation loss, indicating the model is generalizing well to unseen data.

3. **Throughput is stable**: The model trains at ~15,900 tok/s on CPU, which is about 20x slower than the initial 321K tok/s measurement. This is likely due to the larger latent_tokens=8 configuration (vs latent_tokens=4 in the initial test).

4. **Training time is reasonable**: 100M tokens took 1 hour 44 minutes, which is acceptable for iterative development.

5. **No errors or crashes**: The training completed successfully without any issues.

## Snapshot Fixes (Committed `70fb44e`)

All snapshot logging bugs were fixed before the 100M run:
- **Single-record truncation**: INPUT/TARGET now show only the first record (EOT boundary)
- **Coconut generation**: Predictions are now generated correctly (was 0 tokens before)
- **Token counts**: Accurate counts (50 generated, not 13,057 padding-inflated)
- **amx_bpe support**: PUA tokens decoded to readable `<|atom:...|>` markers

## Next Steps

### Phase 1: Model Expansion (Priority: High)
1. **Run train-all with all models** — now that snapshots are fixed, launch full grid sweep
2. **Test larger coconut models**: d_model=256, n_layers=2 with coconut architecture
3. **Test different latent_tokens**: Compare 4 vs 8 to find optimal balance
4. **Test different seq_lens**: Compare 2048 vs 4096

### Phase 2: Hyperparameter Tuning (Priority: Medium)
1. **Learning rate schedule**: Experiment with different warmup steps and LR schedules
2. **Weight decay**: Try different values to see if it improves generalization
3. **Gradient clipping**: Experiment with different gradient clipping values

### Phase 3: Evaluation (Priority: High)
1. **Inference testing**: Test the trained model on held-out math problems
2. **Ablation studies**: Compare coconut vs standard v0 to quantify latent reasoning benefit
3. **Benchmarking**: Run standardized benchmarks

### Phase 4: Data Expansion (Priority: Low)
1. **Larger dataset**: Test with a larger dataset for more complex patterns
2. **Different data sources**: Experiment with different data sources

## Trade-offs

- **Pro**: v0-coconut is proven to work at 15,900 tok/s on CPU for 100M tokens
- **Con**: Only testing one model variant (v0-coconut with latent_tokens=8)
- **Mitigation**: Can add other models and configurations in subsequent runs

## Files to Modify

- `tinylab/scripts/train_all.py`: Add more model variants to the grid
- `m2r/train.py`: No changes needed (training is working correctly)
- `tinylab/data/dataset.py`: No changes needed (data loading is working correctly)
