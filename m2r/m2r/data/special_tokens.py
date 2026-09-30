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
    # Quiet-STaR-Lite reasoning tokens (namespaced under scx:v1)
    "<|scx:v1:think|>",
    "<|scx:v1:/think|>",
    "<|scx:v1:answer|>",
    "<|scx:v1:/answer|>",
]

#: Mapping from special token string → its reserved integer ID (0-10).
TOKEN_IDS: dict[str, int] = {token: i for i, token in enumerate(SPECIAL_TOKENS)}

# Alias for callers that prefer TOKEN_ID_MAP (plan convention).
TOKEN_ID_MAP: dict[str, int] = TOKEN_IDS


def register_special_tokens(tokenizer: object) -> None:
    """Register all 11 protocol tokens on a tokenizer.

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
        AssertionError: If a BPE tokenizer returns IDs outside [0, 10].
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
