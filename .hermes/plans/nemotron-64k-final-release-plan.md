---
title: Nemotron 64k Final Release Plan
description: Complete training pipeline for improved m2r model with 64k context
created: 2026-11-12
status: draft
---

# Nemotron 64k Final Release Plan

## Overview

Build a final release model that improves on `amx-reasoning-v1-instruct` (m2r) with:

- **Architecture**: CompositionModel (latest revision) with l3, r3, w128, d128
- **Context window**: 64k (up from 16k)
- **Training speed**: faster than previous m2r runs
- **Datasets**: Nemotron-Specialized-v1.1 (pretrain) + Nemotron-SFT-Math-v4 + OpenCodeReasoning (SFT)
- **Tokenizer**: UnicodeTokenizer with PUA-safe special tokens
- **Token ban**: PUA-safe blacklist (preserves special token bytes 128-142, 176, 243)

Inspired by the AMX paper/blogpost:

- 4.91B Nemotron pretrain tokens → teacher-forced top-1 43.4%
- Instruction SFT: 250M tokens → stop-on-EOT 0%→52.5%
- QA SFT: 250M tokens → 25% DROP EM
- Vocab mask: 800 banned tokens (count < 32) at decode time
- Sampled softmax: 128 negatives, unigram proposal, recluster every 500 steps
- doc_isolation=true for packed documents

## Architecture

### CompositionModel Configuration

The CompositionModel (from `tinylab/model/composition_model.py`) implements Sandwich + MoR + DeepLoop:

- **Layer 0**: fixed anchor block (never looped) — processes once
- **Layers 1..N-1**: looped blocks, processed n_rounds times
- **MoR**: per-token recursion depth gating via MoRRouter
- **DeepLoop**: alpha = sqrt(2N) skip scaling, beta = 1/sqrt(8N) re-injection
- **Router**: depth assigned ONCE, per-token early exit, early break when all frozen

### Target Config (l3, r3, w128, d128)

From `tinylab/config.py` defaults and CompositionModel constraints:

```python
ModelConfig(
    d_model=128,           # w128 — hidden dimension
    n_layers=3,            # l3 — minimum for CompositionModel (assert n_layers >= 3)
    layer_types=("swa", "swa", "swa"),  # all SWA for composition model
    q_heads=2,             # from AMX config
    d_head=64,             # 128/2 = 64
    kv_heads=1,            # from AMX config
    window=256,            # SWA window
    d_state=32,            # LinearAttention state dim
    d_ff=512,              # 4 * d_model
    vocab_size=16384,      # UnicodeTokenizer default
    rms_eps=1e-6,
    rope_base=10000.0,
    readout="tied",        # tied embedding readout (AMX style)
    logit_bias="none",
    act="relu2",           # AMX preferred activation
    n_experts=0,           # no MoE for this config
)
```

### Why This Config

- **d_model=128**: smallest useful hidden dim for 64k context. AMX used 256 at 4k context; we increase context 16x but decrease model width 2x. The CompositionModel's MoR pattern compensates — deeper tokens get more computation, so we trade width for recursive depth.
- **n_layers=3**: minimum for CompositionModel. Layer 0 is anchor, layers 1-2 are looped 3 times = 6 effective depths. Matches AMX principle: "one layer type, one rule, no per-config list."
- **n_rounds=3**: each of the 2 looped blocks processes 3 times. Total unrolled depth = 2 × 3 = 6. alpha = sqrt(2 × 6) = 3.46, beta = 1/sqrt(8 × 6) = 0.144.
- **window=256**: AMX's SWA window. At 64k context, this is the bottleneck for attention. We handle this via CompositionModel's early-exit (tokens with depth <= round_i skip attention entirely).
- **tied readout**: AMX's preferred readout. Enables copy circuit formation (induction heads form readily). Factorized head competes with language modelling for embedding capacity.
- **No MoE**: At d_model=128, MoE would be overparameterized. AMX used MoE at d_model=256 with 6 layers.

### Tokenizer + Special Tokens

- **Tokenizer**: UnicodeTokenizer (not BPE). Special tokens map to PUA code points in SPUA-A block (U+F0000–U+FFFFD).
- **Special tokens** (from `tinylab/data/special_tokens.py`):
  - `turn:user` (0xF0000), `turn:assistant` (0xF0001)
  - `reasoning:start` (0xF0002), `reasoning:end` (0xF0003)
  - `final:start` (0xF0008), `final:end` (0xF0009)
  - `eot` (0xF000A)
  - `think` (0xF000B), `/think` (0xF000C), `answer` (0xF000D), `/answer` (0xF000E)
- **PUA-safe ban**: `banned_tokens="pua-safe"` — preserves special token bytes 128-142, 176, 243. These bytes encode the PUA special tokens. Banning everything else (256-16383) prevents the model from generating tokens it cannot represent in our tokenizer.

### Context Window Strategy (64k)

The AMX paper used seq_len=4096. We target 64k. This changes several things:

1. **SWA window stays at 256**: Full attention at 64k would be O(n²) = 4B operations per token. SWA with window=256 keeps it O(n × w) = 32k per token.
2. **CompositionModel early-exit**: At round 0, only tokens with depth > 0 process. At round 1, only depth > 1. At round 2, only depth > 2. This means most tokens skip most rounds, dramatically reducing actual compute.
3. **doc_isolation=true**: Pack multiple documents into one sequence. Each document gets its own doc_id. SWA window only sees within the same document. Prevents cross-document leakage.
4. **seq_len parameter**: The `tokens_per_step` stays at 16384 (AMX's throughput optimum), but we set `seq_length` to 65536 in the data pipeline. Each batch is fewer sequences but longer ones.

### Training Speed Strategy

From AMX paper: 16,384 tokens/step is MLX's measured throughput optimum. On our stack:

1. **torch.compile**: Compile the full forward+loss path. The AMX paper got 1.44x speedup from `mx.compile`; PyTorch's `torch.compile` (mode="reduce-overhead") should give similar gains.
2. **CompositionModel early-exit**: Average token processes 1.5-2.0 rounds (not all 3), cutting SWA+MLP compute by 33-50%.
3. **SWA window=256**: Keeps attention O(n×w) instead of O(n²).
4. **bfloat16**: Same dtype as AMX. No explicit casting needed.
5. **Gradient checkpointing**: Enable for memory efficiency at 64k context.
6. **No MoE**: Eliminates the router top-k computation and expert bank management.

## Training Pipeline

### Stage 1: Pretrain

**Dataset**: `nvidia/Nemotron-Pretraining-Specialized-v1.1` (4 configs)

| Config | Tokens | Parquet Files |
|--------|--------|---------------|
| Formal-Logic | ~0.5GB | 2 |
| Economics | ~0.4GB | 2 |
| Multiple-Choice | ~2.3GB | 13 |
| Unconditional-Algorithmic | ~0.7GB | 2 |

Total: ~4.3B tokens, ~4.5M rows (from existing plan).

**Target**: Train until 1B tokens (conservative start; AMX used 4.91B but our smaller model converges faster).

**Hyperparameters**:

```
seq_length: 65536       # 64k context
tokens_per_step: 16384  # throughput optimum
total_tokens: 1_073_741_824  # 1B tokens
lr: 3e-3               # AMX default
min_lr_ratio: 0.1
warmup_steps: 200
weight_decay: 0.1
decay_norms: True      # keep for comparability with existing runs
beta1: 0.9, beta2: 0.95
grad_clip: 1.0
dtype: bfloat16
compile: True
log_every: 10
ckpt_every: 1000
val_every: 500
val_tokens: 1_048_576
loss: "ce"             # standard CE (not sampled softmax — too slow for our scale)
negatives: "uniform"
n_negatives: 0         # no sampled softmax — AMX's approach is too expensive at 16k vocab
readout: "tied"
doc_isolation: True
banned_tokens: "pua-safe"
```

**Changes from AMX**:

- We use **standard CE loss** instead of sampled softmax. AMX's sampled softmax (128 negatives, unigram proposal, recluster every 500 steps) adds significant overhead. At our scale (1B tokens vs 4.91B), standard CE is sufficient and trains 2-3x faster.
- We use **doc_isolation=True**. AMX used this too. Packed documents must not leak.
- We use **tied readout**. AMX used factorized for training but tied for evaluation. We use tied throughout — the AMX paper says "a copy circuit forms readily" with tied readout.
- We use **banned_tokens="pua-safe"**. AMX banned 800 tokens (count < 32). Our PUA-safe ban is more principled — it preserves the bytes that encode our special tokens.

**Expected throughput**: ~150-200k tokens/s on a single GPU (vs ~50-80k for non-compiled runs).

### Stage 2: Instruction SFT

**Dataset**: `nvidia/Nemotron-SFT-Math-v4` (messages column)

**Target**: 250M tokens (same as AMX).

**Hyperparameters**:

```
seq_length: 65536
tokens_per_step: 16384
total_tokens: 268_435_456  # 250M
lr: 1e-4                 # lower LR for SFT
warmup_steps: 100
weight_decay: 0.0
dtype: bfloat16
compile: True
banned_tokens: "pua-safe"
```

**Key change**: We implement the **Nemotron chat template** from `vendor/amx-reasoning-v1-instruct/m2r/data/templates.py`. This uses `<SPECIAL_10/11/12>` role markers instead of the messages column format.

The template maps:
- User messages → `<turn:user>` + content + `<turn:assistant>`
- Assistant reasoning → `<reasoning:start>` + content + `<reasoning:end>`
- Assistant answer → `<final:start>` + content + `<final:end>`
- End of turn → `<eot>`

This is critical — the AMX paper's instruction SFT stopped EOT at 52.5% because the model learned the `<|end_turn|>` pattern. We use `<eot>` (PUA 0xF000A).

### Stage 3: QA SFT

**Datasets**: `nvidia/Nemotron-SFT-Math-v4` (math) + `nvidia/OpenCodeReasoning` (code)

**Target**: 250M tokens, 30% math / 70% code.

**Hyperparameters**: Same as Stage 2.

**Key change**: Apply **abstention rebalance**. The AMX paper found that after QA SFT, the model needed an abstention rebalance round — where questions the model answers incorrectly get downweighted and questions it can't answer get upweighted. This prevents overfitting to easy examples.

### Stage 4: Evaluation

Evaluate on held-out Nemotron validation splits:

1. **Pretrain eval**: Perplexity on Formal-Logic, Economics, Multiple-Choice, Unconditional-Algorithmic (held-out from training configs)
2. **SFT eval**: DROP EM, GSM8K accuracy, MATH difficulty levels
3. **Reasoning eval**: Abstraction and Reasoning Corpus (ARC), Big-Bench hard

## File Changes

### Phase 0: Source Review (verify before implementation)

| Task | File | Status |
|------|------|--------|
| Verify CompositionModel supports d_model=128, n_layers=3 | `tinylab/model/composition_model.py` | ✅ Read |
| Verify MoRRouter supports n_experts=3, n_rounds=3 | `tinylab/model/mor_router.py` | Need to read |
| Verify SWA supports 64k sequences | `tinylab/model/swa.py` | Need to read |
| Verify UnicodeTokenizer handles PUA code points | `tinylab/data/unicode_tokenizer.py` | Need to read |
| Verify PUA-safe ban logic | `tinylab/data/tokenizer.py` or `tinylab/train/main.py` | Need to read |

### Phase 1: Config + Model Setup

| Task | File | Description |
|------|------|-------------|
| 1.1 | `tinylab/config.py` | Add CompositionModel config defaults (d_model=128, n_layers=3, tied readout) |
| 1.2 | `tinylab/model/composition_model.py` | Verify n_layers=3 works (assert says >= 3) |
| 1.3 | `tinylab/data/nemotron_datasets.py` | Update seq_length default to 65536 |
| 1.4 | `tinylab/train/main.py` | Add banned_tokens="pua-safe" support |

### Phase 2: Pretrain Pipeline

| Task | File | Description |
|------|------|-------------|
| 2.1 | `tinylab/data/nemotron_datasets.py` | Add doc_isolation support for 64k sequences |
| 2.2 | `tinylab/train/main.py` | Add torch.compile for CompositionModel |
| 2.3 | `scripts/train_nemotron_pretrain.py` | Update to use CompositionModel, 64k context, PUA-safe ban |
| 2.4 | `tinylab/model/swa.py` | Verify SWA works at 64k sequence length |

### Phase 3: SFT Pipeline

| Task | File | Description |
|------|------|-------------|
| 3.1 | `tinylab/data/templates.py` | Wire Nemotron chat template into SFT pipeline |
| 3.2 | `tinylab/data/nemotron_datasets.py` | Add Nemotron chat template support for math datasets |
| 3.3 | `scripts/train_nemotron_sft.py` | Update to use CompositionModel, chat template, PUA-safe ban |
| 3.4 | `tinylab/train/main.py` | Add abstention rebalance logic |

### Phase 4: Evaluation + Release

| Task | File | Description |
|------|------|-------------|
| 4.1 | `tinylab/train/snapshot.py` | Add 64k context evaluation mode |
| 4.2 | `scripts/evaluate_model.py` | New script for evaluation on held-out datasets |
| 4.3 | `models/models.json` | Add final model entry |
| 4.4 | `vendor/` | Package final model for release |

## Trade-offs

| Choice | Rationale | Risk |
|--------|-----------|------|
| d_model=128 (vs AMX 256) | Smaller = faster training, CompositionModel compensates with recursion | May not have enough capacity for 64k context |
| n_layers=3 (vs AMX 6) | Minimum for CompositionModel, but 6 effective depths from recursion | Fewer physical layers = less sequential processing |
| Standard CE loss (vs sampled softmax) | 2-3x faster training, sufficient at 1B tokens | May not form copy circuits as well |
| Tied readout throughout | Copy circuits form readily, simpler pipeline | Factorized was used in AMX training |
| 1B pretrain tokens (vs AMX 4.91B) | Smaller model converges faster | May underfit on specialized domains |
| No MoE | Eliminates router overhead, simpler | AMX used MoE on linear-attention layers |

## Success Criteria

1. **Pretrain**: Val loss < 1.5 at 1B tokens (AMX reached 0.4687 at 65.5M tokens with sampled softmax)
2. **SFT**: EOT stop rate > 40% (AMX: 52.5% at 250M tokens)
3. **SFT**: DROP EM > 15% (AMX: 25% at 250M tokens)
4. **Throughput**: > 150k tokens/s per GPU (vs < 80k for non-compiled)
5. **Context**: Model processes 64k sequences without OOM
6. **Release**: Model packaged in `vendor/` with README, config.json, generation.json, example.py

## Notes

- The AMX paper's seq_len=4096 was chosen because "MLX's measured throughput optimum" is 16,384 tokens/step, and 4096 gives 4 sequences per batch. At 64k context, we get 0.25 sequences per batch — but that's fine because the CompositionModel's early-exit makes each sequence cheaper.
- The AMX paper's doc_isolation=true means packed documents get separate doc_ids. This is critical for 64k context — without it, the SWA window would leak across document boundaries.
- The AMX paper's vocab mask (800 banned tokens) is different from our PUA-safe ban. AMX banned tokens with count < 32 in the corpus. Our PUA-safe ban preserves the bytes that encode our special tokens and bans everything else. This is more principled for our UnicodeTokenizer.
