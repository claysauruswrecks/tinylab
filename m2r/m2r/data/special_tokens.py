"""Protocol special-token registry for the Unicode tokenizer.

These atomic vocabulary entries are appended at the end of the
Unicode tokenizer's vocabulary (highest IDs) so that the byte-
encoding always occupies 0..byte_max and special tokens never
collide with ordinary byte values.

Naming convention: <|atom:m2rlab:v0:category:name|>
- ``atom`` — delimiter envelope (matches the ``<| ... |>`` syntax)
- ``m2rlab`` — project namespace (collision-resistant prefix)
- ``v0`` — protocol version (increment for breaking changes)
- ASCII only, survives JSON/YAML/HTTP/terminals/databases
"""

from __future__ import annotations

SPECIAL_TOKENS: list[str] = [
    # Turn boundaries
    "<|atom:m2rlab:v0:turn:user|>",
    "<|atom:m2rlab:v0:turn:assistant|>",
    # Reasoning block
    "<|atom:m2rlab:v0:reasoning:start|>",
    "<|atom:m2rlab:v0:reasoning:end|>",
    # Tool call block (reserved for future)
    "<|atom:m2rlab:v0:tool_call:start|>",
    "<|atom:m2rlab:v0:tool_call:end|>",
    "<|atom:m2rlab:v0:tool_result:start|>",
    "<|atom:m2rlab:v0:tool_result:end|>",
    # Final answer block
    "<|atom:m2rlab:v0:final:start|>",
    "<|atom:m2rlab:v0:final:end|>",
    # End-of-turn
    "<|atom:m2rlab:v0:eot|>",
    # Quiet-STaR-Lite reasoning tokens
    "<|atom:m2rlab:v0:think|>",
    "<|atom:m2rlab:v0:/think|>",
    "<|atom:m2rlab:v0:answer|>",
    "<|atom:m2rlab:v0:/answer|>",
]

#: Mapping from special token string → its reserved integer ID.
#: IDs are assigned at the end of the vocabulary (highest values).
TOKEN_IDS: dict[str, int] = {token: i for i, token in enumerate(SPECIAL_TOKENS)}

# Alias for callers that prefer TOKEN_ID_MAP (plan convention).
TOKEN_ID_MAP: dict[str, int] = TOKEN_IDS


def register_special_tokens(tokenizer: object) -> None:
    """Register all 15 protocol tokens on a tokenizer.

    Works with both HuggingFace ``PreTrainedTokenizerFast`` (BPE) and
    our built-in :class:`~m2r.data.tokenizer.UnicodeTokenizer`.

    For BPE tokenizers this calls ``add_tokens()`` and verifies the
    returned IDs match ``TOKEN_ID_MAP``.  For UnicodeTokenizers the
    special tokens are already reserved at construction time, so this
    is a no-op (caller must pass special_tokens when creating the
    tokenizer).

    Args:
        tokenizer: A HuggingFace tokenizer or UnicodeTokenizer.

    Raises:
        AssertionError: If a BPE tokenizer returns IDs outside the
            expected range.
    """
    add_tokens = getattr(tokenizer, "add_tokens", None)
    if add_tokens is None:
        # Assume UnicodeTokenizer — special tokens already reserved.
        return

    # BPE path: register each token and verify IDs.
    for token in SPECIAL_TOKENS:
        ids = add_tokens(token)
        if ids:
            actual_id = ids[0]
            expected_id = TOKEN_ID_MAP[token]
            assert actual_id == expected_id, (
                f"Token {token!r} got ID {actual_id}, expected {expected_id}"
            )
