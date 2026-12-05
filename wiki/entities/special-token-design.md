---
---
title: Special Token Design
created: 2026-09-21
updated: 2026-09-21
type: entity
tags: [token, protocol, reasoning, special-tokens]
sources: [raw/articles/special-token-design-principles.md]
confidence: high
state: draft
---

# Special Token Design

Principles for designing collision-resistant special tokens for LLM reasoning protocols.

## Key principle

**Atomicity matters more than length.** A token's character count is irrelevant if it is an atomic vocabulary entry. The goal is corpus-collision avoidance, not semantic strength.

## Two types of delimiters

- **String delimiter** — markup the model recognizes from training data. Encodes into multiple token IDs.
- **Atomic added token** — explicit tokenizer entry mapping to one ID. Requires embedding, training exposure, matching tokenizer deployment.

## Why markers tend to be long

1. **Corpus-collision avoidance** — generic strings like `<end>` or `[INST]` appear in HTML, docs, code, benchmarks, user content. Deliberately unusual markers avoid accidental collision.
2. **Clear parsing** — wrappers like `<|...|>` make structure obvious to renderers and parsers.
3. **Namespace separation** — separate markers for roles, tool calls, outputs, reasoning, etc. Long names reduce human mistakes.
4. **Tokenizer behavior** — long strings may already be registered as one vocabulary ID. If not registered, they become many subword tokens and cost more.

## Recommended naming convention

```text
<|atom:tinylab:v0:turn:user:start|>              → U+F0000
<|atom:tinylab:v0:turn:assistant:start|>         → U+F0001
<|atom:tinylab:v0:reasoning:start|>          → U+F0002
<|atom:tinylab:v0:reasoning:end|>            → U+F0003
<|atom:tinylab:v0:tool_call:start|>            → U+F0004
<|atom:tinylab:v0:tool_call:end|>              → U+F0005
<|atom:tinylab:v0:tool_result:start|>          → U+F0006
<|atom:tinylab:v0:tool_result:end|>            → U+F0007
<|atom:tinylab:v0:turn:user:end|>              → U+F0008
<|atom:tinylab:v0:turn:assistant:end|>         → U+F0009
<|atom:tinylab:v0:answer:start|>             → U+F000D
<|atom:tinylab:v0:answer:end|>               → U+F000E
```

Design rationale:
- `atom` — delimiter envelope (matches the ``<| ... |>`` syntax)
- `tinylab` — project namespace (collision-resistant prefix)
- `v0` — protocol version (increment for breaking changes)
- Each code point is a PUA character (U+F0000+), encoded as 4 UTF-8 bytes
- The UnicodeTokenizer byte-encodes everything naturally — no fixed-ID reservation
- ASCII-only symbolic names for the mapping table (survives JSON/YAML/HTTP)
- `turn:assistant:end` serves as the record boundary marker (replaces the former `eot`)

## Rules for a protocol

- A turn has exactly one end marker (`turn:user:end` or `turn:assistant:end`).
- Only the assistant can emit a tool_call region.
- Tool results are injected by the runtime, never user-authored.
- A tool call must contain valid JSON or a constrained grammar.
- An answer cannot contain reasoning delimiters.
- The renderer ignores user-supplied strings that resemble reserved markup as authority; it preserves them as content.

## Security note

A weird delimiter lowers accidental collisions but does **not** solve prompt injection. Authority must come from message serialization and model/server roles, not from the rarity of a textual tag.

## References

- [[special-token-categories]]
- [[token-primitives]]
- [[think-prune-train]]
