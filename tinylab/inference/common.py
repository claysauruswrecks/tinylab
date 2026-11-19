"""Shared inference helpers.

Consolidated from tinylab/infer.py and tinylab/api_server.py to avoid
code duplication. All functions are pure or use minimal state.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import TYPE_CHECKING, Literal

import torch

if TYPE_CHECKING:
    from torch import Tensor


# ── Tokenizer helpers ──────────────────────────────────────────────────


def ids_to_text_unicode(ids: list[int]) -> str:
    """Decode token IDs using unicode tokenizer (character-level)."""
    return "".join(chr(i) if 32 <= i < 127 else f"<{i}>" for i in ids)


def ids_to_text_amx(ids: list[int]) -> str:
    """Decode token IDs using AMX BPE tokenizer."""
    tokens = [f"[{i}]" for i in ids]
    return "".join(tokens)


def load_tokenizer(tokenizer_type: str = "amx_bpe"):
    """Load a tokenizer backend.

    Returns (tokenizer_or_none, ids_to_text_func).
    """
    if tokenizer_type == "amx_bpe":
        from tokenizers import Tokenizer

        amx_path = Path(__file__).parent / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
        return Tokenizer.from_file(str(amx_path)), ids_to_text_amx
    return None, ids_to_text_unicode


# ── Prompt building ────────────────────────────────────────────────────


def build_prompt(
    prompt: str,
    system: str = "",
    chat_history: list[dict[str, str]] | None = None,
    tokenizer_type: str = "amx_bpe",
) -> str:
    """Build a prompt string for the M2R composition model.

    Handles both system prompt and chat history formatting.
    """
    # Build the conversation history part
    conversation = ""
    if chat_history:
        for turn in chat_history:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            if role == "user":
                conversation += f"<|atom:tinylab:v0:turn:user:start|>{content}"
            elif role == "assistant":
                conversation += f"<|atom:tinylab:v0:turn:assistant:start|>{content}"
            elif role == "system":
                conversation += f"<|atom:tinylab:v0:turn:system:start|>{content}"

    # Build the full prompt
    full_prompt = ""
    if system:
        full_prompt += f"<|atom:tinylab:v0:turn:system:start|>{system}"
    full_prompt += conversation

    # Add the current user message
    full_prompt += f"<|atom:tinylab:v0:turn:user:start|>{prompt}"

    return full_prompt


# ── Generation decoding ────────────────────────────────────────────────


def decode_generation(
    tokens: list[int],
    ids_to_text: callable,  # type: ignore[type-arg]
    tokenizer_type: str = "amx_bpe",
) -> str:
    """Decode generated token IDs to text, stopping at assistant marker."""
    # Stop at assistant marker
    stop_token = 49 if tokenizer_type == "unicode" else 6
    if stop_token in tokens:
        tokens = tokens[: tokens.index(stop_token)]

    text = ids_to_text(tokens)
    return text


# ── Sampling ───────────────────────────────────────────────────────────


def sample_top_p(logits: Tensor, temperature: float = 1.0, top_p: float = 0.95) -> int:
    """Sample from logits using top-p (nucleus) sampling.

    Args:
        logits: Raw model logits, shape (vocab_size,).
        temperature: Sampling temperature.
        top_p: Cumulative probability threshold.

    Returns:
        Sampled token ID.
    """
    if temperature != 1.0:
        logits = logits / temperature

    # Apply temperature and convert to probabilities
    probs = torch.softmax(logits, dim=-1)

    # Sort probabilities in descending order
    sorted_probs, indices = torch.sort(probs, dim=0, descending=True)

    # Create cumulative sum
    cum_sum_probs = torch.cumsum(sorted_probs, dim=0)

    # Mask out tokens with cumulative probability below threshold
    masked_probs = sorted_probs.clone()
    masked_probs[cum_sum_probs > top_p] = 0

    # Renormalize
    masked_probs = masked_probs / masked_probs.sum()

    # Sample from the remaining tokens
    return torch.multinomial(masked_probs, 1).item()


# ── Sequence padding ──────────────────────────────────────────────────


def pad_sequence(
    tokens: list[int],
    target_len: int,
    pad_token_id: int,
    swa_window: int | None = None,
) -> tuple[list[int], list[int]]:
    """Pad tokens to target length with attention mask.

    Args:
        tokens: Input token IDs.
        target_len: Desired sequence length.
        pad_token_id: Token ID to use for padding.
        swa_window: Sliding window attention size (optional).

    Returns:
        (padded_tokens, attention_mask) where mask is 1 for real tokens, 0 for padding.
    """
    tokens = list(tokens)  # Ensure mutable copy
    current_len = len(tokens)

    if current_len >= target_len:
        # Truncate if too long
        return tokens[:target_len], [1] * target_len

    # Pad to target length
    pad_len = target_len - current_len
    tokens.extend([pad_token_id] * pad_len)

    # Build attention mask (1 for real tokens, 0 for padding)
    mask = [1] * current_len + [0] * pad_len

    return tokens, mask


# ── SWA window detection ──────────────────────────────────────────────


def get_swa_window(model) -> int | None:
    """Detect the sliding window attention size from model config.

    Returns None if no SWA is detected.
    """
    # Try multiple ways to access the config
    c = getattr(model, "c", None) or getattr(model, "_c", None)
    if c is not None:
        # Check for composition model n_rounds
        n_rounds = getattr(c.model, "n_rounds", None)
        if n_rounds is not None and n_rounds > 0:
            # Each round has its own window
            window = getattr(c.model, "window", None)
            if window is not None:
                return int(window)
        # Try direct window attribute
        window = getattr(c.model, "window", None)
        if window is not None:
            return int(window)

    # Try accessing block-level window
    blocks = getattr(model, "blocks", None)
    if blocks is not None:
        first_block = blocks[0] if isinstance(blocks, list) else blocks
        window = getattr(first_block, "window", None)
        if window is not None:
            return int(window)

    return None
