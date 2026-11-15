# Plan: Speed Up CompositionModel (l3 r3 w128 d128) Training & Inference

## Phase 0 — Source Review (Before Any Changes)

### 0.1 Current State Analysis

**Model:** CompositionModel, l3 r3 w128 d128
- 3 layers, 3 recursion rounds, width 128, dim 128
- Layer 0 = anchor (NoPE), layers 1-2 = looped SWA blocks
- ~128K params total (est: emb 128K + blocks + router + norm)
- Hardware: M4 Max (Apple Silicon, aarch64), 12 CPU cores
- PyTorch 2.8.0, CPU-only, AMX=True (but M4 Max does not have AMX — that flag is Intel-only)
**Currently 25k–68k tok/s training, 12–26 tok/s inference at 16k seq (from grid_metrics.jsonl)**

### 0.2 Hot Path Analysis

**Training loop (`loop.py`):**
- Each step: forward (body → loss) → backward → optimizer step
- Body does: embedding → layer0 (1x) → n_rounds(3) × looped_blocks(2) with MoR early-exit
- Each block: SWA attention (chunked, window=256) + GLU MLP (3× d_model × d_ff)
- Attention uses `F.scaled_dot_product_attention` with `enable_gqa=True`
- RoPE applied per-chunk (separate positions for cur/prev chunks)
- Document isolation adds `doc_ids` comparison per position (always-on)

**Inference loop (`loop.py` reasoning mode, lines 583-647):**
- Autoregressive: calls `body()` ONE TOKEN AT A TIME in a Python for loop
- Each token: full forward pass through all layers × all rounds
- This is the single biggest inference bottleneck — O(tokens × layers × rounds)
- Uses `_compiled_body_fn` if `--compile` is set, but still one-token-at-a-time

**Current compilation:**
- `torch.compile` wraps `compiled_loss` (body + loss) and `compiled_body` (body only)
- Mode: `reduce-overhead` (default)
- `dynamic=False` — only works for fixed-sequence-length runs
- The compile only covers the forward+loss path; backward is outside the compiled graph
- Reasoning mode uses `_compiled_body_fn` for each autoregressive step

### 0.3 Identified Bottlenecks (ranked by impact)

1. **Autoregressive inference loop** — one-token-at-a-time forward passes. No KV cache. Every step recomputes the entire sequence. This is the #1 inference bottleneck.
2. **Document isolation overhead** — `doc_ids()` called every forward pass, then compared position-by-position in SWA attention. This adds O(T²) per attention call.
3. **RoPE computed separately per chunk** — RoPE called twice per chunk (cur + prev positions). Could be fused.
4. **`torch.compile` mode** — `reduce-overhead` is suboptimal. `max-autotune` or `max-autotune-no-cudagraphs` would find better kernels for small models.
5. **No KV cache for training** — SWA attention only needs last `window` tokens, but the code recomputes everything each step.
6. **Gradient checkpointing adds overhead for small models** — for l3 r3 w128 d128 (tiny), checkpointing has more overhead than savings.
7. **M4 Max CPU not leveraging Apple Neural Engine** — PyTorch on CPU uses MKL, notANE.

---

## Phase 1 — Inference Speedup (KV Cache)

### 1.1 Add KV Cache to CompositionModel

**Goal:** Reduce inference from O(T²) to O(T) by caching K/V states.

**Changes:**
- Add `_kv_cache` dict to `CompositionModel` with per-round, per-block K/V storage
- Add `reset_cache()` method
- Add `body_with_cache(idx, mask, cache)` method that:
  - For new tokens: computes K/V, stores in cache
  - For extended sequences: appends to cache, uses cached K/V for positions beyond new tokens
  - SWA attention only needs the last `window` tokens of K/V (bounded cache)
- Modify `compiled_body` to use cache when present

**Trade-off:** Adds ~2 × rounds × n_looped × window × d_model bytes of cache memory. For l3 r3 w128 d128: 3 × 2 × 256 × 128 = ~480KB per sequence. Negligible.

**Expected speedup:** 5-10x for long sequences (T >> window). The attention becomes O(window) instead of O(T) per token.

### 1.2 Modify Reasoning Mode to Use Cache

**Changes:**
- In `_run_reasoning_step`, replace `model.body(generated_ids, None)` calls with cache-aware version
- Each new token only computes attention for the new position against cached K/V
- The autoregressive loop becomes O(1) per token instead of O(T)

**Expected speedup:** 10-20x for reasoning mode generation (which generates 16-80+ tokens autoregressively).

---

## Phase 2 — Training Speedup

### 2.1 Upgrade torch.compile Mode

**Changes:**
- In `enable_compile()`, change from `mode="reduce-overhead"` to:
  - `mode="max-autotune"` for training (finds best kernels for the workload)
  - Fallback to `mode="reduce-overhead"` if max-autotune fails (it takes longer to compile)
- Set `dynamic=True` for production runs that use varying sequence lengths
- For grid runs with fixed sequence lengths, keep `dynamic=False` for faster compilation

**Trade-off:** First compilation is slower (max-autotune benchmarks multiple kernels). But subsequent runs are faster. For grid runs, compile once then reuse checkpoints.

**Expected speedup:** 10-30% for training throughput.

### 2.2 Fuse RoPE into Attention

**Changes:**
- Move RoPE computation inside the SWA attention module (into `SlidingWindowAttention.forward`)
- RoPE is currently called in `swa.py` before the SDPA call, but the positions are computed separately for cur/prev chunks
- Fuse into a single kernel: `rope + linear + reshape + attention`

**Trade-off:** Adds complexity to the SWA module. The current separation is clean but generates extra tensors.

**Expected speedup:** 5-15% (small models benefit from fewer intermediate tensors).

### 2.3 Disable Document Isolation for Speed Runs

**Changes:**
- Add CLI flag `--no-doc-isolation` that sets `DOC_ISOLATION = False`
- Document isolation adds O(T²) comparison per attention call
- For speed benchmarks, it can be disabled (the +0.19 nat gain is measurable but small)

**Trade-off:** -0.19 nats loss in perplexity. Acceptable for speed runs, not for final models.

**Expected speedup:** 5-15% depending on sequence length.

### 2.4 Disable Gradient Checkpointing for Tiny Models

**Changes:**
- In `enable_compile()` or model init, auto-detect tiny models (params < 1M) and skip gradient checkpointing
- For l3 r3 w128 d128 (~128K params), checkpointing overhead > memory savings
- Remove `use_checkpointing` flag from body/loss calls for tiny models

**Trade-off:** Slightly more memory usage during training. For this model size, memory is not a constraint.

**Expected speedup:** 10-20% (checkpointing dispatch overhead dominates for tiny models).

### 2.5 Use `torch.set_float32_matmul_precision('high')`

**Changes:**
- Add to training script: `torch.set_float32_matmul_precision('high')`
- On Apple Silicon, this enables optimized GEMM paths

**Expected speedup:** 5-15% for matrix operations.

---

## Phase 3 — Inference Speedup (Additional)

### 3.1 Speculative Decoding for Reasoning Mode

**Changes:**
- For answer generation (argmax, not sampling), use draft-then-verify pattern
- Draft 2-3 tokens with a smaller "draft model" (or just copy previous token)
- Verify all 3 in one forward pass
- Accept or reject based on match

**Trade-off:** Complex to implement correctly. Only applies to answer generation (not thought generation which uses sampling).

**Expected speedup:** 1.5-2x for answer generation.

### 3.2 Precompile All Body Sizes

**Changes:**
- Before training starts, run `torch.compile` warmup for all sequence lengths in the grid
- This avoids per-run compilation overhead
- Store compiled graphs in checkpoint

**Expected speedup:** Eliminates 10-30s compilation overhead per run.

---

## Phase 4 — Measurement & Validation

### 4.1 Add Profiling Harness

**Changes:**
- Add `make bench-composition-speed` that runs the composition model at 1k/2k/4k/8k/16k
- Measures: training tok/s, inference tok/s, memory usage, compilation time
- Outputs results to wiki as a new benchmark page

### 4.2 Baseline Measurements

Run before any changes to establish baseline:
```
make train-production-reasoning-global-short MODEL=composition SEQ_LENS=1024,2048,4096,8192,16384
```

### 4.3 Verify No Accuracy Regression

- After each speedup change, run a short training (100 steps) and verify loss converges normally
- Check val_loss and ICL accuracy don't regress

---

## Implementation Order

1. **Phase 2.1** — torch.compile mode upgrade (lowest risk, easiest)
2. **Phase 2.4** — Disable checkpointing for tiny models (lowest risk)
3. **Phase 2.5** — matmul precision (one line, no risk)
4. **Phase 2.3** — Doc isolation flag (easy, documented trade-off)
5. **Phase 1.1** — KV cache (biggest win, most complex)
6. **Phase 1.2** — Reasoning mode cache integration
7. **Phase 2.2** — RoPE fusion (requires careful testing)
8. **Phase 3.1** — Speculative decoding (nice-to-have, deferred)
9. **Phase 3.2** — Precompile (convenience, not speed)

## Success Criteria

- Training throughput: 2x baseline (from 25k–68k tok/s to 50k–136k tok/s minimum)
- Inference throughput: 2x baseline (from 12–26 tok/s to 24–52 tok/s minimum)
- No accuracy regression (loss within 0.01 nats of baseline at same step count)
- All existing tests pass
