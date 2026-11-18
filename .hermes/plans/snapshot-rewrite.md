# Snapshot Logging Rewrite

## Goal

Replace `tinylab/train/snapshot.py` with a clean, focused snapshot system that logs the model's **next-token prediction** (input → target → prediction with logits) at each training step. The snapshot must:

1. Show the model's single-next-token prediction with top-5 logits
2. Use the same loss computation path as the training loop (`align_next_token` + `model.loss`)
3. Reuse `infer.generate()` for autoregressive generation (the new, faster inference code)
4. Produce a compact, readable output — no more than 20 lines

## Current Problems

### snapshot.py is 859 lines and does too much

The current `full_io_snapshot()` function:

- **Computes loss on the full training batch** with a different alignment path than training (3D vs 2D body models handled separately with duplicated `align_next_token` calls)
- **Has its own hand-written generation loop** (3 branches: 2D/3D × reasoning/non-reasoning) instead of reusing `infer.generate()` — the new inference code was rewritten for speed but the snapshot still uses the old path
- **Generates 16-64 tokens** but only dumps them as text — no clear mapping to "the model predicts token X with probability Y"
- **Has 470 lines of text-slicing logic** (byte-pattern search, binary search for assistant position, record boundary detection, prompt/response splitting, reasoning formatting) that is hard to follow
- **Computes latency metrics** but the tok/s figure is misleading (requested tokens vs actual generated tokens)

### Top-k samples has the same issues

- Scores **every Nth position** in the input instead of just the last position
- Has a separate generation path that doesn't use compiled loss
- Returns multiple position strings instead of one clear next-token prediction

## Design

### New module structure

```
tinylab/train/snapshot.py   (rewritten, ~200 lines)
```

Single file, three public functions:

```python
def next_token_snapshot(
    model, input_ids, target_ids, loss_mask,
    tokenizer, tokenizer_type="unicode",
    tokenizer_cache=None,
) -> str:
    """Log the model's next-token prediction with top-5 logits."""

def autoregressive_snapshot(
    model, prompt_ids,
    tokenizer, tokenizer_type="unicode",
    tokenizer_cache=None,
    max_new_tokens=16,
    reasoning_mode=False,
    think_temp=0.7,
    think_top_p=0.95,
    return_latency=False,
) -> str | tuple[str, float, float, int]:
    """Generate tokens autoregressively and log them with logits."""
```

### `next_token_snapshot` — the primary function

This is what replaces the current `full_io_snapshot` for the standard training step. It:

1. Calls `align_next_token(input_ids, target_ids, loss_mask, last_position_only=scores_last_position(model))` — **same as the training loop**
2. Runs `model.body(idx, None)` + `model.tied_logits(hidden)`
3. Computes cross-entropy loss on the **same aligned tokens** the training loop uses
4. Extracts logits at the scored positions (last position for 2D-body, all graded positions for 3D)
5. Decodes the input text (using `ids_to_text_unicode` / `ids_to_text_amx`)
6. Decodes the target text
7. Shows top-5 predictions per scored position with log-probabilities

**Output format:**

```
[INPUT]
  <|atom:tinylab:v0:turn:user:start|>What is 2+2?<|atom:tinylab:v0:turn:assistant:start|>

[TARGET]
  4

[PREDICTION]
  [pos 12] → "4" (logprob=-0.342)
    1. "4" (-0.342)
    2. "5" (-1.891)
    3. "3" (-2.104)
    4. "=" (-2.567)
    5. "6" (-3.012)

[LOSS] 2.1847
```

### `autoregressive_snapshot` — secondary function

For reasoning mode and interactive use. Reuses `infer.generate()` logic:

1. Calls `infer._get_swa_window(model)` and `infer._pad_sequence()` (or copies the logic inline)
2. Detects 2D vs 3D body model (same as `infer.generate`)
3. Runs the autoregressive loop with optional top-p sampling for reasoning
4. Logs each generated token with its top-5 logits

**Output format (greedy):**

```
[INPUT]
  <|atom:tinylab:v0:turn:user:start|>What is 2+2?<|atom:tinylab:v0:turn:assistant:start|>

[AUTOREGRESSIVE — 8 tokens]
  4 (logprob=-0.342)
  . (logprob=-0.112)
  \n (logprob=-0.089)
  ...

[LOSS] 2.1847
```

**Output format (reasoning mode):**

```
[INPUT]
  <|atom:tinylab:v0:turn:user:start|>Solve: 17 × 23<|atom:tinylab:v0:turn:assistant:start|>

[AUTOREGRESSIVE — reasoning mode (top-p=0.95)]
  <|atom:tinylab:v0:turn:assistant:reasoning:start|> (logprob=-0.001)
  Let (logprob=-0.412)
  me (logprob=-0.387)
  ...
  <|atom:tinylab:v0:turn:assistant:reasoning:end|> (logprob=-0.023)
  <|atom:tinylab:v0:turn:assistant:answer:start|> (logprob=-0.001)
  391 (logprob=-0.156)
  <|atom:tinylab:v0:turn:assistant:answer:end|> (logprob=-0.003)

[LOSS] 1.8432
```

### What gets removed

- `full_io_snapshot()` entirely (replaced by `next_token_snapshot` + `autoregressive_snapshot`)
- `top_k_samples()` entirely (its functionality is absorbed into `next_token_snapshot`)
- All text-slicing logic: `truncate_to_first_sample`, `truncate_to_single_record`, `split_prompt_and_response`, `split_target_from_input`, `find_turn_assistant_pos`, `find_turn_user_pos` — these were trying to extract "single records" from multi-turn data, but the training loop already provides clean single-batch inputs. The snapshot should just show what it's given.
- The 2D-body special case generation path (now handled by reusing `infer.generate` patterns)

### What stays unchanged

- `ids_to_text_unicode()` — byte-decoding with PUA marker replacement
- `ids_to_text_amx()` — AMX BPE tokenizer decode with PUA replacement

These are correct and well-tested.

## Implementation Steps

### Task 1: Rewrite `next_token_snapshot()` (1 file)

**File:** `tinylab/train/snapshot.py`

Replace the current `full_io_snapshot()` and `top_k_samples()` with:

```python
def next_token_snapshot(model, input_ids, target_ids, loss_mask,
                        tokenizer, tokenizer_type="unicode",
                        tokenizer_cache=None):
    """Compute and format next-token prediction for a training batch."""
    # 1. Align next-token (same as training loop)
    from ..training.next_token import align_next_token, scores_last_position
    idx, tgt, graded = align_next_token(
        input_ids, target_ids, loss_mask,
        last_position_only=scores_last_position(model),
    )

    # 2. Forward pass
    model.eval()
    with torch.no_grad():
        hidden = model.body(idx, None)
        logits = model.tied_logits(hidden)

    # 3. Compute loss (same path as training loop)
    loss = model.loss(idx, tgt, None, loss_mask=graded)

    # 4. Extract top-5 predictions at scored positions
    is_2d = logits.ndim == 2
    if is_2d:
        logits = logits.unsqueeze(1)  # [B, T, V]

    vocab_size = logits.shape[-1]
    positions = [logits.shape[1] - 1]  # always show last position

    top5_lines = []
    for pos in positions:
        logits_pos = logits[0, pos, :]
        logprobs = torch.log_softmax(logits_pos.float(), dim=-1)
        topk_vals, topk_ids = torch.topk(logprobs, min(5, vocab_size))
        for tok_val, tok_id in zip(topk_vals.tolist(), topk_ids.tolist()):
            if tokenizer_type == "amx_bpe":
                tok_str = _decode_single_amx(tok_id.item(), tokenizer_cache)
            elif tokenizer_type == "bpe":
                tok_str = _decode_single_bpe(tok_id.item(), tokenizer_cache)
            elif tokenizer_type in ("byte_only", "closed_vocab"):
                tok_str = chr(tok_id) if 32 <= tok_id <= 126 else f"\\x{tok_id:02x}"
            else:
                tok_str = ids_to_text_unicode(torch.tensor([tok_id]))

            is_special = _is_special_token(tok_str)
            marker = "**" if is_special else ""
            top5_lines.append(f"    {marker}{tok_str}{marker} (logprob={tok_val:.3f})")

        pred_str = top5_lines[-5].strip()
        pred_line = f"  [pos {pos}] → {pred_str}"
        top5_lines.insert(len(top5_lines) - 4, pred_line)

    # 5. Decode input and target text
    input_text = ids_to_text_unicode(input_ids[0]) if tokenizer_type == "unicode" else ids_to_text_amx(input_ids[0], tokenizer_cache.get("amx_bpe"))
    target_text = ids_to_text_unicode(target_ids[0]) if tokenizer_type == "unicode" else ids_to_text_amx(target_ids[0], tokenizer_cache.get("amx_bpe"))

    # 6. Format output
    lines = [
        "[INPUT]",
        f"  {input_text[:500]}",
        "",
        "[TARGET]",
        f"  {target_text[:500]}",
        "",
        "[PREDICTION]",
        *top5_lines,
        "",
        f"[LOSS] {loss.item():.4f}",
    ]
    model.train()
    return "\n".join(lines)
```

Key decisions:
- Always shows **last position** prediction (the model's next-token guess)
- Uses `scores_last_position()` to match training alignment
- Top-5 logprobs instead of top-5 probs (more discriminative for checking model confidence)
- Input/target truncated to 500 chars (no complex record boundary logic)
- Returns plain string (no latency metrics — those are tracked separately)

### Task 2: Rewrite `autoregressive_snapshot()` (1 file)

```python
def autoregressive_snapshot(model, prompt_ids, tokenizer,
                            tokenizer_type="unicode",
                            tokenizer_cache=None,
                            max_new_tokens=16,
                            reasoning_mode=False,
                            think_temp=0.7,
                            think_top_p=0.95,
                            return_latency=False):
    """Generate tokens autoregressively, logging each token with logits."""
    # 1. Get SWA window
    cfg = getattr(model, "c", None)
    swa_window = None
    if cfg is not None:
        lt = getattr(cfg, "layer_types", None)
        if lt is not None and any("swa" in t for t in lt):
            swa_window = getattr(cfg, "window", 256)

    # 2. Detect 2D-body
    test_input = prompt_ids[:, :min(64, prompt_ids.shape[1])]
    with torch.no_grad():
        test_out = model.body(_pad_to_fit_2d(test_input, swa_window), None)
    is_2d_body = test_out.ndim == 2

    # 3. Generate with logging (reuses infer.generate() patterns)
    generated = prompt_ids.clone()
    gen_lines = []
    gen_start = time.time()

    if is_2d_body:
        # 2D-body: body returns [B, d_model], append one token at a time
        ...
    else:
        # 3D-body: standard autoregressive
        ...

    # 4. Format
    ...
```

Key decisions:
- Reuses `_pad_sequence()` pattern from `infer.py` (SWA padding + linear attention chunking)
- Detects 2D-body the same way as `infer.generate()`
- Logs **each token** with its top-5 logprobs (not just the argmax)
- Supports reasoning mode with top-p sampling

### Task 3: Update call sites in `loop.py` (1 file)

**File:** `tinylab/train/loop.py`

Update `_log_step()` (line ~1002) and `_run_validation()` (line ~1121):

**Before:**
```python
_snap_result = full_io_snapshot(
    model, input_ids, labels,
    tk_cache.get("tokenizer"),
    device=device,
    max_new_tokens=_snap_tokens,
    tokenizer_type=args.tokenizer_type,
    tokenizer_cache=tk_cache,
    reasoning_mode=reasoning_mode,
    think_temp=...,
    think_top_p=...,
    return_latency=True,
)
```

**After:**
```python
# Next-token snapshot (standard mode)
snap_text = next_token_snapshot(
    model, input_ids, labels, loss_mask,
    tk_cache.get("tokenizer"),
    tokenizer_type=args.tokenizer_type,
    tokenizer_cache=tk_cache,
)

# Autoregressive snapshot for latency tracking (separate call)
if reasoning_mode:
    ar_result = autoregressive_snapshot(
        model, input_ids,
        tk_cache.get("tokenizer"),
        tokenizer_type=args.tokenizer_type,
        tokenizer_cache=tk_cache,
        max_new_tokens=_snap_tokens,
        reasoning_mode=True,
        think_temp=getattr(args, "think_temperature", 0.7),
        think_top_p=getattr(args, "think_top_p", 0.95),
        return_latency=True,
    )
else:
    ar_result = autoregressive_snapshot(
        model, input_ids,
        tk_cache.get("tokenizer"),
        tokenizer_type=args.tokenizer_type,
        tokenizer_cache=tk_cache,
        max_new_tokens=_snap_tokens,
        return_latency=True,
    )

snap_latency = ar_result[1] if isinstance(ar_result, tuple) else None
snap_tok_s = ar_result[2] if isinstance(ar_result, tuple) else None
snap_actual_gen = ar_result[3] if isinstance(ar_result, tuple) else None

# Print the next-token snapshot (always)
# Print the autoregressive snapshot every 2× log interval
```

Key decisions:
- Two separate calls: `next_token_snapshot` (always, for the training loss view) + `autoregressive_snapshot` (for latency + generation view)
- `next_token_snapshot` is fast (single forward pass, no generation loop)
- `autoregressive_snapshot` is slow (autoregressive loop) — only called for latency tracking
- The print interval stays the same: every `effective_log_every` steps

### Task 4: Update `infer.py` call sites (1 file)

**File:** `tinylab/infer.py`

Update the interactive chat "snapshot" command (line ~341) and eval_samples (line ~400):

**Before:**
```python
result = full_io_snapshot(model, prompt_ids, target_ids, tokenizer, ...)
```

**After:**
```python
result = next_token_snapshot(model, prompt_ids, target_ids, None,
                             tokenizer, tokenizer_type=tokenizer_type,
                             tokenizer_cache=tokenizer_cache)
```

For the interactive chat's "topk" command:
```python
# Replace top_k_samples with next_token_snapshot
result = next_token_snapshot(model, prompt_ids, prompt_ids, None,
                             tokenizer, tokenizer_type=tokenizer_type,
                             tokenizer_cache=tokenizer_cache)
```

### Task 5: Update `__init__.py` exports (1 file)

**File:** `tinylab/train/__init__.py`

Change exports:
```python
from .snapshot import (
    ids_to_text_unicode,
    ids_to_text_amx,
    next_token_snapshot,       # replaces full_io_snapshot
    autoregressive_snapshot,   # replaces top_k_samples
)
```

Update `__all__` accordingly.

### Task 6: Rewrite tests (multiple files)

Replace the 6 existing test files with new ones:

1. **`test_next_token_snapshot.py`** — tests for `next_token_snapshot`:
   - Returns non-empty string
   - Contains [INPUT], [TARGET], [PREDICTION], [LOSS] sections
   - Loss is a positive float
   - Top-5 predictions are sorted by logprob (descending)
   - Works with unicode and amx_bpe tokenizers
   - 2D-body models show last position only
   - 3D-body models show graded positions

2. **`test_autoregressive_snapshot.py`** — tests for `autoregressive_snapshot`:
   - Returns non-empty string
   - Contains autoregressive token list
   - Each token has logprob
   - Greedy mode produces argmax tokens
   - Reasoning mode produces thought/answer markers
   - Latency metrics returned when requested
   - SWA padding is applied correctly

### Task 7: Update remaining references (1 file)

**File:** `tinylab/infer.py` — update `eval_samples()` to use `next_token_snapshot` instead of manual loss computation.

## Trade-offs

| Decision | Rationale |
|----------|-----------|
| Split into two functions | `next_token_snapshot` is fast (single forward), `autoregressive_snapshot` is slow (generation loop). Separate concerns = easier to call selectively |
| Always show last position | Matches the training loop's `align_next_token` contract. The model predicts the next token at the last position |
| Use logprobs not probs | Better discriminative signal — a 0.5 prob and 0.01 prob both look similar in a top-5 list, but logprobs (-0.69 vs -4.61) make the difference clear |
| Drop record boundary slicing | The training loop provides clean single-batch inputs. Complex record boundary detection was added to handle multi-turn data that the training loop already separates |
| Keep `ids_to_text_*` unchanged | These work correctly. No need to fix what isn't broken |
| Remove `top_k_samples` | Its functionality (top-5 predictions) is absorbed into `next_token_snapshot`. The old function scored arbitrary positions which was confusing |

## Risk assessment

- **Low risk**: `ids_to_text_unicode` and `ids_to_text_amx` are unchanged
- **Low risk**: Loss computation path is identical to training loop (same `align_next_token`)
- **Medium risk**: `autoregressive_snapshot` duplicates `infer.generate()` logic — need to keep them in sync. Mitigation: extract shared padding/detection into private helpers
- **Medium risk**: Test rewrite — 46 existing tests across 6 files need rewriting. Mitigation: test the new functions against the same training data, verify output format visually

## File change summary

| File | Action | Lines |
|------|--------|-------|
| `tinylab/train/snapshot.py` | Rewrite | 859 → ~200 |
| `tinylab/train/loop.py` | Update call sites | ~40 |
| `tinylab/train/__init__.py` | Update exports | ~10 |
| `tinylab/infer.py` | Update call sites | ~20 |
| `tinylab/tests/test_next_token_snapshot.py` | New | ~200 |
| `tinylab/tests/test_autoregressive_snapshot.py` | New | ~200 |
| `tinylab/tests/test_snapshot_decoding.py` | Delete | -373 |
| `tinylab/tests/test_snapshot_tags.py` | Delete | -331 |
| `tinylab/tests/test_snapshot_fragment.py` | Delete | -344 |
| `tinylab/tests/test_snapshot_reasoning.py` | Delete | -344 |
| `tinylab/tests/test_snapshot_rendering.py` | Delete | -274 |
| `tinylab/tests/test_snapshot_fixes.py` | Delete | -105 |
| `tinylab/tests/test_snapshot_2d_body.py` | Delete | -308 |

## Verification

After implementation:
1. Run `pytest tinylab/tests/test_next_token_snapshot.py` — all pass
2. Run `pytest tinylab/tests/test_autoregressive_snapshot.py` — all pass
3. Run a short training step and verify snapshot output looks correct
4. Verify latency metrics still propagate to W&B via `snap_latency`, `snap_tok_s`, `snap_actual_gen`
5. Verify `infer.py` interactive mode still works with `snapshot` and `topk` commands
