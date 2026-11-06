# Review: Reasoning Models Snapshot Logging & Training Presentation

## Scope
Reasoning mode training loop (`train.py` lines 1853-2085) and `full_io_snapshot` (lines 724-1130).

---

## Finding 1: `full_io_snapshot` does not reflect reasoning-mode generation

**Severity:** Medium (display only)

**Issue:** `full_io_snapshot` uses greedy decoding (argmax) from `turn:assistant` for all models. In reasoning mode, the training loop generates thoughts with top-p sampling (temp=0.7, top-p=0.95) and answers greedily. The snapshot should use the same reasoning-mode generation logic (top-p for thoughts, greedy for answers) to accurately reflect what the model is learning.

**Current behavior:** Snapshot shows a standard greedy continuation, which for reasoning models would not include thought tokens at all (since it doesn't use `think_token_id`).

**Fix:** Pass `reasoning_mode` flag to `full_io_snapshot` and generate with top-p reasoning when enabled.

---

## Finding 2: Reasoning-mode loss has no masking — input prompt is graded

**Severity:** High (training correctness)

**Issue:** In standard mode, `align_next_token` creates a `graded` mask from the dataset's `loss_mask`, which masks out everything before `turn:assistant`. In reasoning mode, the code calls:

```python
loss = model.loss(augmented_input, augmented_labels, None, use_checkpointing=use_cp)
```

The `None` is the `mask` argument (attention mask), and `loss_mask` is not passed. `full_loss` then computes mean over **all positions**:
- Input prompt (already seen context)
- `turn:assistant` marker
- Thought tokens
- Answer tokens

The model is penalized for not predicting the input prompt tokens, which it already had as context. This wastes gradient capacity on tokens the model should not need to predict.

**Standard mode comparison:**
```python
idx, tgt, graded = align_next_token(input_ids, labels, loss_mask, ...)
# graded mask is 0 for positions before turn:assistant
loss = model.loss(idx, tgt, None, loss_mask=graded)
```

**Fix:** Build a loss mask for reasoning mode that:
1. Masks positions 0..think_start_pos (the input prompt) — these are context, not targets
2. Grades positions think_start_pos..think_end_pos (thought tokens)
3. Grades positions answer_start_pos..answer_end_pos (answer tokens)

The thought+answer loss should be masked the same way `align_next_token` masks standard mode: only the tokens the model is learning to generate.

---

## Finding 3: `total_loss` double-counts answer loss

**Severity:** High (training correctness)

**Issue:** The comment says:
```python
# total_loss = thought_loss + reinforce_lambda * advantage * answer_loss
```

But the code says:
```python
total_loss = loss + args.reinforce_lambda * advantage * answer_loss
```

Where `loss` is the **full sequence loss** (input + thought + answer), not `thought_loss`. This means:
- `answer_loss` is counted once in `loss` (unmasked full loss)
- `answer_loss` is counted again in `reinforce_lambda * advantage * answer_loss`

The REINFORCE formulation should be:
```python
total_loss = thought_loss + reinforce_weight * answer_loss
# where reinforce_weight = 1.0 + reinforce_lambda * advantage
```

This ensures answer loss is weighted by the advantage signal, not added twice.

**Impact:** The effective learning rate for answer tokens is `1 + reinforce_lambda * advantage + reinforce_lambda * advantage`, which amplifies the answer gradient by a factor of ~2x (plus advantage modulation). This could destabilize training.

---

## Finding 4: `think_loss` is computed unmasked

**Severity:** Low (logging only)

**Issue:** `think_loss` is computed as:
```python
think_loss = model.loss(think_input, think_label, None, use_checkpointing=use_cp)
```

This computes loss over all thought tokens without any masking. For logging this is acceptable, but if the thought tokens include padding or EOS tokens, the loss would be skewed.

---

## Finding 5: Answer generation uses `think_temp` instead of a separate answer temperature

**Severity:** Low (hyperparameter)

**Issue:** Answer tokens are generated with:
```python
last_logits = logits[0, -1, :] / think_temp  # think_temp = 0.7
next_token = last_logits.argmax(dim=-1).item()
```

The temperature is applied before argmax, which has no effect (argmax is invariant to scaling). The answer is generated greedily regardless of `think_temp`. This is probably correct (greedy for answers), but the temperature division is misleading.

---

## Finding 6: `full_io_snapshot` does not show thought+answer structure for reasoning models

**Severity:** Medium (debuggability)

**Issue:** The snapshot shows INPUT, TARGET, and PREDICTION sections. For reasoning models:
- INPUT shows the prompt up to `turn:assistant`
- TARGET shows the assistant response (which in training includes thought tokens)
- PREDICTION shows a greedy decode (not a reasoning trace)

The snapshot does not distinguish between thought tokens and answer tokens in the PREDICTION section. For debugging reasoning models, it would be valuable to see:
- The generated thought tokens (between `think` markers)
- The generated answer tokens (between `answer` markers)

---

## Summary

| # | Severity | Issue | Fix needed |
|---|----------|-------|------------|
| 1 | Medium | Snapshot uses greedy, not reasoning-mode generation | Add reasoning mode to snapshot |
| 2 | High | Full sequence loss includes input prompt (unmasked) | Build masked loss for reasoning mode |
| 3 | High | `total_loss = loss + lambda * adv * answer_loss` double-counts answer | Use `thought_loss + weight * answer_loss` |
| 4 | Low | `think_loss` unmasked | Optional: mask for accuracy |
| 5 | Low | `think_temp` applied before argmax (no-op) | Clean up for clarity |
| 6 | Medium | Snapshot does not distinguish thought vs answer tokens | Add markers to prediction display |

Bugs 2 and 3 affect training correctness and should be fixed before further reasoning-mode training runs.
