# Inference Speed Benchmark — 5th Axis for Benchmaxxing

## Overview

Added inference speed as a first-class metric alongside training throughput, loss, parameters, and L3 memory. This is critical because some models (RLT, Coconut, Lotus, Codi, SimCoT) train fast but are impractical for inference.

## Architecture Difference

### Fast models (return `[B, T, d]`):
- v0, v1, v2, hybrid: `body()` returns all token predictions at once
- FPRM, Composition, Sandwich: `body()` returns all token predictions at once
- **Inference**: One `body()` call → read last token's predictions → done

### Slow models (return `[B, d]`):
- RLT, Coconut, Lotus, Codi, SimCoT: `body()` returns single hidden state
- **Inference**: For each generated token, call `body()` → `tied_logits()` → argmax
- For 16 tokens: 16 × `body()` calls, each processing the full sequence

## Implementation

### train.py
Added inference benchmark after training completes:
```python
# Generate 16 tokens, measure time
_gen_tokens = 16
for _g in range(_gen_tokens):
    if _is_slow:  # RLT, Coconut, etc.
        _h = model.body(last_token, mask)  # [B, d]
        _logits = model.tied_logits(_h)
    else:  # v0, v1, v2, etc.
        _h = model.body(current, mask)  # [B, T, d]
        _logits = model.tied_logits(_h)
    _next = _logits.argmax(dim=-1, keepdim=True)
```

### Metrics JSON
Added two new fields:
- `inference_tok_s`: tokens/sec during inference (16 tokens)
- `inference_latency_s`: total time to generate 16 tokens

### select_fastest.py
Updated selection to use **geometric mean** of training × inference:
```python
composite_score = (throughput_tok_s × inference_tok_s) ** 0.5
```

This penalizes models that are fast in only one dimension. A model that trains at 1000 tok/s but infers at 0.1 tok/s gets a score of ~10, while a model that trains at 100 tok/s and infers at 100 tok/s gets a score of 100.

## Expected Results

| Model | Training (tok/s) | Inference (tok/s) | Composite Score |
|-------|------------------|-------------------|-----------------|
| v0 | ~800 | ~5000 | ~2000 |
| v1 | ~600 | ~4000 | ~1550 |
| v0-rlt | ~800 | ~5 | ~63 |
| lotus | ~700 | ~3 | ~46 |
| composition | ~600 | ~2000 | ~1100 |

The 2D-body models (RLT, Lotus, etc.) will have very low composite scores despite fast training, correctly identifying them as impractical for production use.

## Next Steps

1. Run `make train-all` to collect inference metrics for all models
2. Use `select_fastest.py --report` to see the composite score rankings
3. Filter out models with inference speed below threshold (e.g., <10 tok/s)
4. Consider refactoring slow models to support KV-caching for faster inference
