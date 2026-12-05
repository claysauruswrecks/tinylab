---
---
title: Special Token Categories for Reasoning
created: 2026-09-21
updated: 2026-09-21
type: concept
tags: [token, reasoning, protocol, special-tokens]
sources: [raw/articles/special-token-categories-for-reasoning.md]
confidence: high
state: draft
---

# Special Token Categories for Reasoning

High-value token categories for reasoning model protocols. Not magic primitives — control and structure markers.

## High-value categories

| Purpose | Recommended token(s) | When it helps |
|---|---|---|
| Reasoning boundary | `<think>`, `</think>` or `<analysis>`, `</analysis>` | Separating scratch work from user-facing response |
| Final-answer boundary | `<final>`, `</final>` | Reliable answer extraction; reward-format enforcement |
| Step planning | `<plan>`, `</plan>` | Long-horizon decomposition, multi-step tasks |
| Step boundary | `<step>`, `</step>` | Preventing unstructured reasoning; aiding process supervision |
| Verification | `<verify>`, `<check>`, `<critic>` | Arithmetic, code, constraints, factual consistency |
| Revision/backtracking | `<rethink>`, `<backtrack>` | Search-like reasoning, recovering from bad assumptions |
| Uncertainty/clarification | `<assumptions>`, `<unknowns>`, `<clarify>` | Engineering estimates, underspecified requests |
| Tool calls | `<tool_call>`, `</tool_call>`, `<tool_result>` | Agents that browse, calculate, execute code |
| Evidence/citations | `<evidence>`, `<source>`, `<citation>` | Retrieval-grounded reasoning, report generation |
| Stop/termination | `<eot>`, `<end_of_turn>` | Preventing answer bleed, tool-loop errors |

## Training priority order

1. **Native chat-template tokens** — preserve the base model's BOS/EOS, turn delimiters, role headers, tool-call format.
2. **`<think>` / `</think>` plus `<final>` / `</final>`** — clean split lets you train on reasoned solutions while serving only the final segment. Most broadly useful.
3. **`<plan>` and `<verify>`** — add when your data and reward model distinguish planning and checking.
4. **Strict tool boundaries** — for agentic systems, tool-call/result framing is often more valuable than CoT formatting.
5. **Learned planning IDs** — only after you have enough trajectory data to assign meaningful latent plan classes.

## Tokens to deprioritize

Tokens like `Wait`, `Hmm`, `Therefore`, `Actually` can correlate with correction patterns but are not universal control codes. Use as probes in ablations, not as backbone of a production interface.

## Design rules for protocol

- Reserve actual tokenizer entries only for tokens that must be atomic and reliably machine-parsed.
- Use normal textual headings for concepts that do not need vocabulary-level semantics.
- Keep the vocabulary small; each new token requires embedding initialization and training exposure.
- Apply the exact same formatting at training, evaluation, and serving.
- Evaluate ablations: baseline template vs. reasoning delimiters vs. planner/verifier vs. tool protocol.

## References

- [[special-token-design]]
- [[token-primitives]]
- [[think-prune-train]]
