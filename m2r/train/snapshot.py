"""Snapshot and decode helpers for M2R training.

Contains functions for decoding token IDs to text (UTF-8 byte encoding
and AMX BPE), sampling top-k predictions, and generating full I/O
snapshots (input/target/prediction with special tokens visible).
"""

from __future__ import annotations

import time
import warnings
from pathlib import Path
from typing import Optional

import torch


def _build_pua_map():
    """Return {fourth_byte: marker} for PUA special tokens."""
    from ..data.special_tokens import SPECIAL_TOKEN_PUA

    pua_to_name: dict[int, str] = {}
    for name, pua_code in SPECIAL_TOKEN_PUA.items():
        fourth_byte = pua_code - 0xF0000
        pua_to_name[fourth_byte] = f"<|atom:m2rlab:v0:{name}|>"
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
                # PUA prefix matched but offset not in dict - fall through to byte decode
                pass
        # Pad token: skip null bytes (not part of PUA sequence)
        elif tid_list[i] == 0:
            i += 1
            continue
        else:
            # Collect a run of bytes and try to decode as UTF-8.
            # Collect ASCII bytes (>= 128 excluded) into the same
            # buffer so that multi-byte UTF-8 sequences stay in
            # the correct position relative to surrounding ASCII.
            byte_run = []
            while i < n:
                if tid_list[i] == 0:
                    i += 1
                    continue
                if tid_list[i] >= 256:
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
                    # Decode failed — emit human-readable bytes as chars
                    # and non-printable/non-ASCII bytes as [N] notation.
                    for b in byte_run:
                        if 32 <= b <= 126:
                            parts.append(chr(b))
                        else:
                            parts.append(f"[{b}]")
    return "".join(parts)


def ids_to_text_amx(ids, amx_tok):
    """Decode token IDs using the AMX BPE tokenizer.

    Falls back to per-token decode when the batch decode returns
    an empty string (happens when all tokens map to whitespace or
    are un-decodable), so no generated token is silently dropped.

    PUA characters are replaced with their corresponding visible
    markers (e.g. <|atom:m2rlab:v0:turn:user|>) so the output can
    be processed by marker-based split/truncate logic.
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
                parts.append(f"[{tok_id}]")
        text = "".join(parts)
    # Replace PUA characters with visible markers
    from ..data.special_tokens import SPECIAL_TOKEN_PUA
    for name, pua_code in SPECIAL_TOKEN_PUA.items():
        pua_char = chr(pua_code)
        marker = "<|atom:m2rlab:v0:{name}|>".format(name=name)
        text = text.replace(pua_char, marker)
    return text


def truncate_to_first_sample(text):
    """Truncate to content between first two turn:user markers.

    Returns the content after the first turn:user marker and before
    the second turn:user marker (or end of text if no second marker).
    If no turn:user marker exists, returns the first 500 chars.
    """
    if "<|atom:m2rlab:v0:turn:user|>" not in text:
        return text[:500]
    first_pos = text.index("<|atom:m2rlab:v0:turn:user|>")
    after_first = text[first_pos + len("<|atom:m2rlab:v0:turn:user|>") :]
    second_pos = after_first.find("<|atom:m2rlab:v0:turn:user|>")
    if second_pos >= 0:
        truncated = after_first[:second_pos]
    else:
        truncated = after_first
    return truncated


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

    Uses the model's tied_logits() → softmax → topk, then decodes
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

    # Build a reverse lookup: special_token_string → set of candidate IDs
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

        samples.append(f"[pos {pos}] → {pred_token} | top-k: {' '.join(topk_strs)}")

    return samples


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
) -> str | tuple[str, float, float]:
    """Generate a full I/O snapshot: greedy decode of the prompt + next tokens, with special tokens visible.

    When reasoning_mode=False (default): greedy argmax decoding for all tokens.
    When reasoning_mode=True: top-p sampling for thought tokens, greedy for answers.

    Shows:
      - Input: the prompt tokens decoded (special tokens visible)
      - Target: the target tokens decoded (for comparison)
      - Prediction: model output decoded (special tokens visible)
      - Loss: cross-entropy on the target tokens

    Args:
        model: The model to run inference on.
        input_ids: Input tokens (1, seq_len).
        target_ids: Target tokens (1, seq_len).
        tokenizer: Tokenizer for decoding.
        device: Device to run inference on.
        max_new_tokens: Maximum new tokens to generate.
        reasoning_mode: If True, use top-p sampling for thought tokens
            and greedy decoding for answer tokens (matching training-loop
            reasoning-mode generation).
        think_temp: Temperature for thought-token sampling (default 0.7).
        think_top_p: Top-p threshold for thought-token sampling (default 0.95).

    Returns:
        Formatted snapshot string.
    """
    input_ids = input_ids.to(device)
    target_ids = target_ids.to(device)
    model.eval()

    if max_new_tokens is None:
        max_new_tokens = input_ids.shape[1]

    pad_id = getattr(tokenizer, "pad_token_id", None)
    eos_id = getattr(tokenizer, "eos_token_id", None)
    if pad_id is None:
        pad_id = 0
    if eos_id is None:
        eos_id = 0

    # Lazy-load AMX tokenizer for snapshots (needed for amx_bpe assistant_pos search)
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

    # Find the turn:assistant position in the input.
    # For unicode: byte-pattern search [0xF3, 0xB0, 0x80, 0x81]
    # For amx_bpe: text-based detection (AMX produces BPE token IDs, not byte sequences)
    assistant_pos = None
    input_list = input_ids[0].tolist() if hasattr(input_ids[0], "tolist") else list(input_ids[0])

    if tokenizer_type == "unicode":
        from ..data.special_tokens import SPECIAL_TOKEN_PUA

        for i in range(len(input_list) - 3):
            if (
                input_list[i] == 0xF3
                and input_list[i + 1] == 0xB0
                and input_list[i + 2] == 0x80
                and input_list[i + 3] == 0x81
            ):
                assistant_pos = i + 4
                break
    elif tokenizer_type == "amx_bpe" and amx_tok is not None:
        # Text-based detection: decode progressively to find assistant marker
        assistant_marker = "<|atom:m2rlab:v0:turn:assistant|>"
        lo, hi = 0, len(input_list)
        while lo < hi:
            mid = (lo + hi) // 2
            chunk_text = ids_to_text_amx(input_ids[0, :mid], amx_tok)
            if assistant_marker in chunk_text:
                hi = mid
            else:
                lo = mid + 1
        if lo < len(input_list):
            chunk_text = ids_to_text_amx(input_ids[0, :lo], amx_tok)
            if assistant_marker in chunk_text:
                assistant_pos = lo

    with torch.no_grad():
        model_name = type(model).__name__
        is_2d_body = any(
            name in model_name
            for name in [
                "RLTModel",
                "CoconutModel",
                "LotusModel",
                "CodiModel",
                "SimCoTModel",
            ]
        )

        _gen_start = time.time()
        if is_2d_body:
            _gen_tokens = max_new_tokens or 32
        else:
            _gen_tokens = max_new_tokens or min(16, input_ids.shape[1])

        if is_2d_body:
            hidden = model.body(input_ids, None)
            logits = model.tied_logits(hidden)
            from ..training.next_token import align_next_token

            idx, tgt, graded = align_next_token(
                input_ids,
                target_ids,
                None,
                last_position_only=True,
            )
            loss = model.loss(idx, tgt, None, loss_mask=graded)
            shift_logits = logits.unsqueeze(1)
        else:
            hidden = model.body(input_ids, None)
            logits = model.tied_logits(hidden)
            from ..training.next_token import align_next_token, scores_last_position

            idx, tgt, graded = align_next_token(
                input_ids,
                target_ids,
                None,
                last_position_only=scores_last_position(model),
            )
            loss = model.loss(idx, tgt, None, loss_mask=graded)

        generated = None
        actual_gen_count = 0
        if assistant_pos is not None:
            prompt_ids = input_ids[:, :assistant_pos]
        else:
            prompt_ids = input_ids
        generated = prompt_ids.clone()

        if not is_2d_body:
            actual_gen_count = 0
            swa_window = None
            cfg = getattr(model, "c", None)
            if cfg is not None:
                lt = getattr(cfg, "layer_types", None)
                if lt is not None:
                    has_swa = any("swa" in t for t in lt)
                    if has_swa:
                        swa_window = getattr(cfg, "window", 256)
                if swa_window is None:
                    w = getattr(cfg, "window", None)
                    if w is not None:
                        swa_window = w
                    else:
                        ch = getattr(cfg, "chunk_size", None)
                        if ch is not None:
                            swa_window = ch

            if reasoning_mode:
                think_token_id = getattr(tokenizer, "think_token_id", None)
                think_end_token_id = getattr(tokenizer, "think_end_token_id", None)
                answer_token_id = getattr(tokenizer, "answer_token_id", None)
                answer_end_token_id = getattr(tokenizer, "answer_end_token_id", None)

                if think_token_id is None and hasattr(tokenizer, "token_to_id"):
                    think_token_id = tokenizer.token_to_id("<|scx:v1:think|>")
                    think_end_token_id = tokenizer.token_to_id("<|scx:v1:/think|>")
                    answer_token_id = tokenizer.token_to_id("<|scx:v1:answer|>")
                    answer_end_token_id = tokenizer.token_to_id("<|scx:v1:/answer|>")
                elif think_token_id is None and hasattr(tokenizer, "convert_token_to_id"):
                    think_token_id = tokenizer.convert_token_to_id("<|scx:v1:think|>")
                    think_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/think|>")
                    answer_token_id = tokenizer.convert_token_to_id("<|scx:v1:answer|>")
                    answer_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/answer|>")

                if think_token_id is None:
                    think_token_id = 11
                    think_end_token_id = 12
                    answer_token_id = 13
                    answer_end_token_id = 14

                in_thought = True
                for _ in range(min(max_new_tokens, 128)):
                    if swa_window is not None:
                        T = generated.shape[1]
                        if T % swa_window != 0:
                            pad = swa_window - (T % swa_window)
                            pad_ids = torch.zeros((1, pad), dtype=generated.dtype, device=generated.device)
                            generated = torch.cat([generated, pad_ids], dim=1)

                    h = model.body(generated, None)
                    l = model.tied_logits(h)
                    if l.ndim == 2:
                        next_logits = l
                    else:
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
                        if next_token.item() == think_end_token_id:
                            in_thought = False
                            next_token = torch.tensor(
                                [[answer_token_id]],
                                dtype=torch.long,
                                device=generated.device,
                            )
                            generated = torch.cat([generated, next_token], dim=1)
                            continue
                    else:
                        next_token = next_logits.argmax(dim=-1, keepdim=True)
                        if eos_id > 0 and next_token.item() == eos_id:
                            break
                        if answer_end_token_id > 0 and next_token.item() == answer_end_token_id:
                            break

                    generated = torch.cat([generated, next_token], dim=1)
                    actual_gen_count += 1
                    if actual_gen_count >= max_new_tokens:
                        break
            else:
                for _ in range(min(max_new_tokens, 128)):
                    if swa_window is not None:
                        T = generated.shape[1]
                        if T % swa_window != 0:
                            pad = swa_window - (T % swa_window)
                            pad_ids = torch.zeros((1, pad), dtype=generated.dtype, device=generated.device)
                            generated = torch.cat([generated, pad_ids], dim=1)

                    h = model.body(generated, None)
                    l = model.tied_logits(h)
                    if l.ndim == 2:
                        next_logits = l
                    else:
                        next_logits = l[:, -1, :]
                    next_token = next_logits.argmax(dim=-1, keepdim=True)
                    if eos_id > 0 and next_token.item() == eos_id:
                        break
                    generated = torch.cat([generated, next_token], dim=1)
                    actual_gen_count += 1
                    if actual_gen_count >= max_new_tokens:
                        break
        else:
            if assistant_pos is not None:
                prompt_ids = input_ids[:, :assistant_pos]
            else:
                prompt_ids = input_ids
            generated = prompt_ids.clone()
            swa_window = None
            cfg = getattr(model, "c", None)
            if cfg is not None:
                w = getattr(cfg, "window", None)
                if w is not None:
                    swa_window = w
                if swa_window is None:
                    ch = getattr(cfg, "chunk_size", None)
                    if ch is not None:
                        swa_window = ch
            for _ in range(min(max_new_tokens, 128)):
                if swa_window is not None:
                    T = generated.shape[1]
                    if T % swa_window != 0:
                        pad = swa_window - (T % swa_window)
                        pad_ids = torch.zeros((1, pad), dtype=generated.dtype, device=generated.device)
                        generated = torch.cat([generated, pad_ids], dim=1)
                h = model.body(generated, None)
                l = model.tied_logits(h)

                if reasoning_mode:
                    think_token_id = getattr(tokenizer, "think_token_id", None)
                    think_end_token_id = getattr(tokenizer, "think_end_token_id", None)
                    answer_token_id = getattr(tokenizer, "answer_token_id", None)
                    answer_end_token_id = getattr(tokenizer, "answer_end_token_id", None)
                    if think_token_id is None and hasattr(tokenizer, "token_to_id"):
                        think_token_id = tokenizer.token_to_id("<|scx:v1:think|>")
                        think_end_token_id = tokenizer.token_to_id("<|scx:v1:/think|>")
                        answer_token_id = tokenizer.token_to_id("<|scx:v1:answer|>")
                        answer_end_token_id = tokenizer.token_to_id("<|scx:v1:/answer|>")
                    elif think_token_id is None and hasattr(tokenizer, "convert_token_to_id"):
                        think_token_id = tokenizer.convert_token_to_id("<|scx:v1:think|>")
                        think_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/think|>")
                        answer_token_id = tokenizer.convert_token_to_id("<|scx:v1:answer|>")
                        answer_end_token_id = tokenizer.convert_token_to_id("<|scx:v1:/answer|>")
                    if think_token_id is None:
                        think_token_id = 11
                        think_end_token_id = 12
                        answer_token_id = 13
                        answer_end_token_id = 14

                    in_thought = True
                    if in_thought:
                        last_logits = l.squeeze(0) / think_temp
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
                        if next_token.item() == think_end_token_id:
                            in_thought = False
                            next_token = torch.tensor(
                                [[answer_token_id]],
                                dtype=torch.long,
                                device=generated.device,
                            )
                        generated = torch.cat([generated, next_token], dim=1)
                        actual_gen_count += 1
                        if actual_gen_count >= max_new_tokens:
                            break
                    else:
                        next_token = l.argmax(dim=-1, keepdim=True)
                        if eos_id > 0 and next_token.item() == eos_id:
                            break
                        if answer_end_token_id > 0 and next_token.item() == answer_end_token_id:
                            break
                        generated = torch.cat([generated, next_token], dim=1)
                        actual_gen_count += 1
                        if actual_gen_count >= max_new_tokens:
                            break
                else:
                    next_token = l.argmax(dim=-1, keepdim=True)
                    if eos_id > 0 and next_token.item() == eos_id:
                        break
                    generated = torch.cat([generated, next_token], dim=1)
                    actual_gen_count += 1
                    if actual_gen_count >= max_new_tokens:
                        break

    if tokenizer_type == "amx_bpe":
        input_text = ids_to_text_amx(input_ids[0], amx_tok)
        target_text = ids_to_text_amx(target_ids[0], amx_tok)
        gen_text = ids_to_text_amx(generated[0], amx_tok) if generated is not None else "[2D-body: no generation]"
    else:
        input_text = ids_to_text_unicode(input_ids[0])
        target_text = ids_to_text_unicode(target_ids[0])
        gen_text = ids_to_text_unicode(generated[0]) if generated is not None else "[2D-body: no generation]"

    def find_turn_assistant_pos(ids):
        """Find the position of the first turn:assistant PUA sequence.

        Returns the index after the 4-byte PUA marker, or None if not found.
        Uses the same byte pattern as dataset.py.create_training_batch.
        """
        for i in range(len(ids) - 3):
            if (ids[i] == 243 and ids[i + 1] == 176 and
                    ids[i + 2] == 128 and ids[i + 3] == 129):
                return i + 4
        return None

    def find_turn_user_pos(ids):
        """Find the position of the first turn:user PUA sequence.

        Returns the index after the 4-byte PUA marker, or None if not found.
        """
        for i in range(len(ids) - 3):
            if (ids[i] == 243 and ids[i + 1] == 176 and
                    ids[i + 2] == 128 and ids[i + 3] == 128):
                return i + 4
        return None

    def truncate_to_single_record(input_ids_tensor, tokenizer_type):
        raw_ids = input_ids_tensor[0].tolist() if hasattr(input_ids_tensor[0], "tolist") else list(input_ids_tensor[0])

        if tokenizer_type == "amx_bpe":
            # For amx_bpe, use text-based EOT marker detection.
            # The AMX tokenizer decodes PUA token IDs to actual PUA
            # characters (U+F0000+), which ids_to_text_amx replaces
            # with visible markers like <|atom:m2rlab:v0:eot|>.
            if amx_tok is not None:
                eot_marker = "<|atom:m2rlab:v0:eot|>"
                lo, hi = 0, len(raw_ids)
                eot_token_count = None
                while lo < hi:
                    mid = (lo + hi) // 2
                    chunk = raw_ids[:mid]
                    decoded_chunk = ids_to_text_amx(torch.tensor(chunk), amx_tok)
                    if eot_marker in decoded_chunk:
                        eot_token_count = mid
                        hi = mid
                    else:
                        lo = mid + 1
                if eot_token_count is not None:
                    sliced = raw_ids[:eot_token_count]
                    first_eot_idx = True
                else:
                    sliced = raw_ids[:min(2048, len(raw_ids))]
                    first_eot_idx = False
                decoded = ids_to_text_amx(torch.tensor(sliced), amx_tok)
            else:
                warnings.warn("AMX tokenizer unavailable in truncate_to_single_record")
                sliced = raw_ids[: min(2048, len(raw_ids))]
                decoded = ids_to_text_unicode(sliced)
                first_eot_idx = False
            return sliced, decoded, first_eot_idx
        else:
            # For unicode tokenizer, use turn:assistant position to find
            # the record boundary. This matches dataset.py.create_training_batch
            # which also searches for the turn:assistant PUA marker.
            ta_pos = find_turn_assistant_pos(raw_ids)
            tu_pos = find_turn_user_pos(raw_ids)

            if ta_pos is not None:
                # Use content from turn:user to end of sequence
                # (includes the full prompt + expected response context)
                if tu_pos is not None:
                    sliced = raw_ids[tu_pos:]  # start from turn:user
                    input_valid = True
                else:
                    sliced = raw_ids[:2000]
                    input_valid = False
            else:
                # No turn:assistant found — no clean record boundary
                sliced = raw_ids[:2000]
                input_valid = False

            decoded = ids_to_text_unicode(sliced)
            return sliced, decoded, input_valid

    input_sliced, input_text, input_valid = truncate_to_single_record(input_ids, tokenizer_type)

    def split_prompt_and_response_first(text, tokenizer_type):
        assistant_marker = "<|atom:m2rlab:v0:turn:assistant|>"
        idx = text.find(assistant_marker)
        if idx < 0:
            return text, ""
        return text[:idx], text[idx + len(assistant_marker) :]

    def split_target_from_input(text, tokenizer_type):
        """Extract target text after the first turn:assistant marker.

        Uses the first occurrence (not last) to match the record boundary
        established by truncate_to_single_record.
        """
        assistant_marker = "<|atom:m2rlab:v0:turn:assistant|>"
        idx = text.find(assistant_marker)
        if idx < 0:
            return ""
        return text[idx + len(assistant_marker) :]

    def split_prompt_and_response(text, tokenizer_type):
        """Split text into prompt and response at turn:assistant marker.

        Uses find (first occurrence) to match truncate_to_single_record
        which also uses the first turn:assistant as the record boundary.

        Works for both amx_bpe and other tokenizer types because
        ids_to_text_amx now replaces PUA characters with visible markers.
        """
        assistant_marker = "<|atom:m2rlab:v0:turn:assistant|>"
        idx = text.find(assistant_marker)
        if idx < 0:
            return text, ""
        prompt = text[:idx]
        response = text[idx + len(assistant_marker) :]
        return prompt, response

    gen_prompt, gen_response = split_prompt_and_response(gen_text, tokenizer_type)

    fragment_note = "[fragment: no complete record found]"

    if tokenizer_type == "amx_bpe":
        if not input_valid:
            input_prompt, _ = split_prompt_and_response_first(input_text, tokenizer_type)
            snapshot_input = input_text + chr(10) + fragment_note
            snapshot_target = split_target_from_input(input_text, tokenizer_type)
        else:
            input_prompt, _ = split_prompt_and_response_first(input_text, tokenizer_type)
            snapshot_input = truncate_to_first_sample(input_prompt) if input_prompt else ""
            snapshot_target = split_target_from_input(input_text, tokenizer_type)
            snapshot_target = snapshot_target[:2000] if snapshot_target else ""
        if gen_response:
            snapshot_gen = gen_response[-500:]
        elif generated is not None:
            prompt_len = len(input_ids[0])
            gen_ids = generated[0][prompt_len:].tolist()
            if gen_ids and amx_tok is not None:
                gen_text_decoded = ids_to_text_amx(torch.tensor(gen_ids), amx_tok)
                snapshot_gen = gen_text_decoded[-500:] if gen_text_decoded else ""
                if not snapshot_gen.strip():
                    snapshot_gen = " ".join(f"[{tid}]" for tid in gen_ids[:50])
                    if len(gen_ids) > 50:
                        snapshot_gen += f" ... ({len(gen_ids)} total tokens)"
            else:
                snapshot_gen = " ".join(f"[{tid}]" for tid in gen_ids[:50])
                if len(gen_ids) > 50:
                    snapshot_gen += f" ... ({len(gen_ids)} total tokens)"
        else:
            snapshot_gen = ""
    else:
        if not input_valid:
            input_prompt, _ = split_prompt_and_response_first(input_text, tokenizer_type)
            snapshot_input = input_text + chr(10) + fragment_note
            snapshot_target = split_target_from_input(input_text, tokenizer_type)
        else:
            input_prompt, _ = split_prompt_and_response_first(input_text, tokenizer_type)
            snapshot_input = input_prompt if input_prompt else ""
            snapshot_target = split_target_from_input(input_text, tokenizer_type)
            snapshot_target = snapshot_target if snapshot_target else ""
        snapshot_gen = gen_response if gen_response else ""

    if reasoning_mode and snapshot_gen:
        think_marker = "<|atom:m2rlab:v0:think|>"
        answer_marker = "<|atom:m2rlab:v0:answer|>"
        if tokenizer_type == "amx_bpe":
            think_marker = "<|scx:v1:think|>"
            answer_marker = "<|scx:v1:answer|>"
        if think_marker in snapshot_gen:
            parts = snapshot_gen.split(think_marker, 1)
            before = parts[0]
            after_think = parts[1]
            if answer_marker in after_think:
                thought_text, answer_text = after_think.split(answer_marker, 1)
                snapshot_gen = before + "[THOUGHT]\n" + thought_text + "\n\n[ANSWER]\n" + answer_text
            else:
                snapshot_gen = before + "[THOUGHT]\n" + after_think

    if generated is not None and tokenizer_type != "amx_bpe":
        full_gen_text = ids_to_text_unicode(generated[0])
        eot_marker = "<|atom:m2rlab:v0:eot|>"
        eot_pos = full_gen_text.find(eot_marker)
        if eot_pos >= 0:
            gen_before_eot = full_gen_text[: eot_pos + len(eot_marker)]
            gen_after_eot = full_gen_text[eot_pos + len(eot_marker) :]
            gen_display = f"  [before_eot]\n  {gen_before_eot}"
            if gen_after_eot.strip():
                gen_display += f"\n\n  [after_eot] ({len(gen_after_eot.strip())} chars)\n  {gen_after_eot}"
        else:
            gen_display = f"  [no_eot_seen]\n  {full_gen_text}"
    elif generated is not None and tokenizer_type == "amx_bpe":
        gen_display = f"  [amx_bpe generation]\n  {ids_to_text_amx(generated[0], amx_tok) if amx_tok else '[generation unavailable]'}"
    else:
        gen_display = "  [2D-body model: no generation]"

    lines = [
        "  [INPUT]",
        f"  {snapshot_input}",
        "",
        "  [TARGET]",
        f"  {snapshot_target}",
        "",
        "  [PREDICTION]",
        f"  {snapshot_gen}",
        "",
        f"  [loss={loss.item():.4f}]",
        "",
        f"  [total_input_tokens={len(input_ids[0])} | total_target_tokens={len(target_ids[0])} | total_generated_tokens={actual_gen_count if generated is not None else 0} | prompt_length_tokens={len(prompt_ids[0])} | newly_generated_tokens={actual_gen_count if generated is not None else 0}]",
    ]
    _gen_elapsed = time.time() - _gen_start
    _gen_tok_s = _gen_tokens / _gen_elapsed if _gen_elapsed > 0 else 0.0
    _actual_gen_count = actual_gen_count
    result = "\n".join(lines)
    if return_latency:
        return result, round(_gen_elapsed, 3), round(_gen_tok_s, 1), _actual_gen_count
    return result
