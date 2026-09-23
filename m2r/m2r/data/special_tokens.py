"""Protocol special-token registry for the Unicode tokenizer.

These atomic vocabulary entries are assigned fixed IDs 0-10 so that
the Unicode byte-encoding starts at ID 11 instead of 0.  BPE tokenizers
are unaffected — they remain 100% identical to the original paper.
"""

from __future__ import annotations

SPECIAL_TOKENS: list[str] = [
    "<|scx:v1:turn:user|>",
    "<|scx:v1:turn:assistant|>",
    "<|scx:v1:reasoning:start|>",
    "<|scx:v1:reasoning:end|>",
    "<|scx:v1:tool_call:start|>",
    "<|scx:v1:tool_call:end|>",
    "<|scx:v1:tool_result:start|>",
    "<|scx:v1:tool_result:end|>",
    "<|scx:v1:final:start|>",
    "<|scx:v1:final:end|>",
    "<|scx:v1:eot|>",
]

#: Mapping from special token string → its reserved integer ID (0-10).
TOKEN_IDS: dict[str, int] = {token: i for i, token in enumerate(SPECIAL_TOKENS)}
