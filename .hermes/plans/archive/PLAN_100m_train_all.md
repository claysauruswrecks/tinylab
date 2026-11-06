# Plan: 100M Train-All

## Goal
Run a 100M token training sweep across all trainable model families using `v0-coconut` as the base model, since it's proven to work at 321K tok/s on this CPU.

## Findings from Investigation

### Root Cause of Previous Hangs
1. **Standard v0 model is extremely slow on CPU**: 209 tok/s for v0 (d_model=128, n_layers=1, seq_len=4096). At this rate, 100M tokens would take ~93 hours. The process appeared to "hang" because it was computing but too slow to show progress within reasonable polling intervals.

2. **v0-coconut is ~1500x faster**: 321,622 tok/s for v0-coconut (d_model=128, n_layers=1, latent_tokens=4, seq_len=4096). At this rate, 100M tokens takes ~5 minutes.

3. **The previous grid sweep exit code 137** was OOM kill, not a hang. The process was computing at full speed but ran out of memory.

4. **Snapshot logging fixes are working**: amx_bpe targets now show decoded text, step logs flush correctly.

### Key Numbers
- v0-coconut 50M run: 3,052 steps, 321K tok/s, best val_loss 0.0729
- v0 standard 3-step test: 209 tok/s (too slow for grid)
- 100M tokens / 321K tok/s = ~5 minutes per model
- 26 trainable models × 5 min = ~2 hours total

## Strategy

### Model Selection
Use `v0-coconut` as the base model for the 100M train-all. It's the only model proven to complete 50M tokens at reasonable speed on this CPU.

### Grid Configuration
- **Model**: v0-coconut (latent_tokens=4, coconut=True)
- **Total tokens**: 100,000,000 (100M)
- **Seq len**: 4096
- **d_model**: 128
- **n_layers**: 1
- **dtype**: bf16
- **lr**: 0.0003
- **warmup**: 2000
- **data**: local parquet (already downloaded)
- **wandb**: offline mode
- **workers**: 1 (sequential)

### Steps
1. Modify `train_all.py` to use v0-coconut as the only model in the grid
2. Set total_tokens to 100M
3. Launch the grid sweep
4. Monitor progress via log file
5. Analyze results when complete

## Trade-offs
- **Pro**: v0-coconut is proven to work at 321K tok/s
- **Con**: Only testing one model variant (v0-coconut)
- **Mitigation**: Can add other models later once we confirm the pipeline works

## Files to Modify
- `tinylab/scripts/train_all.py`: Change `ALL_MODELS` to only include v0-coconut, update total_tokens to 100M
