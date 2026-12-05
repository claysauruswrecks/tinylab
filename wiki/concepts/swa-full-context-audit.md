---
title: Nemotron Top Plan — SWA Full-Context Audit + Research Update
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [nemotron, simcot, swa, context-extension, architecture-audit, codi, v0, v1, yaRN, swan]
sources: [plans/simcot-nemotron-full-pipeline.md, tinylab/model/swa.py, tinylab/model/v1/banded_swa.py, tinylab/model/simcot_model.py, tinylab/model/codi_model.py, tinylab/config.py, tinylab/train/models.py]
related: [sliding-window-attention, banded-swa, context-window-extension, m2r-architecture, m2r-500m-grid-results, swan-architecture, l2a-conditional-memory-access, yarn, native-hybrid-attention]
state: current
---
---

# Nemotron Top Plan — SWA Full-Context Audit + Research Update

## Executive Summary

**Bottom line: Our SWA-only implementations CANNOT attend to full context length natively.** They are bounded by `window` (typically 256 or 512). This is by design — SWA explicitly masks out all tokens beyond the window. However, several of our architectures have mechanisms that partially compensate.

The key question is not "can they attend to full context?" (the answer is no) but "does the architecture still preserve long-range information through other mechanisms?"

## Architecture-by-Architecture Audit

### 1. SimCoT (simcot / simcot-allswa) — 100% SWA + GRU Memory

**Layers:** n_layers encoder (SWA) + n_layers decoder (SWA), both use `Block(c, "swa")`
**Window:** `c.window` (default 256)
**GRU memory:** `d_mem=16` (configurable)

**How it works:**
1. Encoder processes full sequence through SWA blocks → last hidden state `[B, d_model]`
2. Decoder iterates on single-token hidden through SWA blocks
3. GRU cell accumulates a global state `m` (16-dim vector) across decoder steps

**Full-context capability: PARTIAL**

- The encoder is pure SWA — it can only see back `window` positions from each token
- The GRU memory `d_mem=16` acts as a recurrent summary (similar to linear attention's KV state)
- The GRU is updated from the decoder's hidden state, which itself is SWA-bounded
- **Result:** The GRU state is a compressed summary of the decoder's view (which is SWA-bounded). It does NOT capture information from beyond the encoder's window.

**Gap:** If the encoder processes a 2048-token sequence with window=256, only the last 256 tokens are directly attended. The encoder's last hidden state comes from position 2047, which only sees positions 1792–2047. Tokens before 1792 are lost unless they propagated through the GRU during encoder processing.

**But:** The encoder blocks are chained — each block's output feeds the next. The first block sees 256 tokens back, the second block sees the output of block 1 (which already compressed earlier context through its own SWA), etc. After 3+ encoder layers, there is implicit compression of earlier context through the residual chain. This is NOT the same as full attention, but it is not nothing.

**Verdict:** SimCoT preserves some long-range information through the GRU + encoder depth, but it is NOT full-context. For 2048-seq with w=256, tokens before position ~1536 are severely degraded.

### 2. Codi (codi) — 100% SWA + Latent Chain

**Layers:** n_layers encoder (SWA) + n_layers decoder (SWA)
**Window:** `c.window` (default 256)
**Latent tokens:** `latent_tokens=1` (default)
**Discovery head:** `Linear(d_model, vocab_size)`

**How it works:**
1. Encoder processes full sequence through SWA blocks → last hidden state
2. Decoder iterates `latent_tokens` times on single-token hidden
3. Discovery head predicts vocab distribution at each latent step
4. Final loss = CE(latent) + λ * CE(discovery)

**Full-context capability: POOR**

- Same SWA limitation as SimCoT
- No recurrent memory (no GRU, no KV cache)
- The latent chain is purely decoder-side — it processes a single-token hidden state through SWA blocks (seq_len=1 per step)
- **Critical gap:** With `latent_tokens=1`, there is only one decoder pass. The latent token is generated from the encoder's last hidden state, which is SWA-bounded.

**Verdict:** Codi with `latent_tokens=1` is the weakest for long context. It has no recurrent state and no attention over the full sequence. It is essentially a SWA encoder + one-step decoder.

### 3. Composition — 100% SWA + MoR + DeepLoop

**Layers:** n_layers (all SWA) + MoR (Mixture of Receptors) + DeepLoop
**Window:** `c.window`
**DeepLoop:** Recurrent loop within each layer

**Full-context capability: MODERATE**

- DeepLoop provides a recurrent state within each layer (similar to GRU in SimCoT)
- This recurrent state accumulates across loop iterations R
- MoR routes tokens to different attention heads
- The DeepLoop state provides a form of global context that is NOT bounded by window

**Verdict:** Better than SimCoT/Codi for long context because DeepLoop provides recurrent state at every layer, not just at the decoder level.

### 4. V0 (standard) — 50% SWA / 50% Linear

**Layers:** `[lin, swa, swa, lin, swa, lin]` (3 SWA + 3 Linear)
**Window:** `c.window=256`
**Linear attention:** `d_state=32`

**Full-context capability: MODERATE**

- 3 of 6 layers are linear attention — these are already length-agnostic
- Linear attention maintains a KV state that accumulates over the full sequence
- SWA layers are still window-bounded
- **Result:** Information from beyond the window can flow through the linear layers' KV state

**Verdict:** V0 is better positioned than SimCoT/Codi for long context because the linear layers provide a global state channel. However, the SWA layers still create bottlenecks.

### 5. V1 — 50% BandedSWA / 50% Vectorized Linear

**Layers:** Same pattern as V0 but with banded SWA + vectorized linear
**Same architecture as V0**

**Full-context capability: MODERATE** (same as V0)

## The Core Problem

Every SWA implementation in our codebase has this pattern:

```python
# swa.py line 155
W = min(c.window, T)

# banded_swa.py line 72
W = min(c.window, T)
```

The window `W` is capped at `c.window` (default 256). When `T > W`, positions beyond `W` are masked out. This is not a bug — it is the fundamental design of SWA.

**RoPE does not fix this.** RoPE provides positional encoding, but the attention mask still restricts which keys can be attended. RoPE angles beyond the training length become meaningless, but even with perfect RoPE (e.g., NTK scaling), the mask still blocks attention.

## What the 2025–2026 Frontier Says

Verified via web research 2026-11-01:

1. **SWA alone cannot attend to full context.** This is a mathematical fact of the banded mask.

2. **SWA + global mechanism is the Pareto frontier.** The consensus is:
   - **NoPE layers** (SWAN, EMNLP 2025, arXiv 2504.08719): Full attention without RoPE handles long-range. Best pattern: 1 NoPE + 3 SWA-RoPE (1:3 ratio). Achieves 16× context extrapolation. NoPE layers develop more robust positional representations when interleaved with SWA-RoPE (not in isolation).
   - **Linear attention** (V0, V1): KV state provides global channel.
   - **Recurrent state** (SimCoT GRU, Composition DeepLoop): Compressed global summary.
   - **Token-wise routing** (L2A, SwiAttn): Most tokens use SWA, complex ones use FA.
   - **Periodic skips** (pi-Attention): Deterministic long-range fetches.
   - **Segment compression** (SCOUT): Compress tokens into checkpoints.

3. **YaRN** (ICLR 2024): State-of-the-art RoPE extension. Combines NTK-by-parts interpolation with temperature scaling on attention logits. Coling 2025 confirms: preserves attention patterns at pretrained length (JS divergence ≈ 0), extrapolates 4K→62K with better perplexity stability than NTK-Aware, needs no empirical base selection. **Our implementation confirmed correct** — `rope_with_ntk_by_parts()` matches the paper's ramp function γ(r), `yarn_temp` routing matches the "length scaling trick", and `yarn_mode` correctly separates NTK vs NTK-by-parts.

4. **SWAA** (Dec 2025): Sliding Window Attention Adaptation toolkit. Confirms SWA alone collapses; needs either FA decode, interleaved FA/SWA layers, or fine-tuning.

5. **NHA** (ACL 2026): Native Hybrid Attention. Single layer type, window size controls behavior from linear to full attention. Still early research.

6. **Large Window Laziness:** Larger SWA windows delay retrieval head formation. Our w=256 is small enough that retrieval heads may form in later layers, but the information must already be in the window.

## Recommendations

### Immediate (no code changes)

1. **Accept the limitation.** For pretrain on 2048-seq with w=256, the model sees ~12.5% of each position's context. This is known and documented. The training curriculum and data format should account for this.

2. **Monitor encoder depth.** With n_layers=3 encoder blocks, each block compresses context further. The 3rd encoder block's last hidden state only sees ~256 tokens of the original sequence directly. The GRU (SimCoT) and DeepLoop (Composition) help but do not fully compensate.

### Short-term (code changes)

3. **Increase window size.** If sequence length is 2048, a window of 512 or 1024 would capture 25-50% of each position's context. This is the highest-leverage change. The cost is O(T·W) instead of O(T·256), but at d_model=256 this is still manageable.

4. **Apply YaRN** (not basic NTK-Aware). YaRN (ICLR 2024) is the state-of-the-art RoPE extension. It combines NTK-by-parts interpolation with temperature scaling on attention logits. Coling 2025 confirms: YaRN preserves attention patterns at pretrained length (JS divergence ≈ 0), extrapolates 4K→62K with better perplexity stability than NTK-Aware, and needs no empirical base selection.

5. **Add a NoPE layer.** Following SWAN (EMNLP 2025, arXiv 2504.08719), adding one full-attention layer without RoPE at the top of the encoder would provide long-range access. SWAN's best pattern is 1 NoPE + 3 SWA-RoPE (1:3 ratio), achieving 16× context extrapolation baseline, 32× with log scaling, and 64× on RULER. NoPE layers develop more robust positional representations when interleaved with SWA-RoPE (not in isolation).

### Medium-term (architectural changes)

6. **Consider NHA (Native Hybrid Attention).** ACL 2026 shows a single layer type with one hyperparameter (window size) can smoothly transition between linear and full attention. This could replace our mixed SWA+Linear design.

7. **Add a KV cache for inference.** For autoregressive generation, a KV cache (like linear attention) would allow the decoder to attend to the full encoder output, even if the encoder itself was SWA-bounded.

## Consolidated Plan

The consolidated plan is at `.hermes/plans/nemotron-pipeline-top-models.md` and covers:
- Phase 1: Fix `compiled_loss` bug + add YaRN + NoPE layers + retrain top models
- Phase 2: Pretrain on 8.4B Nemotron dataset (composition, codi, simcot)
- Phase 3: SFT on Nemotron-SFT-Math + OpenCodeReasoning
- Phase 4: Post (RL alignment)
- Phase 5: Handoff + OSS release

## Summary Table

| Model | SWA Layers | Global Mechanism | Full Context? | Long-Range Quality |
|-------|-----------|-----------------|--------------|-------------------|
| SimCoT | 100% | GRU (d_mem=16) | No | Moderate (via depth+GRU) |
| Codi | 100% | None (latent=1) | No | Poor |
| Composition | 100% | DeepLoop + MoR | No | Moderate |
| V0 | 50% | Linear KV (d_state=32) | No | Moderate |
| V1 | 50% | Linear KV (banded) | No | Moderate |

**None of our models attend to full context natively.** The best we have is V0 and Composition, which have partial global channels through linear attention and DeepLoop respectively.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
