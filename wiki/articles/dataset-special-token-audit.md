# Dataset Loading & Special Token Audit (Part 3)

## 7. RECOMMENDATIONS

### Priority 1: Fix SFT-Math column discovery

Change `_find_text_column` to prefer `messages` for SFT datasets:

```python
# In _find_text_column, add SFT detection
is_sft = self.dataset_name in (
    "nvidia/Nemotron-SFT-Math-v4",
    "nvidia/Nemotron-SFT-Math",
    "nvidia/OpenCodeReasoning",
    "nvidia/OpenCodeReasoning-v1",
)

if is_sft:
    # SFT needs full conversation
    for col in ("messages", "input", "text", "content", "message", "dialogue", "summary"):
        if col in sample:
            return col
    if "problem" in sample:
        return "problem"
```

### Priority 2: Add `turn:user:end` to LC format

Update `_format_lc_row` to include the missing closing marker:

```python
return (
    name_to_str("turn:user:start") + "\n" + f"{problem}\n"
    + name_to_str("turn:user:end") + "\n"  # NEW
    + name_to_str("turn:assistant:start") + "\n"
    + name_to_str("reasoning:start") + "\n"
    + f"{solution}\n"
    + name_to_str("reasoning:end") + "\n"
    + name_to_str("answer:start") + "\n"
    + f"{answer}\n"
    + name_to_str("answer:end") + "\n"
    + name_to_str("turn:assistant:end")
)
```

### Priority 3: Fix LC-format detection

Change line 396 from:
```python
if isinstance(item, dict) and "problem" in item and "solution" in item and "answer" in item:
```
to:
```python
if isinstance(item, dict) and "problem" in item and "solution" in item:
```

And update `_process_batch` line 463-468 similarly.

### Priority 4: Cache AMX tokenizer in create_training_batch

Move AMX tokenizer loading to `__init__` or use a module-level cache.

### Priority 5: Remove dead PUA markers

Remove `turn:user:end`, `tool_call:start/end`, `tool_result:start/end` from `special_tokens.py` unless they are planned for future use. Document them as reserved.

### Priority 6: Apply ban during training

Set loss to 0 for tokens that match the `pua-safe` ban list during training, matching the inference ban.

### Priority 7: Multi-turn conversation support

Extract all user/assistant turns from `messages` lists, not just the first user message. Format as:
```
<turn:user:start>\n{user1}\n<turn:user:end>\n<turn:assistant:start>\n{assistant1}\n<turn:assistant:end>\n<turn:user:start>\n{user2}\n...
```

## 8. SUMMARY

| Issue | Severity | Fix |
|-------|----------|-----|
| SFT-Math loses reasoning context | HIGH | Prefer messages for SFT datasets |
| Missing turn:user:end marker | MEDIUM | Add closing marker to LC format |
| LC-format detection too narrow | MEDIUM | Make answer optional |
| Multi-turn truncation | HIGH | Support full conversation extraction |
| AMX tokenizer reloaded every batch | MEDIUM | Cache at module level |
| Training-inference ban mismatch | MEDIUM | Apply ban during training too |
| Dead PUA markers in registry | LOW | Remove or document as reserved |
| Round-robin config weighting | LOW | Weight by row count |
