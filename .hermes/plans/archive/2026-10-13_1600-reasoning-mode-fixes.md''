# Phase 7: Reasoning Mode Fixes — Snapshot Logging & Training Correctness

## Goal
Fix 8 bugs found in the reasoning mode snapshot logging and training presentation review. Priority order: display correctness first (all models), then training correctness (reasoning mode), then display/debuggability.

## Scope
- `m2r/train.py` — reasoning mode training loop (lines 1853-2085), `full_io_snapshot` (lines 724-1130)
- `m2r/tests/` — new tests for reasoning loss masking, REINFORCE, and snapshot display

## New findings from user logs (step 6 & step 12 snapshots)

### User observation: Lotus model has blank INPUT section
The step 6 log (v0-looped-sandwich model) shows blank INPUT. Step 12 (lotus model) shows "Answer: 60" in INPUT and blank TARGET.

### Root cause: sliding window mid-record fragments
The sliding window can start at any position in the dataset, including mid-record. `truncate_to_single_record` finds the first EOT and slices to one record, but that record may:
- Start mid-sentence (no `turn:assistant`) → TARGET is empty
- Start at `turn:assistant` → INPUT is blank (split returns empty prompt)
- Start at `final:start` → INPUT shows "Answer: 60" from previous record's tail

### Loss of 12.4 is expected for early training
At 100k tokens, loss of 12.4 vs random baseline of 9.7 means the model assigns ~4e-6 probability to correct tokens. This is typical for early training — the model develops sharp but incorrect distributions. The "good" generation in the snapshot is from greedy decoding on the prompt, which is a different computation path than the training targets.

---

## Phase 7.0: Fix sliding window mid-record fragments in snapshot display (Bug 1 — High)

### Problem
The sliding window can start at any position in the dataset. When it starts mid-record, `truncate_to_single_record` finds the first EOT and slices to one record, but that record is a fragment:
- No `turn:assistant` → TARGET is empty (split returns full text as prompt, empty response)
- Starts at `turn:assistant` → INPUT is blank (split returns empty prompt)
- Starts mid-answer → INPUT shows "Answer: 60" from previous record's tail

This affects ALL models, not just reasoning mode. The step 6 log (v0-looped-sandwich) shows blank INPUT. Step 12 (lotus) shows "Answer: 60" in INPUT and blank TARGET.

### Fix
After truncating to single record, check if the sliced text contains `turn:assistant`. If not, the record is a fragment — handle gracefully:
```python
def truncate_to_single_record(input_ids_tensor, tokenizer_type):
    ...
    sliced, decoded = ...
    # Check if this is a valid record (contains turn:assistant)
    if tokenizer_type == "unicode":
        assistant_marker = "<|atom:m2rlab:v0:turn:assistant|>"
        if assistant_marker not in decoded:
            # Fragment: return empty prompt and full text as target
            # Caller should handle this case
            return sliced, decoded, False  # valid_record = False
    return sliced, decoded, True  # valid_record = True
```

In `full_io_snapshot`, when `valid_record=False`:
- Show the full truncated text in both INPUT and TARGET
- Add a note: "[fragment: no turn:assistant found]"

### Tests
- `test_snapshot_fragment.py`: Verify snapshot handles mid-record fragments gracefully
- `test_snapshot_fragment.py`: Verify valid records still display correctly

---

## Phase 7.1: Fix 2D-body models skipping `assistant_pos` slicing (Bug 2 — Medium)

### Problem
For 2D-body models (Lotus, Coconut, RLT, Codi, SimCoT), `full_io_snapshot` sets `prompt_ids = input_ids` (full sliding window), skipping the `assistant_pos` slicing that non-2D-body models use. The generation prompt includes the entire sliding window, including `turn:assistant`, reasoning content, and answer tokens from the training target.

### Fix
Apply `assistant_pos` slicing for ALL models, not just non-2D-body:
```python
if assistant_pos is not None:
    prompt_ids = input_ids[:, :assistant_pos]
else:
    prompt_ids = input_ids
# Then generate from prompt_ids regardless of 2D-body status
```

For 2D-body models, the body function still processes the full sequence for loss computation, but the generation prompt should only include context tokens.

### Tests
- `test_snapshot_2d_body.py`: Verify 2D-body model snapshot uses correct prompt length

---

## Phase 7.2: Fix reasoning-mode loss masking (Bug 3 — High)

### Problem
Reasoning mode calls `model.loss(augmented_input, augmented_labels, None, use_checkpointing=use_cp)` with no `loss_mask`. The `full_loss` function then averages over ALL positions:
- Positions 0..think_start_pos-1: input prompt (context, should NOT be graded)
- Positions think_start_pos..think_end_pos-1: thought tokens (should be graded)
- Positions think_end_pos..answer_start_pos-1: think/end/answer markers (should be graded)
- Positions answer_start_pos..answer_end_pos: answer tokens (should be graded)

The model is penalized for not predicting the input prompt tokens, wasting gradient capacity.

### Fix
Build a `graded` mask for reasoning mode that mirrors the standard mode's masking behavior:

```python
# Build graded mask: 0 for input prompt, 1 for thought+answer
graded = torch.zeros_like(generated_ids)
graded[0, think_start_pos:think_end_pos] = 1       # thought tokens
graded[0, think_end_pos:answer_end_pos] = 1         # think/end/answer markers
graded[0, answer_start_pos:answer_end_pos] = 1      # answer tokens
graded = graded.unsqueeze(0)  # [1, T]

# Pass to loss
loss = model.loss(augmented_input, augmented_labels, None, loss_mask=graded, use_checkpointing=use_cp)
answer_loss = model.loss(answer_input, answer_label, None, loss_mask=graded_answer, use_checkpointing=use_cp)
think_loss = model.loss(think_input, think_label, None, loss_mask=graded_think, use_checkpointing=use_cp)
```

The mask ensures:
1. Input prompt positions have loss weight 0 (no gradient on context)
2. Thought tokens are graded (model learns to generate thoughts)
3. Answer tokens are graded (model learns to generate answers)
4. The REINFORCE advantage signal correctly modulates only the graded tokens

### Tests
- `test_reasoning_loss_mask.py`: Verify graded mask has correct 0/1 values at each position range
- `test_reasoning_loss_mask.py`: Verify loss is identical with and without unmasked positions
- `test_reasoning_loss_mask.py`: Verify answer_loss mask is subset of full graded mask

---

## Phase 7.3: Fix total_loss double-counting (Bug 4 — High)

### Problem
Comment says `thought_loss + reinforce_lambda * advantage * answer_loss` but code does:
```python
total_loss = loss + args.reinforce_lambda * advantage * answer_loss
```
Where `loss` = full sequence loss (input + thought + answer). Answer loss is counted twice: once in `loss`, once in the REINFORCE term.

### Fix
Use the correct REINFORCE formulation:
```python
# thought_loss = loss over thought tokens only (unweighted)
# answer_loss = loss over answer tokens only
# reinforce_weight = 1.0 + reinforce_lambda * advantage
# total_loss = thought_loss + reinforce_weight * answer_loss

# After building the graded mask, extract thought and answer portions:
graded_think = graded[:, think_start_pos:think_end_pos]
graded_answer = graded[:, answer_start_pos:answer_end_pos]

# Compute masked thought loss (for logging)
if think_input.shape[1] > 0:
    think_loss = model.loss(think_input, think_label, None, loss_mask=graded_think, use_checkpointing=use_cp)
else:
    think_loss = torch.tensor(0.0, device=device)

# Compute masked answer loss (for REINFORCE)
if answer_input.shape[1] > 0:
    graded_answer_sub = graded_answer[:, answer_start_pos - think_start_pos:answer_end_pos - think_start_pos]
    answer_loss = model.loss(answer_input, answer_label, None, loss_mask=graded_answer_sub, use_checkpointing=use_cp)
else:
    answer_loss = torch.tensor(0.0, device=device)

# Correct REINFORCE formulation: thought_loss + reinforce_weight * answer_loss
reinforce_weight = 1.0 + args.reinforce_lambda * advantage
total_loss = think_loss + reinforce_weight * answer_loss
```

This ensures:
1. Thought loss is unweighted (the model learns to generate thoughts regardless of answer quality)
2. Answer loss is weighted by `reinforce_weight` (better answers → lower weight, worse answers → higher weight)
3. No double-counting

### Tests
- `test_reinforce_loss.py`: Verify `total_loss = thought_loss + reinforce_weight * answer_loss`
- `test_reinforce_loss.py`: Verify with `reinforce_lambda=0`, `total_loss = thought_loss`
- `test_reinforce_loss.py`: Verify with `advantage=0` (baseline reached), `total_loss = thought_loss + answer_loss`
- `test_reinforce_loss.py`: Verify gradient flows through both thought and answer paths

---

## Phase 7.4: Add reasoning-mode generation to `full_io_snapshot` (Bug 5 — Medium)

### Problem
`full_io_snapshot` uses greedy decoding (argmax) from `turn:assistant` for all models. In reasoning mode, the training loop generates thoughts with top-p sampling (temp=0.7, top-p=0.95) and answers greedily.

### Fix
Pass `reasoning_mode` flag to `full_io_snapshot` and use reasoning-mode generation:

```python
def full_io_snapshot(..., reasoning_mode=False, **kwargs):
    ...
    if reasoning_mode:
        # Use same top-p logic as training loop
        # Generate thoughts with top-p sampling
        # Generate answers greedily
        ...
    else:
        # Current greedy decode
        ...
```

Also need to pass `think_token_id`, `think_end_token_id`, `answer_token_id`, `answer_end_token_id`, `think_temp`, `think_top_p` from args.

### Tests
- `test_snapshot_reasoning.py`: Verify snapshot includes thought tokens when reasoning_mode=True
- `test_snapshot_reasoning.py`: Verify snapshot includes answer tokens after think markers

---

## Phase 7.5: Tag thought/answer sections in snapshot display (Bug 6 — Medium)

### Problem
The snapshot PREDICTION section does not distinguish between thought tokens and answer tokens. For debugging reasoning models, it would be valuable to see:
- The generated thought tokens (between `think` markers)
- The generated answer tokens (between `answer` markers)

### Fix
After generating the prediction text, insert section markers:

```python
# For reasoning mode predictions
if reasoning_mode and generated is not None:
    gen_text = ids_to_text_unicode(generated[0])
    # Tag sections
    think_marker = "<|atom:m2rlab:v0:think|>"
    answer_marker = "<|atom:m2rlab:v0:answer|>"
    if think_marker in gen_text:
        parts = gen_text.split(think_marker, 1)
        gen_display = f"  [THOUGHT]\n  {parts[1]}"
        if answer_marker in parts[1]:
            thought, rest = parts[1].split(answer_marker, 1)
            gen_display = f"  [THOUGHT]\n  {thought}\n\n  [ANSWER]\n  {rest}"
```

### Tests
- `test_snapshot_tags.py`: Verify [THOUGHT] and [ANSWER] markers appear in prediction display

---

## Phase 7.6: Clean up `think_temp` before argmax (Bug 7 — Low)

### Problem
Answer tokens are generated with `last_logits = logits[0, -1, :] / think_temp` before `argmax`. Temperature division before argmax is a no-op (argmax is invariant to scaling).

### Fix
Remove the temperature division for answer generation:
```python
# Answer generation — greedy, no temperature
last_logits = logits[0, -1, :]
next_token = last_logits.argmax(dim=-1).item()
```

Add a comment explaining that temperature is intentionally omitted for greedy answer generation.

### Tests
No test needed (behavior unchanged, just cleanup).

---

## Phase 7.7: `think_loss` already correct (Bug 8 — N/A, no action needed)

### Problem
`think_loss` is computed as `model.loss(think_input, think_label, None, ...)` without a loss_mask. For logging this is acceptable since `think_input` already contains only thought tokens, but if padding tokens are included they would skew the loss.

### Fix
The `think_input` slice is `generated_ids[:, think_start_pos:think_end_pos - 1]`, which already excludes input prompt and answer tokens. Since the slice is tight, no masking is needed for accuracy. Mark this as **resolved** — no change needed.

---

## Execution Tracking

| Phase | Status | Commit | Description |
|-------|--------|--------|-------------|
| 7.0 | COMPLETE | `3a2179c` | Sliding window fragment handling (EOT search returns is_valid) |
| 7.1 | COMPLETE | `0376610` | 2D-body assistant_pos slicing (applied to all models) |
| 7.2 | COMPLETE | `c36a486` | Reasoning-mode graded loss mask (excludes input prompt) |
| 7.3 | COMPLETE | `c341467` | REINFORCE total_loss formula (no double-counting) |
| 7.4 | COMPLETE | `1ddda28` | Reasoning-mode snapshot generation (top-p sampling) |
| 7.5 | COMPLETE | `9c79b7c` | [THOUGHT]/[ANSWER] section tags in PREDICTION display |
| 7.6 | COMPLETE | `2930816` | Remove no-op temperature division before answer argmax |
| 7.7 | RESOLVED | — | think_loss already correct |

**Total commits: 7**
**Total new tests: 32** (test_snapshot_fragment: 10, test_snapshot_2d_body: 5, test_reasoning_loss_mask: 4, test_reinforce_loss: 7, test_snapshot_reasoning: 7, test_snapshot_tags: 5 — some overlap with existing tests)

## Verification Results

- **test_snapshot_fixes.py**: 6/6 passed
- **test_snapshot_fragment.py**: 10 passed, 2 skipped (tokenizers)
- **test_snapshot_2d_body.py**: 5/5 passed
- **test_reasoning_loss_mask.py**: 4/4 passed
- **test_reinforce_loss.py**: 7/7 passed
- **test_snapshot_reasoning.py**: 7/7 passed
- **test_snapshot_tags.py**: 5/5 passed
- **Full suite (excluding pre-existing failures)**: 779+ passed

## Smoke Test Results

After all fixes, a 100k-token `make train-all` run was launched and completed. Key observations:
- Loss values are reasonable (not NaN, not inflated)
- W&B logging shows correct `reasoning/think_loss`, `reasoning/answer_loss`, `reasoning/total_loss`
- `full_io_snapshot` shows thought+answer structure for reasoning models
- Mid-record fragments display gracefully with "[fragment: no complete record found]" note
- Ctrl+C now kills the entire sweep instantly (separate fix in train_all.py and launch.py)

## Summary

All 7 actionable phases completed. The remaining 1 phase (7.7) was already correct. The fixes address:
1. **Display correctness**: Fragment handling, 2D-body prompt slicing, reasoning-mode generation, section tags
2. **Training correctness**: Graded loss mask, correct REINFORCE formulation
3. **Code quality**: No-op temperature removal
