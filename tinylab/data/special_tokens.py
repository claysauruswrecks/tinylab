"""Protocol special-token PUA code-point registry.

Each atomic special token is mapped to a single PUA code point in
the SPUA-A block (U+F0000–U+FFFFD).  UTF-8 encodes these as 4 bytes,
so the UnicodeTokenizer's byte encoder handles them naturally — no
fixed-ID reservation needed.

Naming convention: ``atom:tinylab:v0:category:name``
- ``atom`` — delimiter envelope (matches the ``<| ... |>`` syntax)
- ``tinylab`` — project namespace (collision-resistant prefix)
- ``v0`` — protocol version (increment for breaking changes)
- ASCII only, survives JSON/YAML/HTTP/terminals/databases
"""

from __future__ import annotations

#: Mapping from symbolic name -> PUA code point (U+F0000+).
#: Each code point encodes as 4 UTF-8 bytes -> 4 token IDs.
SPECIAL_TOKEN_PUA: dict[str, int] = {
    # Turn boundaries
    "turn:user": 0xF0000,
    "turn:assistant": 0xF0001,
    # Reasoning block
    "reasoning:start": 0xF0002,
    "reasoning:end": 0xF0003,
    # Tool call block (reserved for future)
    "tool_call:start": 0xF0004,
    "tool_call:end": 0xF0005,
    "tool_result:start": 0xF0006,
    "tool_result:end": 0xF0007,
    # Final answer block
    "final:start": 0xF0008,
    "final:end": 0xF0009,
    # End-of-turn
    "eot": 0xF000A,
    # Quiet-STaR-Lite reasoning tokens
    "think": 0xF000B,
    "answer": 0xF000C,
    # Reserved for future use
    "answer:start": 0xF000D,
    "answer:end": 0xF000E,
}

#: Mapping from PUA code point -> symbolic name (reverse lookup).
PUA_TO_NAME: dict[int, str] = {v: k for k, v in SPECIAL_TOKEN_PUA.items()}

#: Ordered list of symbolic names (same order as SPECIAL_TOKEN_PUA keys).
SPECIAL_TOKEN_NAMES: list[str] = list(SPECIAL_TOKEN_PUA.keys())


def pua_to_str(code_point: int) -> str:
    """Convert a PUA code point to its Unicode character."""
    return chr(code_point)


def name_to_pua(name: str) -> int:
    """Get the PUA code point for a symbolic name."""
    return SPECIAL_TOKEN_PUA[name]


def name_to_str(name: str) -> str:
    """Convert a symbolic name to its PUA character string."""
    return pua_to_str(name_to_pua(name))
