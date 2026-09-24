# Plan: Special Token Registration + Periodic Logging

## Goal
Register all protocol special tokens as atomic vocabulary entries in both BPE and Unicode tokenizers. Add periodic snapshot logging every 100 steps.

## Special Tokens (from wiki)
All 11 tokens in the `<|scx:v1:...|>` namespace:
1. `<|scx:v1:turn:user|>` — user turn marker
2. `<|scx:v1:turn:assistant|>` — assistant turn marker
3. `<|scx:v1:reasoning:start|>` — reasoning block start
4. `<|scx:v1:reasoning:end|>` — reasoning block end
5. `<|scx:v1:tool_call:start|>` — tool call start
6. `<|scx:v1:tool_call:end|>` — tool call end
7. `<|scx:v1:tool_result:start|>` — tool result start
8. `<|scx:v1:tool_result:end|>` — tool result end
9. `<|scx:v1:final:start|>` — final answer start
10. `<|scx:v1:final:end|>` — final answer end
11. `<|scx:v1:eot|>` — end of turn

## Chunk 1: Special Token Registry Module

**File:** `m2r/data/special_tokens.py` (new)

What it does:
- Define `SPECIAL_TOKENS` as a list of strings
- Provide `register_special_tokens(tokenizer)` that registers all tokens on any tokenizer
- Provide `TOKEN_ID_MAP` dict: token_string → integer ID (for consistent mapping across tokenizer types)
- IDs are assigned sequentially: 0-10 for the 11 tokens (before the main vocabulary)
- Handle the fact that BPE `AutoTokenizer.add_tokens()` returns token IDs, but UnicodeTokenizer needs to manually assign them

Key design:
- `TOKEN_ID_MAP` is computed once at module load
- When registering on BPE tokenizer, `add_tokens()` returns the actual IDs — verify they match `TOKEN_ID_MAP`
- When registering on UnicodeTokenizer, the special tokens are mapped to fixed IDs in the tokenizer's internal mapping (0-10), and the tokenizer's vocab_size accounts for these

API contract:
```python
from m2r.data.special_tokens import (
    SPECIAL_TOKENS,      # list[str]: all 11 tokens
    TOKEN_ID_MAP,        # dict[str, int]: token → ID
    register_special_tokens,  # callable(tokenizer) → None
)

# Usage:
register_special_tokens(bpe_tokenizer)  # adds to BPE vocab
register_special_tokens(unicode_tokenizer)  # adds to UnicodeTokenizer
```

Constraints:
- Do NOT modify dataset.py, train.py, or tokenizer.py
- Keep it importable without side effects
- TOKEN_ID_MAP must be deterministic and consistent

Success criteria:
- Module imports without errors
- `SPECIAL_TOKENS` has 11 entries
- `TOKEN_ID_MAP` maps each token to a unique ID in range [0, 10]
- `register_special_tokens()` works on both BPE and Unicode tokenizers

## Chunk 2: Integrate into TokenizedDataset

**File:** `m2r/data/dataset.py` (modify)

What it does:
- After tokenizer resolution in `TokenizedDataset.__init__()`, call `register_special_tokens()` for both tokenizer types
- This ensures the tokenizer always has the special tokens registered, even if not called explicitly by train.py
- Update docstring to mention special token registration

Also update `m2r/data/__init__.py`:
- Export `SPECIAL_TOKENS`, `TOKEN_ID_MAP`, `register_special_tokens`

Boundary:
- DO NOT modify train.py (that's chunk 3)
- DO NOT modify tokenizer.py (already done)
- Keep BPE mode backward compatible

Success criteria:
- `TokenizedDataset(tokenizer_type="bpe")` registers special tokens
- `TokenizedDataset(tokenizer_type="unicode")` registers special tokens
- Both tokenizers have the same 11 tokens mapped to IDs 0-10
- import m2r.data exports the special token functions

## Chunk 3: Periodic Snapshot Logging

**File:** `m2r/train.py` (modify)

What it does:
- Add periodic snapshot logging every 100 training steps
- Log to W&B:
  - `step`
  - `loss` (current step loss)
  - `val_loss` (evaluation loss)
  - `learning_rate` (current LR from scheduler)
  - `throughput` (tokens/sec)
  - `epoch` (approximate epoch number)
- Every 100 steps, also log **top-k prediction snapshots**:
  - Pick a few positions in the input sequence
  - For each position, log: input token(s), top-3 predicted next tokens with probabilities
  - Highlight if any predicted token is a special token marker
- Add `--log-every` CLI arg (default 100)
- Add `--eval-every` CLI arg (default 1000) for full evaluation

Implementation details:
- In the training loop, after each step:
  - Log loss, LR, throughput to W&B
  - If `step % log_every == 0`:
    - Run evaluation if `step % eval_every == 0` (or log val_loss every `log_every` using a subset)
    - Log top-k prediction snapshot
- The prediction snapshot uses the model's `tied_logits()` → softmax → topk
- Decode top-k tokens using the tokenizer's `convert_ids_to_tokens()` for BPE, or byte values for Unicode
- Format: `[pos X] input="..." → predicts "Y" (p=Z.ZZ) | alternatives: [A(p=...), B(p=...)]`

Constraints:
- DO NOT modify tokenizer.py or special_tokens.py
- Keep existing logging intact
- Default log_every=100, eval_every=1000
- Snapshot logging should be lightweight (don't iterate full validation set for snapshots)

Success criteria:
- `--help` shows `--log-every` and `--eval-every`
- Training logs loss and metrics every 100 steps
- Every eval step, logs top-k prediction snapshot with special token highlighting
- No regression in existing training behavior
- W&B run shows metrics chart with proper x-axis
