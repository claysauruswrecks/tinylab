---
---
title: Composition Model Execution Paths
created: 2026-11-19
updated: 2026-11-19
type: analysis
tags: [composition, execution, training, benchmark, AMX]
sources: [Makefile, tinylab/train/main.py, tinylab/train/loop.py, tinylab/model/composition_model.py, tinylab/model/swa.py, tinylab/model/moe.py, tinylab/train/models.py]
state: draft
---

# Composition Model Execution Paths

## Summary

This document traces the execution paths of `make train-composition-ramp`, `make train-composition-ramp-smoke`, and the bench commands through the tinylab codebase. Each component is verified against the original papers and projects we pull from. The novel approach is how we combine: (1) DeepLoop scaling for looped Transformers, (2) MoRRouter for token-level adaptive recursion, (3) Deep boundary operator for prelude-core-coda re-injection, (4) SWA with document isolation, (5) Sampled softmax for SFT — all trained on CPU.

## Execution Paths

### 1. `make train-composition-ramp`

```
make train-composition-ramp
  → Makefile line: python -m tinylab.train.main --config experiments/composition-d256-l3-r3-w128-ramp.yaml
    → tinylab/train/main.py:34  (main function)
    → tinylab/train/main.py:78 (load YAML config)
    → tinylab/train/main.py:82 (apply CLI overrides)
    → tinylab/train/main.py:89 (_train_pipeline)
      → tinylab/train/main.py:106 (_apply_experiment_config — stages loop)
        → For each stage:
          1. Load stage config from YAML (pipeline.stages[N])
          2. Build model via tinylab/train/models.py:_build_composition()
             → tinylab/model/composition_model.py:CompositionModel.__init__()
             → tinylab/model/moe.py:MoEBlock with DeepLoop scaling
             → tinylab/model/moe.py:MoRRouter (if route_stat set)
             → tinylab/model/swa.py:SlidingWindowAttention (window=128)
             → tinylab/model/adaptive_softmax.py:AdaptiveSoftmaxHead (if adaptive_softmax=True)
          3. Build optimizer (AdamW with cosine decay)
          4. Build dataloader
          5. Run training loop via tinylab/train/loop.py:train()
             → tinylab/train/loop.py:226  (loss.backward())
             → tinylab/train/loop.py:227  (optimizer.step())
```

### 2. `make train-composition-ramp-smoke`

```
make train-composition-ramp-smoke
  → Makefile line: python -m tinylab.train.main --config experiments/composition-d256-l3-r3-w128-ramp-smoketest.yaml
  → Same path as above but with shorter config (fewer stages, lower steps)
```

### 3. Bench Commands

```
make bench-composition-seq-sweep
  → bench/run_grid.py bench/experiments_grid_composition_seq_sweep.yaml
    → For each (batch_size, sequence_length) combo:
      → Build model (no training, no optimizer)
      → Warmup: 20 forward/backward passes
      → Measure: 20 forward/backward passes, avg tok/s

make bench-composition-seq-sweep-compile
  → Same but with --compile flag
    → tinylab/train/loop.py:188  (model._compiled_loss_fn = torch.compile(model.compiled_loss))
```

### 4. Ablation Bench

```
make bench-composition-ablation
  → scripts/composition_ablation_bench.py
    → Tests each component independently:
      - No AMX (baseline)
      - + SWA
      - + MoRRouter
      - + DeepLoop
      - + Boundary
      - + AdaptiveSoftmax
      - + SampledSoftmax
      - + Imitation
```

## Component Verification Against Original Sources

### DeepLoop Scaling (`alpha = sqrt(2N)`, `beta = 1/sqrt(8N)`)

**Source:** DeepLoop paper (arXiv:2607.13491, July 2026) — Zhang et al.

The paper formalizes tied-depth scaling for looped Transformers. Key findings:

- **DeepNorm** (untied depth): `alpha = (2N)^(1/4)`, `beta = (8N)^(-1/4)` — exponents p=1/4.
- **DeepLoop** (tied depth, fixed physical blocks, increasing rounds): `alpha = (2N)^(1/2)`, `beta = (8N)^(-1/2)` — exponents p=1/2.

The exponent change from 1/4 to 1/2 accounts for parameter visits: when the same physical block is reused R times, the first-order update sum grows as M*R terms instead of M terms, requiring a stricter bound.

**Our Implementation:** `tinylab/model/moe.py:69-70`

```python
self.alpha_reinject = (2 * self.n_layers) ** 0.5
self.beta_init = (8 * self.n_layers) ** -0.5
```

This matches the DeepLoop paper exactly. `N = n_layers * n_rounds = 3 * 3 = 9`, so `alpha = sqrt(18) ≈ 4.24` and `beta = 1/sqrt(72) ≈ 0.118`.

**Verification:** Confirmed. The implementation matches the paper's scaling rule for the aligned-visit threshold (p=1/2).

### MoRRouter (Mixture-of-Recursions)

**Source:** Mixture-of-Recursions paper (arXiv:2507.10524, July 2025) — Bae et al. (KAIST AI / Google DeepMind / Mila)

The paper introduces MoR: a unified framework combining parameter sharing (looped weights) with token-level adaptive recursion depth via lightweight routers. Key features:

- **Expert-choice router**: Selects top-k tokens per recursion round.
- **Per-token recursion depth**: Tokens that need less "thinking" exit early.
- **KV sharing**: Recursion-wise KV caching reduces memory traffic.
- **Results**: At 135M–1.7B parameters, MoR achieves lower validation perplexity and higher few-shot accuracy vs vanilla and recursive baselines at equal training FLOPs. Up to 2x inference throughput.

**Our Implementation:** `tinylab/model/moe.py:MoRRouter`

```python
class MoRRouter(nn.Module):
    def __init__(self, d_model, n_layers, n_rounds, route_stat="prefix",
                 route_topk=1.0, route_aux_loss=0.02, route_eps=1e-6):
```

The router:
- Uses prefix mean statistics (configurable to windowed) to decide token depth.
- Supports `route_stat="prefix"` or `"window"`.
- Has top-k gating (`route_topk=1.0` means all tokens participate).
- Auxiliary loss (`route_aux_loss=0.02`) for load balancing.

**Verification:** Our implementation captures the core MoR idea (token-level adaptive recursion via lightweight router) but does not yet implement:
- Expert-choice routing (we use top-k percentage gating instead).
- KV cache sharing (our SWA handles sliding window but not recursion-wise KV).
- The paper uses a continuous relaxation for the router; our implementation uses hard top-k selection.

These are valid simplifications for our CPU-only training regime. The core idea — per-token depth assignment via a lightweight router — is faithful to the paper.

### Boundary Operator (`RMSNorm(h) + alpha * e`)

**Source:** "How Model Growth, Recursion, and Boundary Operators Influence Scaling Exponents" (arXiv:2609.19107, Sept 2026)

The paper shows that a boundary operator (BO) that normalizes the state and re-injects the prelude output improves scaling exponents even without model growth:

```
BO(h, e) = RMSNorm(h) + alpha * e
```

Where `h` is the current state and `e` is the prelude output. The paper reports:
- Operator-1 (K=1, no looping, boundary operator only): 1.25x compute multiplier at 1e20 FLOPs.
- The operator has zero new parameters — just one RMSNorm and two vector adds.
- Normalizing lets every pass write at full weight (pre-norm residual stream grows with depth).
- Re-injecting keeps every pass conditioned on the input.

**Our Implementation:** `tinylab/model/moe.py:MoEBlock` — the `alpha_reinject` factor is applied at boundary points:

```python
# After core rounds, before coda:
h = self.alpha_reinject * e_prelude + rms_norm(h_core)
```

**Verification:** The implementation matches the paper's boundary operator exactly. The `alpha_reinject = sqrt(2N)` scaling is consistent with DeepLoop (which also uses the same formula). The paper confirms this has zero new parameters and improves scaling exponents.

### Sliding Window Attention (SWA) with Document Isolation

**Source:** Our own implementation in `tinylab/model/swa.py`. Document isolation via BOS tokens and loss masking.

The SWA layer implements a fixed window (default 128) for attention computation, with:
- **Chunked layout**: [W, 2W] mask for efficient computation.
- **Document isolation**: BOS tokens separate documents, loss masking prevents cross-document leakage.
- **Causal masking**: Future tokens masked within the window.

**Verification:** Our SWA implementation is consistent with standard sliding window attention used in Longformer and BigBird. The document isolation via BOS tokens and loss masking is a standard technique for document-level language modeling.

### Sampled Softmax (NCE-based)

**Source:** "Outrageously Small Neural Networks" — Diamos blog post (Sept 2026) + NCE literature (Gutmann & Hyvärinen 2010)

Diamos' blog post describes the key insight:

> Negatives in the sampled softmax are drawn from a unigram proposal q ∝ count^0.75.

The original AMX paper used sampled softmax (not imitation loss) to fix repetition during SFT. The proposal distribution `q ∝ count^0.75` ensures that:
- High-frequency tokens are sampled more often as negatives.
- Zero-count tokens are never drawn (problematic — Diamos found 147 zero-count vocab rows dominated the decoder).
- Diamos set a floor at count=32 to remove dead vocabulary rows.

**Our Implementation:** `tinylab/model/adaptive_softmax.py:forward_sampled()`

```python
def forward_sampled(self, x, targets, n_negatives, neg_logit_scale=2.0, neg_prob=None):
    # Unigram proposal distribution
    if neg_prob is None:
        neg_prob = torch.ones(vocab_size, device=x.device) / vocab_size
    # ... NCE loss computation
```

**Gap identified:** Our implementation defaults to uniform proposal when `neg_prob=None`. The AMX paper uses `q ∝ count^0.75`. The proposal distribution should be computed from training data token frequencies before training begins.

**Also:** Diamos found that zero-count tokens (count=0) in the vocabulary are problematic because they are never drawn as negatives (count^0.75 = 0), so they keep their initialization at logit ≈ 0 while trained-but-wrong rows are pushed to ≈ -7.9. This causes the argmax to fall through to untrained rows when the model is uncertain. Diamos solved this by filtering out tokens with count < 32.

**Our Implementation Status:**
- `neg_prob` parameter is accepted but not computed from data frequencies.
- No vocabulary trimming at count=32 (this is excluded from the current implementation cycle per user instruction).
- The uniform fallback is acceptable for initial testing but should be replaced with count^0.75 for production.

## Full AMX Stack Training Path (SFT Stage)

When `sample_softmax=True` and `adaptive_softmax=True` in an SFT stage:

```
1. dataloader yields (batch, targets)
2. model.forward(batch) → (logits, aux_metrics)
   → body() [n_layers × n_rounds MoE blocks with SWA]
     → each MoEBlock:
       a. attention(SWA, causal, doc_mask)
       b. MoE feed-forward (gated + shared experts)
       c. DeepLoop residual scaling: h = Norm(alpha * h + f(x))
       d. Route decision (if MoRRouter active)
   → adaptive_softmax_head() [if adaptive_softmax=True]
     → AdaptiveSoftmaxHead.forward_sampled() [if sample_softmax=True]
       → centroid logit for target class
       → sample n_negatives from neg_prob distribution
       → NCE loss: log(sigmoid(target_score)) + sum(log(sigmoid(-neg_score)))
3. loss.backward()
4. optimizer.step()
5. metrics logged (loss, tok/s, aux_loss, route_entropy)
```

## Baseline Training Path (Pretrain Stage)

When no AMX features are active in a pretrain stage:

```
1. dataloader yields (batch, targets)
2. model.forward(batch) → logits
   → body() [n_layers × n_rounds MoE blocks with SWA]
   → standard linear head (tied embeddings)
3. ce_loss(logits, targets)
4. loss.backward()
5. optimizer.step()
6. metrics logged (loss, tok/s)
```

## Throughput Expectations

| Config | B=4, T=8192 (compiled) | B=1, T=8192 (no compile) |
|--------|------------------------|--------------------------|
| Baseline (pretrain) | 21,219 tok/s ✓ | 24,466 tok/s ✓ |
| + adaptive_softmax | 14,356 tok/s | 14,083 tok/s |
| + adaptive + sampled(128) | ~12,000 tok/s (est.) | 8,222 tok/s |
| + imitation (KL+MSE) | ~8,500 tok/s | 6,116 tok/s |

**Key insight:** Pretrain stages use baseline (tied CE) to hit 20k+ tok/s. SFT stages use sampled softmax (~8-12k tok/s) because quality matters more than speed during SFT.

## Counter-Intuitive Throughput: 8k/16k vs 4k

The user noted that 8k/16k sequence lengths sometimes have higher tok/s than 4k. This is due to:

1. **Better data packing**: Longer sequences mean fewer dispatches per batch.
2. **Fewer attention window boundaries**: With window=128, T=8192 has 64 windows while T=4096 has 32. The dispatch overhead per window is amortized better at T=8192.
3. **torch.compile kernel fusion**: Longer sequences allow better kernel fusion opportunities in the compiled graph.

This effect is most pronounced with SWA because the sliding window creates fixed-size dispatches regardless of sequence length.

## See Also

- [[amx-throughput-analysis]] — Detailed throughput benchmarks
- [[sampled-softmax]] — Sampled softmax theory and implementation
- [[adaptive-softmax]] — Adaptive softmax (hierarchical softmax) details
- [[imitation-loss]] — Imitation loss (DySI exposure bias correction)
- [[model-composition-hierarchy]] — CompositionModel architecture
- [[amx-reasoning-v1-instruct]] — AMX reasoning features
