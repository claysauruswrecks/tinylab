"""Protocol special-token PUA code-point registry.

Each atomic special token is mapped to a single PUA code point in
the SPUA-A block (U+F0000–U+FFFFD).  UTF-8 encodes these as 4 bytes,
so the UnicodeTokenizer's byte encoder handles them naturally — no
fixed-ID reservation needed.

Canonical names use the full display form with namespace prefix and
delimiter wrapper: ``<|atom:tinylab:v0:category:name|>``.  This is
the string used in training data, inference prompts, snapshot display,
and all text-based detection code.  No abbreviated or partial names
exist anywhere in the codebase.
"""

from __future__ import annotations

#: Mapping from canonical display name -> PUA code point (U+F0000+).
#: Each code point encodes as 4 UTF-8 bytes -> 4 token IDs.
#: Canonical form: <|atom:tinylab:v0:category:name|>
SPECIAL_TOKEN_PUA: dict[str, int] = {
    # Turn boundaries
    "<|atom:tinylab:v0:turn:user:start|>": 0xF0000,
    "<|atom:tinylab:v0:turn:user:end|>": 0xF0008,
    "<|atom:tinylab:v0:turn:assistant:start|>": 0xF0001,
    "<|atom:tinylab:v0:turn:assistant:end|>": 0xF0009,
    # Assistant reasoning block
    "<|atom:tinylab:v0:turn:assistant:reasoning:start|>": 0xF0002,
    "<|atom:tinylab:v0:turn:assistant:reasoning:end|>": 0xF0003,
    # Tool call block (reserved for future)
    "<|atom:tinylab:v0:tool_call:start|>": 0xF0004,
    "<|atom:tinylab:v0:tool_call:end|>": 0xF0005,
    "<|atom:tinylab:v0:tool_result:start|>": 0xF0006,
    "<|atom:tinylab:v0:tool_result:end|>": 0xF0007,
    # User reasoning block (collaborative sessions)
    "<|atom:tinylab:v0:turn:user:reasoning:start|>": 0xF000A,
    "<|atom:tinylab:v0:turn:user:reasoning:end|>": 0xF000B,
    # User tool call block (collaborative sessions)
    "<|atom:tinylab:v0:turn:user:tool_call:start|>": 0xF000C,
    "<|atom:tinylab:v0:turn:user:tool_call:end|>": 0xF000F,
    # Assistant answer block
    "<|atom:tinylab:v0:turn:assistant:answer:start|>": 0xF000D,
    "<|atom:tinylab:v0:turn:assistant:answer:end|>": 0xF000E,
}

#: Mapping from PUA code point -> canonical display name (reverse lookup).
PUA_TO_NAME: dict[int, str] = {v: k for k, v in SPECIAL_TOKEN_PUA.items()}

#: Ordered list of canonical display names (same order as SPECIAL_TOKEN_PUA keys).
SPECIAL_TOKEN_NAMES: list[str] = list(SPECIAL_TOKEN_PUA.keys())


def pua_to_str(code_point: int) -> str:
    """Convert a PUA code point to its Unicode character."""
    return chr(code_point)


def name_to_pua(name: str) -> int:
    """Get the PUA code point for a canonical display name."""
    return SPECIAL_TOKEN_PUA[name]


def name_to_str(name: str) -> str:
    """Convert a canonical display name to its PUA character string."""
    return pua_to_str(name_to_pua(name))
