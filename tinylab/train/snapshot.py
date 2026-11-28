"""Snapshot and decode helpers for M2R training.

Two focused functions replace the old monolithic full_io_snapshot():

- next_token_snapshot(): fast, single forward pass. Shows the input,
  target, model's top-5 next-token predictions with logprobs, and the
  training loss for the current batch. This is the primary snapshot used
  during training (every effective_log_every steps).

- autoregressive_snapshot(): slow, generation loop. Greedily decodes
  new tokens from the prompt and appends them to the output. Useful
  for interactive debugging and validation.

Both functions reuse the same code paths as the training loop
(align_next_token, model.loss, model.tied_logits) so logged metrics
match what the optimizer sees.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

import torch

from ..data.special_tokens import SPECIAL_TOKEN_PUA, PUA_TO_NAME


# ---------------------------------------------------------------------------
# Decoding helpers (unchanged from old implementation)
# ---------------------------------------------------------------------------


def _build_pua_map():
    """Return {fourth_byte: canonical_display_name} for PUA special tokens."""
    pua_to_name: dict[int, str] = {}
    for pua_code, canonical_name in PUA_TO_NAME.items():
        fourth_byte = pua_code - 0xF0000
        pua_to_name[fourth_byte] = canonical_name
    return pua_to_name


def ids_to_text_unicode(ids, show_special=True):
    """Decode a 1-D tensor of token IDs to text (UTF-8 byte encoding).

    The tokenizer uses UTF-8 byte encoding (UBE). PUA special tokens
    (U+F0000+) encode as 4 bytes: F3 B0 80 XX. We recognize these
    sequences and replace them with visible ``<|atom:...|>`` markers.

    For plain byte sequences (no PUA), we reconstruct valid UTF-8 by
    collecting consecutive bytes >= 128 into a multi-byte sequence.
    ID=0 (pad token) is emitted as a space.

    Token IDs >= 256 (possible when vocab_size > 256) cannot be
    decoded as single bytes.  We emit them as ``[N]`` so no token
    is silently dropped during snapshot logging.
    """
    pua_to_name = _build_pua_map()
    tid_list = [int(x) for x in ids]
    parts = []
    i = 0
    n = len(tid_list)
    while i < n:
        # Check for PUA 4-byte sequence BEFORE skipping pad tokens,
        # because the fourth PUA byte can legitimately be 0.
        if i + 3 < n and tid_list[i] == 0xF3 and tid_list[i + 1] == 0xB0 and tid_list[i + 2] == 0x80:
            fourth_byte_val = tid_list[i + 3] & 0x0F
            if fourth_byte_val in pua_to_name:
                marker = pua_to_name[fourth_byte_val]
                if show_special:
                    parts.append(marker)
                else:
                    pua_code = 0xF0000 + tid_list[i + 3]
                    parts.append(chr(pua_code))
                i += 4
                continue
            else:
                pass
        elif tid_list[i] == 0:
            i += 1
            continue
        else:
            byte_run = []
            while i < n:
                if tid_list[i] == 0:
                    i += 1
                    continue
                if tid_list[i] >= 256:
                    # Flush any accumulated byte_run before emitting the bracketed token
                    if byte_run:
                        try:
                            text = bytes(byte_run).decode("utf-8")
                            parts.append(text)
                        except (UnicodeDecodeError, ValueError):
                            for b in byte_run:
                                if 32 <= b <= 126:
                                    parts.append(chr(b))
                                else:
                                    parts.append(f"\\x{b:02x}")
                        byte_run = []
                    parts.append(f"[{tid_list[i]}]")
                    i += 1
                    break
                if tid_list[i] < 128:
                    byte_run.append(tid_list[i])
                    i += 1
                else:
                    if i + 3 < n and tid_list[i] == 0xF3 and tid_list[i + 1] == 0xB0 and tid_list[i + 2] == 0x80:
                        break
                    byte_run.append(tid_list[i])
                    i += 1
            if byte_run:
                try:
                    text = bytes(byte_run).decode("utf-8")
                    parts.append(text)
                except (UnicodeDecodeError, ValueError):
                    # Decode failed — emit each byte individually.
                    # ASCII bytes (<128) show as their character;
                    # high bytes (128-255) show as \xNN;
                    # tokens >=256 are already handled above.
                    for b in byte_run:
                        if 32 <= b <= 126:
                            parts.append(chr(b))
                        else:
                            parts.append(f"\\x{b:02x}")
    return "".join(parts)


def ids_to_text_amx(ids, amx_tok):
    """Decode token IDs using the AMX BPE tokenizer.

    Falls back to per-token decode when the batch decode returns
    an empty string (happens when all tokens map to whitespace or
    are un-decodable), so no generated token is silently dropped.

    PUA characters are replaced with their corresponding visible
    markers so the output can be processed by marker-based
    split/truncate logic.
    """
    if amx_tok is None:
        return "[no amx tokenizer]"
    flat = ids.tolist()
    text = amx_tok.decode(flat)
    if not text.strip():
        parts = []
        for tok_id in flat:
            t = amx_tok.decode([tok_id])
            if t and t.strip():
                parts.append(t)
            else:
                # Token not decodable — show as \xNN for single-byte, [N] for >=256
                if tok_id >= 256:
                    parts.append(f"[{tok_id}]")
                elif 32 <= tok_id <= 126:
                    parts.append(chr(tok_id))
                else:
                    parts.append(f"\\x{tok_id:02x}")
        text = "".join(parts)
    # Replace PUA characters with their canonical display markers.
    for pua_code, canonical_name in PUA_TO_NAME.items():
        pua_char = chr(pua_code)
        text = text.replace(pua_char, canonical_name)
    return text


def truncate_to_first_sample(text):
    """Truncate to content between first two turn:user markers.

    If the text starts with a turn:user marker, the marker itself is
    kept so PUA-decoded special tokens remain visible in snapshots.
    """
    marker = "<|atom:tinylab:v0:turn:user:start|>"
    if marker not in text:
        return text[:500]
    first_pos = text.index(marker)
    after_first = text[first_pos + len(marker):]
    second_pos = after_first.find(marker)
    if second_pos >= 0:
        truncated = after_first[:second_pos]
    else:
        truncated = after_first
    # Keep the leading marker so PUA markers are visible
    return marker + truncated[:490]


# ---------------------------------------------------------------------------
# SWA padding helper (reused from infer.py)
# ---------------------------------------------------------------------------


def _get_swa_window(model):
    """Extract SWA window size from model config, or None."""
    cfg = getattr(model, "c", None)
    if cfg is None:
        return None
    lt = getattr(cfg, "layer_types", None)
    if lt is not None:
        has_swa = any("swa" in t for t in lt)
        if has_swa:
            w = getattr(cfg, "window", None)
            if w is not None:
                return w
    w = getattr(cfg, "window", None)
    if w is not None:
        return w
    ch = getattr(cfg, "chunk_size", None)
    if ch is not None:
        return ch
    return None


def _pad_sequence(seq, swa_window):
    """Pad sequence to satisfy SWA window and linear attention chunk constraints."""
    T = seq.shape[1]
    while True:
        C = min(64, max(1, T // 2))
        if T % C != 0:
            pad = C - (T % C)
            pad_ids = torch.zeros((1, pad), dtype=seq.dtype, device=seq.device)
            seq = torch.cat([seq, pad_ids], dim=1)
            T = seq.shape[1]
            continue
        if swa_window is not None and T % swa_window != 0:
            pad = swa_window - (T % swa_window)
            pad_ids = torch.zeros((1, pad), dtype=seq.dtype, device=seq.device)
            seq = torch.cat([seq, pad_ids], dim=1)
            T = seq.shape[1]
            continue
        return seq


# ---------------------------------------------------------------------------
# next_token_snapshot: fast, single forward pass
# ---------------------------------------------------------------------------


def next_token_snapshot(
    model: torch.nn.Module,
    input_ids: torch.Tensor,
    target_ids: torch.Tensor,
    tokenizer,
    device: str | torch.device = "cpu",
    tokenizer_type: str = "unicode",
    tokenizer_cache: Optional[dict] = None,
    *,
    top_k: int = 5,
    return_latency: bool = False,
) -> str | tuple[str, float]:
    """Fast snapshot: single forward pass with next-token prediction.

    Uses the exact same align_next_token + model.loss path as the
    training loop. Shows:

      - INPUT: decoded prompt (first 500 chars)
      - TARGET: decoded target text (first 500 chars)
      - PREDICTION: top-k token predictions with logprobs for the
        last position (or all positions for non-last-position models)
      - LOSS: cross-entropy on the target tokens

    Args:
        model: The M2R model.
        input_ids: Input tokens [1, seq_len].
        target_ids: Target tokens [1, seq_len].
        tokenizer: Tokenizer for decoding (unused for unicode type).
        device: Device to run inference on.
        tokenizer_type: 'unicode', 'amx_bpe', or 'bpe'.
        tokenizer_cache: Optional shared cache dict.
        top_k: Number of top predictions to show.
        return_latency: If True, also return (text, prompt_processing_latency_s).

    Returns:
        Formatted snapshot string, or tuple with prompt processing latency.
    """
    input_ids = input_ids.to(device)
    target_ids = target_ids.to(device)
    # Snapshot only the first sample in the batch (batch > 1 is for throughput)
    if input_ids.ndim == 2 and input_ids.shape[0] > 1:
        input_ids = input_ids[0:1]
        target_ids = target_ids[0:1]
    model.eval()

    from ..training.next_token import align_next_token, scores_last_position

    idx, tgt, graded = align_next_token(
        input_ids,
        target_ids,
        None,
        last_position_only=scores_last_position(model),
    )

    # Measure prompt processing latency (body forward + logits + loss)
    fwd_start = time.time()
    loss = model.loss(idx, tgt, None, loss_mask=graded)
    with torch.no_grad():
        hidden = model.body(idx, None)
        logits = model.tied_logits(hidden)
    prompt_latency = time.time() - fwd_start

    # Decode input and target text
    if tokenizer_type == "amx_bpe":
        if tokenizer_cache is None:
            tokenizer_cache = {}
        if "amx_bpe" not in tokenizer_cache:
            try:
                from tokenizers import Tokenizer
            except ImportError as e:
                raise ImportError(
                    "AMX BPE tokenizer requires the 'tokenizers' package. "
                    "Install it with: pip install tokenizers"
                ) from e
            amx_path = Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
            tokenizer_cache["amx_bpe"] = Tokenizer.from_file(str(amx_path))
        amx_tok = tokenizer_cache["amx_bpe"]
        input_text = ids_to_text_amx(input_ids[0], amx_tok)
        target_text = ids_to_text_amx(target_ids[0], amx_tok)
    else:
        input_text = ids_to_text_unicode(input_ids[0])
        target_text = ids_to_text_unicode(target_ids[0])

    # Truncate to first sample record
    input_display = truncate_to_first_sample(input_text)
    target_display = truncate_to_first_sample(target_text)

    # Build top-k predictions
    is_2d = logits.ndim == 2
    seq_len = input_ids.shape[1]

    if is_2d:
        # 2D-body model: score only last position
        positions = [0]
        logits_pos = logits  # [B, V]
    else:
        # 3D model: score all positions
        positions = list(range(seq_len))
        logits_pos = logits.squeeze(0)  # [T, V]

    pred_lines = []
    for pos in positions:
        pos_logits = logits_pos[pos]  # [V]
        logprobs = torch.log_softmax(pos_logits, dim=-1)
        topk_vals, topk_ids = torch.topk(logprobs, min(top_k, len(logprobs)))

        token_strs = []
        for tok_id, tok_val in zip(topk_ids.tolist(), topk_vals.tolist()):
            if tokenizer_type == "amx_bpe":
                tok_str = amx_tok.decode([tok_id])
            elif tokenizer_type == "bpe":
                tok_str = tokenizer.convert_ids_to_tokens([tok_id])[0]
            else:
                # unicode/byte mode
                if 32 <= tok_id <= 126:
                    tok_str = chr(tok_id)
                else:
                    tok_str = f"\\x{tok_id:02x}"

            token_strs.append(f"{tok_str}({tok_val:.3f})")

        pred_lines.append(f"  [pos {pos}] → {' '.join(token_strs)}")

    # Assemble output
    lines = [
        "  [INPUT]",
        f"  {input_display}",
        "",
        "  [TARGET]",
        f"  {target_display}",
        "",
        "  [PREDICTION]",
    ]
    if len(pred_lines) <= 10:
        lines.extend(pred_lines)
    else:
        lines.extend(pred_lines[:5])
        lines.append(f"  ... ({seq_len} positions total)")
        lines.extend(pred_lines[-3:])
    lines.extend([
        "",
        f"  [loss={loss.item():.4f}]",
        f"  [input_tokens={input_ids.shape[1]} | target_tokens={target_ids.shape[1]}]",
    ])

    model.train()
    if return_latency:
        return "\n".join(lines), round(prompt_latency, 4)
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# autoregressive_snapshot: generation loop
# ---------------------------------------------------------------------------


def autoregressive_snapshot(
    model: torch.nn.Module,
    prompt_ids: torch.Tensor,
    tokenizer,
    device: str | torch.device = "cpu",
    tokenizer_type: str = "unicode",
    tokenizer_cache: Optional[dict] = None,
    *,
    max_new_tokens: int = 32,
    reasoning_mode: bool = False,
    think_temp: float = 0.7,
    think_top_p: float = 0.95,
    return_latency: bool = False,
) -> str | tuple[str, float, float, int]:
    """Generate tokens autoregressively and return I/O snapshot.

    Reuses the fast generate() code from infer.py: SWA padding,
    2D/3D model detection, and greedy/sample decoding.

    Args:
        model: The M2R model.
        prompt_ids: Input tokens [1, seq_len].
        tokenizer: Tokenizer for decoding.
        device: Device to run inference on.
        tokenizer_type: 'unicode', 'amx_bpe', or 'bpe'.
        tokenizer_cache: Optional shared cache dict.
        max_new_tokens: Maximum tokens to generate.
        reasoning_mode: If True, use top-p sampling for thought tokens
            and greedy for answer tokens.
        think_temp: Temperature for thought-token sampling.
        think_top_p: Top-p threshold for thought-token sampling.
        return_latency: If True, also return (elapsed_s, tok_s, gen_count).

    Returns:
        Formatted snapshot string, or tuple with latency info.
    """
    prompt_ids = prompt_ids.to(device)
    # Snapshot only the first sample in the batch (batch > 1 is for throughput)
    if prompt_ids.ndim == 2 and prompt_ids.shape[0] > 1:
        prompt_ids = prompt_ids[0:1]
    model.eval()

    swa_window = _get_swa_window(model)

    # Detect 2D-body model
    test_input = prompt_ids[:, : min(64, prompt_ids.shape[1])]
    with torch.no_grad():
        test_out = model.body(_pad_sequence(test_input, swa_window), None)
    is_2d_body = test_out.ndim == 2

    # Get EOS token
    eos_id = getattr(tokenizer, "eos_token_id", None)
    if eos_id is None:
        eos_id = 0

    # Get AMX tokenizer if needed
    amx_tok = None
    if tokenizer_type == "amx_bpe" and tokenizer_cache is not None:
        if "amx_bpe" not in tokenizer_cache:
            try:
                from tokenizers import Tokenizer
            except ImportError as e:
                raise ImportError(
                    "AMX BPE tokenizer requires the 'tokenizers' package. "
                    "Install it with: pip install tokenizers"
                ) from e
            amx_path = Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
            tokenizer_cache["amx_bpe"] = Tokenizer.from_file(str(amx_path))
        amx_tok = tokenizer_cache.get("amx_bpe")

    # Generate tokens
    generated = prompt_ids.clone()
    gen_start = time.time()
    actual_gen_count = 0

    if is_2d_body:
        for _ in range(max_new_tokens):
            with torch.no_grad():
                h = model.body(_pad_sequence(generated, swa_window), None)
                l = model.tied_logits(h)
            next_token = l.argmax(dim=-1, keepdim=True)
            if eos_id > 0 and next_token.item() == eos_id:
                break
            generated = torch.cat([generated, next_token], dim=1)
            actual_gen_count += 1
    else:
        if reasoning_mode:
            # Get token IDs from PUA registry (never AMX vendor).
            think_start_id = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:reasoning:start|>"] - 0xF0000
            think_end_id = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:reasoning:end|>"] - 0xF0000
            answer_start_id = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:answer:start|>"] - 0xF0000
            answer_end_id = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:answer:end|>"] - 0xF0000

            in_thought = True
            for _ in range(min(max_new_tokens, 128)):
                with torch.no_grad():
                    h = model.body(_pad_sequence(generated, swa_window), None)
                    l = model.tied_logits(h)
                    next_logits = l[:, -1, :]

                if in_thought:
                    last_logits = next_logits.squeeze(0) / think_temp
                    probs = torch.softmax(last_logits, dim=-1)
                    sorted_probs, sorted_indices = torch.sort(probs, descending=True)
                    cum_probs = torch.cumsum(sorted_probs, dim=-1)
                    cutoff_idx = torch.searchsorted(cum_probs, think_top_p, right=True)
                    top_p_indices = sorted_indices[: cutoff_idx + 1]
                    top_p_probs = probs[top_p_indices]
                    total = top_p_probs.sum()
                    if total < 1e-12:
                        next_token = torch.multinomial(probs, 1).unsqueeze(0)
                    else:
                        top_p_probs = top_p_probs / total
                        next_token = torch.multinomial(top_p_probs, 1).unsqueeze(0)
                    if next_token.item() == think_end_id:
                        in_thought = False
                        next_token = torch.tensor(
                            [[answer_start_id]],
                            dtype=torch.long,
                            device=generated.device,
                        )
                        generated = torch.cat([generated, next_token], dim=1)
                        continue
                else:
                    next_token = next_logits.argmax(dim=-1, keepdim=True)
                    if eos_id > 0 and next_token.item() == eos_id:
                        break
                    if answer_end_id > 0 and next_token.item() == answer_end_id:
                        break

                generated = torch.cat([generated, next_token], dim=1)
                actual_gen_count += 1
                if actual_gen_count >= max_new_tokens:
                    break
        else:
            for _ in range(max_new_tokens):
                with torch.no_grad():
                    h = model.body(_pad_sequence(generated, swa_window), None)
                    l = model.tied_logits(h)
                    next_logits = l[:, -1, :]
                next_token = next_logits.argmax(dim=-1, keepdim=True)
                if eos_id > 0 and next_token.item() == eos_id:
                    break
                generated = torch.cat([generated, next_token], dim=1)
                actual_gen_count += 1
                if actual_gen_count >= max_new_tokens:
                    break

    elapsed = time.time() - gen_start
    tok_s = actual_gen_count / elapsed if elapsed > 0 else 0.0

    # Decode texts
    if tokenizer_type == "amx_bpe":
        input_text = ids_to_text_amx(prompt_ids[0], amx_tok) if amx_tok else "[no amx tok]"
        # Only decode the newly generated tokens (after the prompt)
        gen_ids = generated[0, len(prompt_ids[0]):] if generated.shape[1] > prompt_ids.shape[1] else torch.tensor([], dtype=torch.long, device=generated.device)
        gen_text = ids_to_text_amx(gen_ids, amx_tok) if amx_tok else "[no amx tok]"
    else:
        input_text = ids_to_text_unicode(prompt_ids[0])
        # Only decode the newly generated tokens (after the prompt)
        gen_ids = generated[0, len(prompt_ids[0]):] if generated.shape[1] > prompt_ids.shape[1] else torch.tensor([], dtype=torch.long, device=generated.device)
        gen_text = ids_to_text_unicode(gen_ids)

    # Split prompt/response by assistant marker
    assistant_marker = "<|atom:tinylab:v0:turn:assistant:start|>"
    idx = gen_text.find(assistant_marker)
    if idx < 0:
        gen_prompt, gen_response = gen_text, ""
    else:
        gen_prompt = gen_text[:idx]
        gen_response = gen_text[idx + len(assistant_marker):]

    # Format output
    lines = [
        "  [GENERATION]",
    ]
    if gen_response:
        lines.append(f"  {gen_response[-500:]}")
    elif actual_gen_count > 0:
        # Model generated tokens but no assistant marker — show raw output
        raw = gen_text[-500:] if len(gen_text) > 500 else gen_text
        lines.append(f"  {raw}")
    else:
        lines.append("  [no response generated]")
    lines.extend([
        "",
        f"  [generated={actual_gen_count} tokens in {elapsed:.2f}s ({tok_s:.1f} tok/s)]",
    ])

    # Reasoning mode formatting
    if reasoning_mode and gen_response:
        think_marker = "<|atom:tinylab:v0:turn:assistant:reasoning:start|>"
        answer_marker = "<|atom:tinylab:v0:turn:assistant:answer:start|>"
        if think_marker in gen_response:
            parts = gen_response.split(think_marker, 1)
            after_think = parts[1]
            if answer_marker in after_think:
                thought_text, answer_text = after_think.split(answer_marker, 1)
                gen_response = parts[0] + "[THOUGHT]\n" + thought_text + "\n\n[ANSWER]\n" + answer_text
                lines[3] = "  [GENERATION (reasoning mode)]"
                lines[4] = f"  {gen_response[-500:]}"

    result = "\n".join(lines)

    model.train()
    if return_latency:
        return result, round(elapsed, 3), round(tok_s, 1), actual_gen_count
    return result


# ---------------------------------------------------------------------------
# Backward compatibility: full_io_snapshot (delegates to new functions)
# ---------------------------------------------------------------------------


def full_io_snapshot(
    model: torch.nn.Module,
    input_ids: torch.Tensor,
    target_ids: torch.Tensor,
    tokenizer,
    device: str | torch.device = "cpu",
    max_new_tokens: int | None = None,
    tokenizer_type: str = "unicode",
    tokenizer_cache: Optional[dict] = None,
    *,
    reasoning_mode: bool = False,
    think_temp: float = 0.7,
    think_top_p: float = 0.95,
    return_latency: bool = False,
) -> str | tuple[str, float, float, float, int]:
    """Full I/O snapshot (legacy API).

    Uses next_token_snapshot for the core metrics and appends
    autoregressive generation if max_new_tokens is set.

    This function exists for backward compatibility with the training
    loop's _log_step and _run_validation callers. New code should
    prefer next_token_snapshot or autoregressive_snapshot directly.

    Args:
        model: The M2R model.
        input_ids: Input tokens [1, seq_len].
        target_ids: Target tokens [1, seq_len].
        tokenizer: Tokenizer for decoding.
        device: Device to run inference on.
        max_new_tokens: Maximum new tokens to generate (None = no generation).
        tokenizer_type: 'unicode', 'amx_bpe', or 'bpe'.
        tokenizer_cache: Optional shared cache dict.
        reasoning_mode: If True, use reasoning-mode generation.
        think_temp: Temperature for thought tokens.
        think_top_p: Top-p threshold for thought tokens.
        return_latency: If True, return
            (text, prompt_latency_s, gen_elapsed, gen_tok_s, gen_count).

    Returns:
        Formatted snapshot string, or tuple with timing info.
    """
    # Always run the fast next-token snapshot (measure prompt processing latency)
    if return_latency:
        result, prompt_latency = next_token_snapshot(
            model,
            input_ids,
            target_ids,
            tokenizer,
            device=device,
            tokenizer_type=tokenizer_type,
            tokenizer_cache=tokenizer_cache,
            return_latency=True,
        )
    else:
        result = next_token_snapshot(
            model,
            input_ids,
            target_ids,
            tokenizer,
            device=device,
            tokenizer_type=tokenizer_type,
            tokenizer_cache=tokenizer_cache,
        )

    # Optionally append autoregressive generation
    if max_new_tokens is not None and max_new_tokens > 0:
        gen_result = autoregressive_snapshot(
            model,
            input_ids,
            tokenizer,
            device=device,
            tokenizer_type=tokenizer_type,
            tokenizer_cache=tokenizer_cache,
            max_new_tokens=max_new_tokens,
            reasoning_mode=reasoning_mode,
            think_temp=think_temp,
            think_top_p=think_top_p,
            return_latency=return_latency,
        )
        if return_latency and isinstance(gen_result, tuple):
            gen_text, gen_elapsed, gen_tok_s, gen_count = gen_result
            return result + "\n\n" + gen_text, prompt_latency, gen_elapsed, gen_tok_s, gen_count
        elif isinstance(gen_result, tuple):
            gen_text, gen_elapsed, gen_tok_s, gen_count = gen_result
            return result + "\n\n" + gen_text, round(prompt_latency, 4), gen_elapsed, gen_tok_s, gen_count
        else:
            return result + "\n\n" + gen_result

    if return_latency:
        return result, round(prompt_latency, 4), 0.0, 0.0, 0

    return result


# ---------------------------------------------------------------------------
# top_k_samples (unchanged from old implementation)
# ---------------------------------------------------------------------------


def top_k_samples(
    model: torch.nn.Module,
    input_ids: torch.Tensor,
    tokenizer_name_or_path: str = "nvidia/NVIDIA-Nemotron-Nano-9B-v2",
    top_k: int = 5,
    tokenizer_cache: Optional[dict] = None,
    tokenizer_type: str = "bpe",
    special_tokens: list[str] | None = None,
) -> list[str]:
    """Sample top-k predictions from the model at a given step.

    Uses the model's tied_logits() -> softmax -> topk, then decodes
    token ids back to text for inspection.

    Args:
        model: The M2R model.
        input_ids: ``[1, seq_len]`` token tensor.
        tokenizer_name_or_path: HF repo or local path for decoding (BPE mode).
        top_k: Number of top tokens to show.
        tokenizer_cache: Optional shared cache dict (by ref).
        tokenizer_type: 'bpe' uses HF tokenizer, 'unicode' decodes byte IDs.
        special_tokens: List of special token strings for highlighting.

    Returns:
        List of sample strings, one per position sampled.
    """
    if tokenizer_cache is None:
        tokenizer_cache = {}

    # Build a reverse lookup: special_token_string -> set of candidate IDs
    special_id_candidates: dict[str, set[int]] = {}
    if tokenizer_type == "unicode" and special_tokens:
        for i, st in enumerate(special_tokens):
            special_id_candidates[st] = {i}

    if tokenizer_type in ("byte_only", "closed_vocab"):
        special_tokens = []
        special_id_candidates = {}
    elif tokenizer_type == "amx_bpe":
        if "amx_bpe" not in tokenizer_cache:
            try:
                from tokenizers import Tokenizer
            except ImportError as e:
                raise ImportError(
                    "AMX BPE tokenizer requires the 'tokenizers' package. "
                    "Install it with: pip install tokenizers"
                ) from e

            amx_path = Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
            tokenizer_cache["amx_bpe"] = Tokenizer.from_file(str(amx_path))
        amx_tokenizer = tokenizer_cache["amx_bpe"]

        special_id_candidates = {}
        for t in special_tokens or []:
            enc = amx_tokenizer.encode(t)
            if enc.ids:
                special_id_candidates[t] = {enc.ids[0]}

    elif tokenizer_type == "bpe":
        if tokenizer_name_or_path not in tokenizer_cache:
            try:
                from transformers import AutoTokenizer
            except ImportError as e:
                raise ImportError(
                    "BPE tokenizer requires the 'transformers' package. "
                    "Install it with: pip install transformers"
                ) from e

            tokenizer_cache[tokenizer_name_or_path] = AutoTokenizer.from_pretrained(
                tokenizer_name_or_path,
                trust_remote_code=True,
            )
        hf_tokenizer = tokenizer_cache[tokenizer_name_or_path]

        special_id_candidates = {t: {hf_tokenizer.convert_tokens_to_ids(t)} for t in (special_tokens or [])}

    model.eval()
    with torch.no_grad():
        hidden = model.body(input_ids, None)
        # 2D-body models (Composition, RLT) return [B, T, d_model];
        # score only the last position to match training-loop semantics.
        if hidden.ndim == 3:
            hidden = hidden[:, -1, :]  # [B, d_model]
        logits = model.tied_logits(hidden)  # [1, V]

    model.train()

    is_2d = logits.ndim == 2
    if is_2d:
        logits = logits.unsqueeze(1)

    vocab_size = logits.shape[-1]

    seq_len = input_ids.shape[1]
    if is_2d:
        positions = [0]
    else:
        positions = list(range(0, seq_len, max(1, seq_len // 2)))
    samples = []

    for pos in positions:
        logits_pos = logits[0, pos, :]  # [V]
        probs = torch.softmax(logits_pos, dim=-1)
        topk_vals, topk_ids = torch.topk(probs, min(top_k, len(probs)))

        topk_strs = []
        for tok_id, tok_val in zip(topk_ids.tolist(), topk_vals.tolist()):
            if tokenizer_type == "amx_bpe":
                tok_str = amx_tokenizer.decode([tok_id])
            elif tokenizer_type == "bpe":
                tok_str = hf_tokenizer.convert_ids_to_tokens([tok_id])[0]
            elif tokenizer_type in ("byte_only", "closed_vocab"):
                if 32 <= tok_id <= 126:
                    tok_str = chr(tok_id)
                else:
                    tok_str = f"\\x{tok_id:02x}"
            else:
                if tok_id == 0:
                    tok_str = "NUL"
                elif tok_id >= len(special_tokens):
                    byte_val = tok_id - len(special_tokens)
                    if 32 <= byte_val <= 126:
                        tok_str = chr(byte_val)
                    else:
                        tok_str = f"\\x{byte_val:02x}"
                else:
                    tok_str = f"[SPECIAL:{tok_id}]"

            is_special = False
            for st, st_ids in special_id_candidates.items():
                if tok_id in st_ids:
                    tok_str = f"**{tok_str}**"
                    is_special = True
                    break

            topk_strs.append(f"{tok_str}({tok_val:.3f})")

        pred = topk_ids[0].item()
        pred_token = topk_strs[0].split("(")[0] if topk_strs else "?"

        samples.append(f"[pos {pos}] -> {pred_token} | top-k: {' '.join(topk_strs)}")

    return samples


# ---------------------------------------------------------------------------
# Module exports
# ---------------------------------------------------------------------------

__all__ = [
    "ids_to_text_unicode",
    "ids_to_text_amx",
    "next_token_snapshot",
    "autoregressive_snapshot",
    "full_io_snapshot",
    "top_k_samples",
    "truncate_to_first_sample",
]
