---
---
title: Token Primitives and Atomicity
created: 2026-09-21
updated: 2026-09-21
type: concept
tags: [token, protocol, special-tokens]
sources: [raw/articles/special-token-design-principles.md]
confidence: high
state: draft
---

# Token Primitives and Atomicity

Understanding the difference between string delimiters and atomic tokenizer tokens, and why atomicity matters more than length.

## Two outcomes for the same string

| Setup | Model sees | Implication |
|---|---|---|
| Existing token in model vocabulary | One token ID | Cheap and reliably recognizable, if the model was trained with it |
| Newly added tokenizer token + training | One new token ID with a learned embedding | Works after embedding/head updates and adequate training exposure |
| Plain text never added to tokenizer | A sequence of subword/byte tokens | Can still work as a textual pattern, but longer in context |
| Newly added at inference only | One random/untrained token embedding | Usually harmful or meaningless |

## Hugging Face tokenizer behavior

`add_special_tokens` creates vocabulary entries when necessary and prevents splitting. Adding tokens also requires matching model-vocabulary handling. A model learns the **role** of a control token from training examples — not from its spelling.

For an already-trained base model, the safest approach: **do not add new reserved IDs unless you are going to fine-tune properly.** First use the model's native chat-template and special IDs.

## `skip_special_tokens` pitfall

- A token marked `special=True` may be omitted when decoding with `skip_special_tokens=True`.
- Correct for BOS, EOS, PAD, and often role boundaries.
- But you might want tool-call or reasoning delimiters visible in generated output so your agent runtime can parse them.
- Make it an **atomic added token but not necessarily a decoding-hidden special token**, depending on your serving stack.

## SentencePiece distinction

- **Control** symbols are handled specially and not emitted in normal decoding.
- **User-defined** symbols can appear normally and are treated as indivisible.
- This maps well to keeping EOS/role tokens internal while retaining machine-visible tool delimiters where needed.

## References

- [[special-token-design]]
- [[special-token-categories]]
- [[bpe-adversarial-vulnerabilities]] — BPE exploitation via homoglyphs, variation selectors, ZW characters, and special-token string injection
- [[vocab-surgery]] — Why BPE vocab design matters at tiny-model scale
