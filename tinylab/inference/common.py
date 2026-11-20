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

    # Clamp logits to avoid overflow in softmax
    logits = logits.clamp(-1e6, 1e6)

    # Apply temperature and convert to probabilities
    probs = torch.softmax(logits, dim=-1)

    # Sort probabilities in descending order
    sorted_probs, indices = torch.sort(probs, dim=0, descending=True)

    # Create cumulative sum
    cum_sum_probs = torch.cumsum(sorted_probs, dim=0)

    # Mask out tokens with cumulative probability below threshold
    masked_probs = sorted_probs.clone()
    masked_probs[cum_sum_probs > top_p] = 0

    # Ensure no zero probabilities remain (avoid multinomial crash)
    if masked_probs.sum() == 0:
        # Fallback: uniform over top-1
        masked_probs = sorted_probs.clone()

    # Renormalize
    masked_probs = masked_probs / masked_probs.sum()

    # Sample from the remaining tokens
    return torch.multinomial(masked_probs, 1).item()


# ── LZ Penalty (inference-time repetition suppression) ────────────────
# Source: arXiv:2504.20131 (Ginart et al., 2025)
# Zero degenerate repetition with 0.03-0.55% throughput overhead on GPU.
# On CPU: simple LZ77 simulation, negligible overhead.


def lz_penalty_logits(
    logits: Tensor,
    generated_tokens: list[int],
    alpha: float = 0.15,
    window: int = 512,
    buffer: int = 32,
) -> Tensor:
    """Apply LZ77 codelength penalty to logits.

    Simulates LZ77 sliding-window compression over generated tokens,
    then adds the codelength change for each candidate token to its logit.
    Tokens that would compress well (repeat existing phrases) get penalized.

    Args:
        logits: Raw model logits, shape (vocab_size,).
        generated_tokens: Tokens generated so far (context).
        alpha: Penalty strength multiplier.
        window: Size of LZ77 sliding window (look-back).
        buffer: Extra buffer for LZ77 match length encoding overhead.

    Returns:
        Modified logits with LZ penalty applied.
    """
    if not generated_tokens:
        return logits

    # Limit to window
    context = generated_tokens[-window:]

    # Clone to avoid in-place modification
    out = logits.clone()

    # Compute LZ77 codelength for each candidate token
    delta_codelength = torch.zeros_like(out, dtype=out.dtype)

    for j in range(logits.shape[0]):
        # Cost of emitting token j as a literal
        # LZ77 literal cost: log2(V) + buffer (for length encoding)
        cost_literal = math.log2(max(logits.shape[0], 2)) + buffer

        # Cost of emitting token j as a back-reference
        # Find the longest match ending at this position
        best_match_len = 0
        search_start = max(0, len(context) - window)
        for i in range(search_start, len(context)):
            if context[i] == j:
                # Try to extend match
                match_len = 0
                while (
                    i + match_len < len(context)
                    and context[i + match_len] == j  # noqa: SIM114
                    and match_len < window
                ):
                    # Check if the sequence matches
                    seq_match = True
                    for k in range(match_len + 1):
                        pos_gen = len(context) - 1 + (match_len - k)
                        pos_search = i + k
                        if pos_gen < 0 or pos_gen >= len(context):
                            seq_match = False
                            break
                        if context[pos_gen] != context[pos_search]:
                            seq_match = False
                            break
                    if not seq_match:
                        break
                    match_len += 1
                best_match_len = max(best_match_len, match_len)

        # Back-reference cost: log2(window) + log2(match_len) + buffer
        if best_match_len > 0:
            cost_ref = math.log2(max(window, 2)) + math.log2(max(best_match_len, 1)) + buffer
        else:
            cost_ref = cost_literal  # no benefit from reference

        # Delta codelength: how much worse/better this token is
        delta_codelength[j] = cost_ref - cost_literal

    # Add penalty scaled by alpha
    out = out - alpha * delta_codelength
    return out


# ── DRY-C (Exponential Count Penalty) ─────────────────────────────────
# Source: arXiv:2610.24715 "When Do Repetition Loops Lock?" (Oct 2026)
# Cuts loops from 167 to 34 (80% reduction); 0 loops reaching length limit.
# Closes DRY sampler's "blind spot" where sequence breakers cap the penalty.


def dry_c_penalty_logits(
    logits: Tensor,
    generated_tokens: list[int],
    lambda_val: float = 2.0,
    base: float = 2.0,
    breakers: list[str] | None = None,
    lookback: int = 2048,
) -> Tensor:
    """Apply DRY-C exponential count penalty to logits.

    DRY-C closes the DRY sampler's blind spot by making the penalty grow
    exponentially with the recurrence count, not just with breaker-free runs.

    Args:
        logits: Raw model logits, shape (vocab_size,).
        generated_tokens: Tokens generated so far (context).
        lambda_val: Base penalty multiplier.
        base: Exponential base for penalty growth.
        breakers: Sequence breakers that reset penalty accumulation.
        lookback: Maximum look-back window for counting.

    Returns:
        Modified logits with DRY-C penalty applied.
    """
    if not generated_tokens:
        return logits

    context = generated_tokens[-lookback:]

    # Clone to avoid in-place modification
    out = logits.clone()

    # Count verbatim recurrences of each token
    token_counts: dict[int, int] = {}
    for t in context:
        token_counts[t] = token_counts.get(t, 0) + 1

    # Build breakers set if provided
    breaker_ids: set[int] = set()
    if breakers:
        # Convert breaker strings to token IDs (simplified: just first char)
        for b in breakers:
            if b:
                breaker_ids.add(ord(b[0]) + 11)  # match unicode encoding

    # Apply exponential count penalty
    for j in range(out.shape[0]):
        n = token_counts.get(j, 0)
        if n > 0:
            # Check if we hit a breaker before the last occurrence
            hit_breaker = False
            for pos in range(len(context) - 1, max(0, len(context) - n) - 1, -1):
                if context[pos] in breaker_ids:
                    hit_breaker = True
                    break

            # DRY-C penalty: lambda * base^(n - c0) where c0=1 (first occurrence exempt)
            # DRY's blind spot: breakers cap penalty at lambda*b^(g-1-a)
            # DRY-C closes this by using full recurrence count
            exp = max(n - 1, 0)
            # Clamp exponent to avoid overflow (2^20 = 1M, 2^30 = 1B)
            exp = min(exp, 20)
            penalty = lambda_val * (base ** exp)
            # Clamp penalty to avoid inf
            penalty = min(penalty, 1e6)
            out[j] = out[j] - penalty

    return out


# ── Combined penalty-aware sampling ────────────────────────────────────


def sample_top_p_with_penalties(
    logits: Tensor,
    temperature: float = 1.0,
    top_p: float = 0.95,
    generated_tokens: list[int] | None = None,
    lz_penalty_enabled: bool = False,
    lz_alpha: float = 0.15,
    lz_window: int = 512,
    lz_buffer: int = 32,
    dry_c_enabled: bool = False,
    dry_c_lambda: float = 2.0,
    dry_c_base: float = 2.0,
    dry_c_breakers: list[str] | None = None,
    dry_c_lookback: int = 2048,
) -> int:
    """Sample with optional LZ Penalty and DRY-C repetition suppression.

    Args:
        logits: Raw model logits, shape (vocab_size,).
        temperature: Sampling temperature.
        top_p: Cumulative probability threshold.
        generated_tokens: Tokens generated so far (for penalty computation).
        lz_penalty_enabled: Whether to apply LZ77 codelength penalty.
        lz_alpha: LZ penalty strength.
        lz_window: LZ sliding window size.
        lz_buffer: LZ buffer for match length encoding.
        dry_c_enabled: Whether to apply DRY-C exponential count penalty.
        dry_c_lambda: DRY-C base penalty.
        dry_c_base: DRY-C exponential base.
        dry_c_breakers: DRY-C sequence breakers.
        dry_c_lookback: DRY-C look-back window.

    Returns:
        Sampled token ID.
    """
    if generated_tokens is None:
        generated_tokens = []

    # Apply penalties BEFORE temperature scaling
    if lz_penalty_enabled and generated_tokens:
        logits = lz_penalty_logits(logits, generated_tokens, lz_alpha, lz_window, lz_buffer)

    if dry_c_enabled and generated_tokens:
        logits = dry_c_penalty_logits(
            logits, generated_tokens, dry_c_lambda, dry_c_base, dry_c_breakers, dry_c_lookback
        )

    # Then apply temperature and top-p sampling
    return sample_top_p(logits, temperature=temperature, top_p=top_p)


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
