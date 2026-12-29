---
source_url: https://huggingface.co/docs/tokenizers/main/api/added-tokens
ingested: 2026-12-28
kind: web-capture
title: "Added Tokens"
sha256: d3a76de66e3821b7ad93cde3f8a977810dbf05aa691f9af1ac8c08fe7dcd175a
---
Tokenizers documentation

Added Tokens

[installation from source](https://huggingface.co/docs/tokenizers/installation#installation-from-sources). If you'd like regular pip install, checkout the latest stable version (

[v1.0.1](https://huggingface.co/docs/tokenizers/v1.0.1/api/added-tokens)).

#  Added Tokens

> **TODO — coming soon.** Reference documentation on this page is not generated yet: the
> rc0 bindings do not expose all of these APIs. It comes back with them, along with the
> other bindings. See [`REQUIRED_FOR_V1.md`](https://github.com/huggingface/tokenizers/blob/main/REQUIRED_FOR_V1.md) for the full list.

> **Interaction with the pre-tokenizer.** During `encode`, added / special tokens
> are matched as literals on the raw input, then again on each normalized segment, **before** the pre-tokenizer runs. Spans that match an `AddedToken` never reach `Split`, `Digits`, ByteLevel regex splits, and so on. That is intentional.
>
> If you need a custom split (for example RTL 3-digit groups) to apply to those
> strings, put the pieces in the **model vocabulary** instead of calling `add_tokens()`. See the [pipeline overview](https://huggingface.co/docs/tokenizers/main/pipeline) and [#1957](https://github.com/huggingface/tokenizers/issues/1957).

[Update on GitHub](https://github.com/huggingface/tokenizers/blob/main/docs/source-doc-builder/api/added-tokens.mdx)
