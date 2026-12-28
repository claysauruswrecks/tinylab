---
source_url: local ingest (no URL recorded)
ingested: 2026-09-22
sha256: a4fd93f49df91a99168d2d8f00d97e5e04a3baab61b7e5011cf30a4d87219b6a
---
<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# I’ve seen some long special tokens what’s up with that? What’s the best chars to use for denoting special tokens? Longer is better due to less chance of collision with corpus?

Yes—long “special tokens” are mostly about making a delimiter **syntactically unmistakable**, not about making it semantically stronger. A long delimiter reduces the odds that ordinary text, scraped web data, code, or a user prompt accidentally contains the exact sequence, but it should not be excessively long or assumed to be one tokenizer token.

The important distinction is:

- **A string delimiter** is markup the model recognizes because it saw that pattern in its data/template. It may encode into several token IDs.
- **An atomic added token** is an explicit tokenizer-vocabulary entry that always maps to one ID. It needs an embedding, training exposure, and matching tokenizer/model deployment.

Hugging Face’s tokenizer APIs can register special/added tokens so they are not split; SentencePiece similarly supports user-defined symbols as indivisible tokens.[^1][^2]

## Why some markers are long

You’ll see formats such as:

```text
<|start_header_id|>assistant<|end_header_id|>
<|eot_id|>
<|begin_of_text|>
<|im_start|>assistant
<|im_end|>
<｜tool▁calls▁begin｜>
```

They tend to be long for four practical reasons:

1. **Corpus-collision avoidance.** A generic string like `<end>` or `[INST]` can occur in HTML, documentation, source code, benchmark data, or user content. A deliberately unusual marker such as `<|end_of_turn_7f3c|>` is far less likely to appear accidentally.
2. **Clear parsing.** Wrappers like `<| … |>` make it easy for a chat-template renderer, server, or tool parser to recognize structure without ambiguities around ordinary prose.
3. **Namespace separation.** A model might need separate markers for message roles, tool calls, tool outputs, FIM, images, audio, citations, padding, and reasoning. Long, self-describing names reduce human operational mistakes.
4. **Tokenizer behavior.** In many model families those long-looking strings are already registered as one vocabulary ID. Their character count is then mostly irrelevant to context consumption: one atomic vocabulary item costs one model token. If they are *not* registered, the same text can become many subword/byte tokens and cost more. Added/special tokens are protected from normal splitting by tokenizer machinery.[^3][^1]

## Is longer better?

**Up to a point—but collision resistance is the reason, not length itself.**

A good special-token string should be:

- Very unlikely in natural language, code, HTML/XML, JSON, Markdown, logs, or your training corpus.
- Easy to distinguish and parse deterministically.
- Stable across training, evaluation, and inference.
- Visually readable enough that you can debug transcripts.
- Supported exactly by the tokenizer and chat template you deploy.

A bad choice:

```text
<think>
</think>
<answer>
<tool>
```

These are readable and convenient, but they occur frequently in web data, XML/HTML-like code, existing LLM datasets, and user prompts. They are fine for a controlled prototype, but not ideal as **security or trust boundaries**.

A better custom namespace:

```text
<|scx_reasoning_begin_8c2f|>
<|scx_reasoning_end_8c2f|>
<|scx_tool_call_begin_8c2f|>
<|scx_tool_result_end_8c2f|>
<|scx_turn_end_8c2f|>
```

The `scx` prefix names your protocol, while `8c2f` is a fixed namespace nonce. This is reasonably readable and has an extremely low accidental-collision probability without becoming obnoxious.

An even cleaner option is a common envelope plus a structured payload:

```text
<|scx:v1:tool_call|>
{"name":"rack_power","arguments":{"gpu_w":700,"count":8}}
<|scx:v1:end|>
```

This reduces the number of reserved marker types while retaining a versioned, machine-parsable protocol.

## Character choices

For new boundaries, I would use **ASCII punctuation plus a reserved ASCII namespace**:

```text
<|scx:reasoning:start|>
<|scx:reasoning:end|>
<|scx:tool_call:start|>
<|scx:tool_result:end|>
<|scx:turn:end|>
```

Why this is a good default:

- ASCII survives JSON, shell tools, YAML, HTTP, logs, databases, source control, and terminals without Unicode normalization surprises.
- `<|` and `|>` are visually distinctive and uncommon as an exact pair in ordinary prose.
- Colons organize fields cleanly.
- A version segment allows protocol evolution: `<|scx:v2:tool_call:start|>`.
- The names are readable when you inspect a failed trace.


### Avoid these choices

| Choice | Why to avoid it |
| :-- | :-- |
| Bare English words such as `THINK`, `END`, `STOP` | Very high collision probability and likely ordinary tokenizer behavior |
| XML-like `<think>` / `</think>` as trusted system delimiters | Common enough to be injected or found in web/code corpora |
| Markdown fences such as \`\`\`tool | Collides with ordinary documentation and code generation |
| Unicode lookalikes or exotic glyphs | Copy/paste, normalization, tokenizer, display, and shell/logging failures |
| Whitespace-dependent strings | Fragile with preprocessing, templating, and prompt serialization |
| Random new per-request markers | The model cannot learn their semantics unless it receives a stable scheme; use random values only as external parser/session sentinels, not as learned model controls |
| Extremely long UUID-style markers everywhere | Low collision risk, but poorer readability and possibly a large token overhead if they are not atomic tokenizer entries |

## Atomicity matters more than length

Suppose you use:

```text
<|scx:tool_call:start|>
```

There are two very different outcomes:


| Setup | Model sees | Implication |
| :-- | :-- | :-- |
| Existing token in model vocabulary | One token ID | Cheap and reliably recognizable, assuming the model was trained with it |
| Newly added tokenizer token + training | One new token ID with a learned embedding | Works after embedding/head updates and adequate training exposure |
| Plain text never added to tokenizer | A sequence of subword/byte tokens | Can still work as a textual pattern, but it is longer in context and only has the behavior taught through the pattern |
| Newly added at inference only | One random/untrained token embedding | Usually harmful or meaningless |

The Hugging Face API notes that `add_special_tokens` creates vocabulary entries when necessary and prevents splitting; adding tokens also requires matching model-vocabulary handling. [^1] A model learns the *role* of a control token from training examples—not from its spelling.

For an already-trained base model, the safest approach is usually: **do not add new reserved IDs unless you are going to fine-tune properly.** First use the model’s native chat-template and special IDs. Different model families already have different learned message delimiters and formatting rules. [^4]

## “Special” versus visible protocol tokens

There is a subtle implementation pitfall in Hugging Face-style stacks:

- A token marked `special=True` may be omitted when decoding with `skip_special_tokens=True`.
- That’s correct for BOS, EOS, PAD, and often role boundaries.
- But you might want `<|tool_call:start|>` or `<|reasoning:start|>` visible in generated output so your agent runtime can parse it.

In that case, make it an **atomic added token but not necessarily a decoding-hidden special token**, depending on your serving stack and protocol. The `AddedToken` configuration also controls matching behavior such as whole-word matching, whitespace stripping, and whether matching happens after normalization. [^5][^6]

For an agent runtime, I would generally keep these hidden/internal:

```text
<|scx:bos|>
<|scx:eot|>
<|scx:pad|>
```

And make these available to your parser or stream processor:

```text
<|scx:tool_call:start|>
<|scx:tool_call:end|>
<|scx:tool_result:start|>
<|scx:tool_result:end|>
```

Whether users ever see the latter is a product choice; the model/server can parse them and redact them before display.

## Recommended design for a local reasoning agent

For a controlled local SFT/DPO/RL pipeline, use a small, versioned vocabulary:

```text
<|scx:v1:turn:user|>
<|scx:v1:turn:assistant|>
<|scx:v1:reasoning:start|>
<|scx:v1:reasoning:end|>
<|scx:v1:tool_call:start|>
<|scx:v1:tool_call:end|>
<|scx:v1:tool_result:start|>
<|scx:v1:tool_result:end|>
<|scx:v1:final:start|>
<|scx:v1:final:end|>
<|scx:v1:eot|>
```

Then build a few strict invariants into your data and evaluator:

- A turn has exactly one `<|scx:v1:eot|>`.
- Only the assistant can emit a `tool_call` region.
- Tool results are injected by the runtime, never accepted as user-authored data.
- A tool call must contain valid JSON or a constrained grammar.
- A final answer cannot contain tool-call delimiters.
- The renderer ignores user-supplied strings that resemble reserved markup as **authority**; it preserves/escapes them as content.
- Reasoning is either redacted before presentation or emitted in a separately permissioned stream.

The key security point: a weird delimiter lowers accidental collisions, but it does **not** solve prompt injection. An attacker can type your exact special-string sequence. Authority must come from the message serialization and model/server roles, not from the rarity of a textual tag.

## Practical recommendation

For an existing model such as a Qwen/Llama-family local instruct checkpoint:

1. Preserve the exact built-in chat template and special IDs.
2. Use its established tool-call schema if it has one.
3. If you only need formatting, try a multi-token textual convention first:

```text
<|scx:v1:verify:start|>
...
<|scx:v1:verify:end|>
```

4. If you need stable, low-overhead machine parsing, register a **small fixed set** as atomic tokens, resize embeddings, and train the embedding and LM head on ample examples using them.
5. Test the literal encode/decode result, stream parsing, `skip_special_tokens` behavior, quantized serving compatibility, and behavior under user-injected lookalike delimiters before standardizing it.

SentencePiece’s distinction is useful here: *control* symbols are handled specially and not emitted in normal decoding, while *user-defined* symbols can appear normally and are treated as indivisible. That maps well to keeping EOS/role tokens internal while retaining machine-visible tool delimiters where needed. [^2]

<span style="display:none">[^10][^11][^12][^13][^14][^15][^7][^8][^9]</span>

<div align="center">⁂</div>

[^1]: https://huggingface.co/docs/tokenizers/api/tokenizer

[^2]: https://google.github.io/sentencepiece/doc/special_symbols/

[^3]: https://deepwiki.com/huggingface/tokenizers/2.1-tokenization-pipeline

[^4]: https://huggingface.co/learn/agents-course/en/unit1/messages-and-special-tokens

[^5]: https://huggingface.co/docs/tokenizers/en/api/added-tokens

[^6]: https://huggingface.co/docs/tokenizers/main/api/added-tokens

[^7]: https://github.com/huggingface/tokenizers

[^8]: https://github.com/huggingface/transformers/blob/main/docs/source/en/main_classes/tokenizer.md

[^9]: https://github.com/google/sentencepiece

[^10]: https://ashford-publishing.com/blog/special-chat-tokens-llm-training

[^11]: https://discuss.huggingface.co/t/how-to-understand-the-special-tokens/170916

[^12]: https://langcopilot.com/posts/2025-09-23-how-to-add-special-tokens-llms

[^13]: https://discuss.huggingface.co/t/word-level-tokenizer-pulls-special-tokens-out-of-pretokenized-strings/161708

[^14]: https://discuss.huggingface.co/t/sentencepiece-user-defined-symbols-and-fast-tokenizers/52208

[^15]: https://www.salmanq.com/blog/llm-special-tokens/


## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
