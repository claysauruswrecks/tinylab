# Multi-turn conversation support plan

## Goal

Replace single-turn extraction from `messages` column with full multi-turn formatting that includes:
- `reasoning_content` (from assistant messages) inside `reasoning:start/end` markers
- `tool_calls` (from assistant messages) inside `tool_call:start/end` markers  
- Subsequent user turns inside `turn:user:start/end` markers

## Changes needed

### 1. `_format_messages(self, messages: list[dict]) -> str`

New method in `TokenizedDataset`. Takes the `messages` list and produces formatted text:

```
<turn:user:start>\n{user_content}\n<turn:user:end>\n
<turn:assistant:start>\n
<reasoning:start>\n{reasoning_content or assistant_content}\n<reasoning:end>\n
<answer:start>\n{answer or assistant_content}\n<answer:end>\n
<turn:assistant:end>\n
<turn:user:start>\n{user2}\n<turn:user:end>\n
...
```

For SFT-Math-v4 (2 turns per sample):
- Turn 1: user → assistant (with reasoning_content)
- Turn 2: user → assistant (with reasoning_content)

For single-turn samples: just one user→assistant block.

### 2. Update `_process_batch`

When `messages` column is present:
- Call `_format_messages(messages)` instead of extracting first user message
- Handle `reasoning_content` field (include in reasoning block)
- Handle `tool_calls` field (include in tool_call block if present)
- Strip `name`, `tool_call_id` fields (metadata, not needed in formatted text)

### 3. Update `__iter__`

No change needed — `_process_batch` handles the formatting.

### 4. Test updates

- `test_format_messages_single_turn` — single user→assistant (SFT-Math style)
- `test_format_messages_multi_turn` — two user→assistant turns
- `test_format_messages_with_reasoning_content` — reasoning_content included
- `test_format_messages_with_tool_calls` — tool_calls included
- `test_format_messages_no_reasoning_content` — falls back to assistant content

### 5. Sample script update

Update `sample_datasets.py` to show multi-turn formatted output for SFT-Math samples.

### 6. Wiki update

Update `dataset-special-token-audit.md` with multi-turn support status.

## Deferral decision

This is needed for:
1. **Reasoning content** — SFT-Math-v4 has `reasoning_content` separate from `content`. Currently we lose it by extracting only user content. Multi-turn support recovers it.
2. **Tool use** — `tool_calls` field needs to be formatted with `tool_call:start/end` markers. Currently dead PUA markers in `special_tokens.py` are reserved for this.

## Implementation order

1. Write `_format_messages` method
2. Update `_process_batch` to call it for `messages` column
3. Add tests
4. Update sample script
5. Update wiki
6. Commit
