# tinylab Falsification Suite Audit (K0–K10)

Audit of [claysauruswrecks/tinylab](https://github.com/claysauruswrecks/tinylab) commit [ffe54c67](https://github.com/claysauruswrecks/tinylab/commit/ffe54c67), re-checked against master at `59dc0f2` (Dec 27, 2026). The 10 commits between them change only the wiki and README; `falsification/` is unchanged, so every finding below still applies.

> **Hold the C/C++ port until these are fixed.** Every test from K0 to K10 trains and tests on tiny, repeated synthetic strings that overlap. 9 of the 11 tests also have model, context-index or verdict-logic bugs that flip or cancel their results.

## Summary

| Tests audited | Invalid verdicts | Reported PASS (unreliable) | Reported KILL (unreliable) |
|---|---|---|---|
| 11 | 11 / 11 | 6 | 5 |

## Re-run on 59dc0f2 (Dec 27, 2026)

- Train/test overlap (fraction of 32-byte test windows also seen in training) is 1.000 for every test. In K3–K10 the training and test bytes are identical: 237,000 bytes with only 35 distinct byte values.
- K0 scores 0.6222 bpb at every table size from 0.26 to 28 MiB. Real English with a hashed counting model scores about 1.77 bpb at 28 MiB.
- K1: window bpb about 7–8 with spikes around −7, caused by dividing by the wrong window length.
- K2 printed `VERDICT: KILL`, but `run_all.py` still logged `K2: PASSED`.
- K4 failed inside `run_all.py` with an ERROR (`No module named 'pydantic'`). Run on its own: memory 1.0356, net 3.9449 and hybrid 4.0962 bpb, so it reports KILL.

## Test-by-test audit

### K0: reported PASS (0.6222 bpb at 28 MiB)

File: `falsification/k0_memory_baseline.py`

**Bug:** generate_synthetic_text repeats two short strings (~500 B prose, ~250 B code) to fill 2 MB, so train and test are duplicates. Real English byte LM at 28 MiB is ~1.76 bpb.

**Fix:** Evaluate online on a real non-repeating corpus (e.g., War and Peace pg2600.txt or a held-out Nemotron slice) with no overlap between train and test.

### K1: reported KILL (No spike above avg)

File: `falsification/k1_count_cap_decay.py`

**Bug:** Tests max_contexts (table size) instead of per-slot count caps, freezes memory during eval past the switch, and produces only 121,400 bytes total (60,700 B eval). Dividing 1 window by window_bytes (1,048,576) makes window bpb ~17x smaller than avg_bpb, guaranteeing a negative spike.

**Fix:** Implement actual per-slot count halving at cap 60/120, keep memory.record active online across a real topic boundary (>4 MB each side), and divide each window's log-prob by its actual token count.

### K2: reported PASS (0.5387 bpb @ 13.7 KB vs 0.8507 @ 7.1 MB)

File: `falsification/k2_replay_vs_patch.py`

**Bug:** Three bugs: (1) repeats 10 short phrases; (2) inverted kill check (compression_ratio = patch/replay, sets inf when patch is worse, then kills on > 10.0); (3) never calls sys.exit(1) on kill, so run_all.py logged PASS despite printing VERDICT: KILL.

**Fix:** Use a real held-out corpus, check compression_ratio < 10.0 (or replay_bpb > patch_bpb * 1.05) for kill, and call sys.exit(1) when kill is True.

### K3: reported PASS (0.00e+00 drift; neural pass)

File: `falsification/k3_integer_phase.py`

**Bug:** Math wraparound check is fine, but the neural test trains on 237 KB of 9 repeated sentences (identical train/test) and neither Z256PhaseBlock nor FloatPhaseBlock mixes across time T. Both are token-independent bigram layers.

**Fix:** Add actual recurrent state across timesteps t = 0..T-1 (h_t = decay * rotate(h_{t-1}, delta_t) + Bx_t) and evaluate on a real non-repeating held-out split.

### K4: reported KILL (3.8824 bpb net; hybrid loses)

File: `falsification/k4_hybrid.py`

**Bug:** Three bugs: (1) train_model computes loss only on the single last byte logits[:, -1, :] (~624 single-byte steps total for a 952K-param Transformer), leaving the net near random; (2) HybridModel slices ctx = idx[b, t-order:t], which is off by 1 byte (missing idx[b, t]); (3) repeats 9 sentences so unshifted SimpleMemory memorizes them.

**Fix:** Compute cross-entropy across all T positions, fix memory context to idx[b, t-order+1:t+1] (ending at current input byte t), and run on real held-out text.

### K5: reported KILL (>0.03 bpb loss at 25% skip)

File: `falsification/k5_surprise_routing.py`

**Bug:** SimpleByteNet is a 1-byte MLP with zero sequence context, and memory lookup slices test[start+t-min(t,64):start+t], which is off by 1 byte (missing test[start+t] and empty at t=0), all on 9 repeated sentences.

**Fix:** Use a real sequence model from K4, fix memory slice to include test[start+t] (and carry context across chunk boundaries), and evaluate on real held-out text.

### K6: reported PASS (Within 0.0018 bpb of MLP)

File: `falsification/k6_kerr_channels.py`

**Bug:** Neither KerrLoopModel nor MLPBaseline has any sequence mixing across timesteps T. Both operate pointwise on each single byte embed(idx) on 237 KB of 9 repeated sentences, comparing two bigram tables.

**Fix:** Place KerrChannel inside an actual sequence model (e.g., replacing the FFN inside a shared causal attention or recurrence backbone) and compare on real held-out text.

### K7: reported PASS (Gap 0.0000 bpb)

File: `falsification/k7_z256_phases.py`

**Bug:** PhaseBlock applies a token-independent constant rotation to zero-initialized phases with zero mixing across T, on 237 KB of 9 repeated sentences. Any difference in phase rotation is absorbed by input_proj(x) on a bigram task.

**Fix:** Run Z256 STE quantization inside a real recurrent phase-state model across T on real held-out text.

### K8: reported KILL (0.0260 bpb worse than delta)

File: `falsification/k8_rotational_fast_weight.py`

**Bug:** Four bugs: (1) RotationalFastWeight.forward ignores self.lr (effective lr=1.0 vs delta's 0.01); (2) sets k = v = x[:, t, :] (autoencoding x_t -> x_t instead of key-value next-token storage); (3) mutates R.data permanently across sequences and eval without resetting; (4) runs on 9 repeated sentences.

**Fix:** Multiply A by self.lr in RotationalFastWeight, project separate keys/queries/values (storing past states to predict future tokens), reset fast weight R per sequence without in-place Parameter mutation, and test on real text.

### K9: reported PASS (Within 0.0126 bpb (78K vs 263K params))

File: `falsification/k9_spectral_genome.py`

**Bug:** Both SpectralGenomeModel and DenseBaseline are pointwise 1-byte models with zero sequence mixing across T, trained on 237 KB of 9 repeated sentences. A 1-byte bigram lookup needs very few parameters, masking capacity differences.

**Fix:** Parameterize linear layers inside a real sequence model (SWA or recurrent backbone) at matched stored-parameter budget on real held-out text.

### K10: reported KILL (-0.1299 bpb at 50% prune)

File: `falsification/k10_resonance_pruning.py`

**Bug:** Four bugs: (1) apply_pruning only zeroes omega and gamma, not B or to_d, so pruned modes still pass x_modes[:, t] straight to to_d; (2) pruned weights are not frozen during the 500 fine-tune steps so Adam revives them; (3) abs(energy_50_change) <= 0.03 killed a -0.1299 bpb improvement caused by 500 extra fine-tune steps; (4) forward uses real-only h_prev * cos(w) * g (dropping imaginary part) and energy multiplies every mode by the same scalar readout_sq.mean() instead of each mode's to_d norm.

**Fix:** Zero and mask mode columns in B and to_d (keep mask applied after every optimizer step), kill only on degradation (energy_50_change > 0.03, not abs), use actual complex oscillator state plus per-mode to_d weight norm, fix random seeds, and run on real held-out text.

## Four root bugs behind most invalid verdicts

### Data: Train/test memorization on tiny repeated strings (K0-K10)

K3-K10 repeat a 474-byte block 500x (237,000 bytes total, not 2 MB) and split it 50/50, making test an exact copy of train. K0 repeats two short blocks, yielding an impossible 0.6222 bpb on English. K1 generates only 121,400 bytes total despite asking for 4.25 MB.

### Models: Zero sequence mixing across timesteps T (K3, K5, K6, K7, K9)

Z256PhaseBlock, FloatPhaseBlock, KerrLoopModel, PhaseBlock, SpectralGenomeModel, SimpleByteNet, and their baselines never pass state from timestep t-1 to t. Every comparison only measures 1-byte bigram fitting, which explains K7's 0.0000 bpb gap and K6's 0.0018 bpb gap.

### Indexing: Off-by-one memory context slice (K4, K5)

At position t, predicting y[t] = token[t+1] requires context ending at idx[t]. Both HybridModel (idx[b, t-order:t]) and K5 (test[start+t-min(t,64):start+t]) stop at t-1, feeding the memory pathway a 1-byte-shifted context. K4 also trains the 952K-param Transformer on only logits[:, -1, :] (~624 single-token updates).

### Verdicts: Broken exit code, inverted ratios, and unmasked pruning (K1, K2, K8, K10)

K2 has inverted compression_ratio logic and never calls sys.exit(1), so run_all.py logged PASS even though K2 printed KILL. K1 divides a 60.7 KB window by 1,048,576 bytes. K8 drops self.lr in RotationalFastWeight and sets k = v = x_t. K10 never zeroes B/to_d or freezes pruned weights, and abs(change) <= 0.03 killed a -0.1299 bpb improvement.

## Exact context-index fix for K4 and K5

```python
# K4 (falsification/k4_hybrid.py) - HybridModel.forward:
# Bug: idx[b, t - order : t] omits current byte idx[b, t]
for t in range(T):
    if t + 1 >= self.memory.order:
        ctx = tuple(idx[b, t + 1 - self.memory.order : t + 1].tolist())
        mem_logits[b, t] = self.memory.predict_logits(ctx)
# K4 train_model - train on all T positions, not only logits[:, -1, :]:
loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
```

## Fastest clean fix order

1. Add a shared real-corpus loader: Create falsification/data.py that loads a real non-repeating byte corpus (e.g., Project Gutenberg pg2600.txt or a deterministic slice of cached Nemotron data) with disjoint train/test splits and a real two-domain split for K1.

2. Fix K0, K1, and K2 first (Phase 1 memory baselines): Verify K0 lands near ~1.7-1.9 bpb at 28 MiB on real English, implement true per-slot count halving + online eval + actual window length in K1, and fix K2's kill direction + sys.exit(1).

3. Fix K4 and K5 (hybrid and routing): Train K4 on all T tokens per chunk, fix the off-by-one context slice in both K4 and K5, and reuse the trained causal sequence model in K5 instead of a 1-byte MLP.

4. Add sequence recurrence/attention to K3, K6, K7, K9 and fix K8, K10: Give K3/K6/K7/K9 a shared causal sequence backbone so they test sequence modeling rather than bigrams; fix K8's missing self.lr, k/v split, and per-sequence reset; in K10 mask B/to_d permanently during fine-tuning, use signed degradation > 0.03, and use complex states with per-mode to_d norms.

5. Re-run run_all.py and only then pick C/C++ targets: Save falsification/results/*.json with fixed seeds and confirm the real PASS/KILL split before porting any mechanism to C/C++.

## Sources

- [Commit ffe54c67](https://github.com/claysauruswrecks/tinylab/commit/ffe54c67)
- [2026-12-27-falsification-suite-final-results.md](https://github.com/claysauruswrecks/tinylab/blob/master/wiki/research-logs/2026-12-27-falsification-suite-final-results.md)
