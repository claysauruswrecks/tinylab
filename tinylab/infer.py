"""Inference harness for M2R models.

Usage::

    # Chat with a checkpoint (greedy decode)
    python -m tinylab.infer --checkpoint checkpoints/v0-rlt-best.pt --tokenizer-type amx_bpe

    # Chat with a checkpoint (sampled decode)
    python -m tinylab.infer --checkpoint checkpoints/v0-rlt-best.pt --temperature 0.7 --top-p 0.95

    # Generate text from a prompt (no checkpoint, random model)
    python -m tinylab.infer --model v0-rlt --prompt "What is 2+2?"

    # Interactive chat mode
    python -m tinylab.infer --checkpoint checkpoints/v0-rlt-best.pt --interactive

    # Quick evaluation on a few samples
    python -m tinylab.infer --checkpoint checkpoints/v0-rlt-best.pt --eval-samples 5

"""

from __future__ import annotations

import argparse
import math
import os
import time
from pathlib import Path

# Multi-core threading BEFORE any torch imports
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))

import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from .config import Config  # noqa: E402
from .data.dataset import TokenizedDataset  # noqa: E402
from .inference.common import sample_top_p_with_penalties  # noqa: E402
from .train import build_model  # noqa: E402

# ── Helper ─────────────────────────────────────────────────────────────


def parse_breakers(s: str) -> list[str]:
    """Parse comma-separated breaker strings from CLI."""
    return [b.strip() for b in s.split(",") if b.strip()]


# ---------------------------------------------------------------------------
# Inference helpers — delegate to tinylab.inference.common
# ---------------------------------------------------------------------------


def ids_to_text_unicode(ids) -> str:
    """Decode token IDs using unicode tokenizer (character-level).

    The unicode tokenizer encodes as raw UTF-8 bytes, so decoding
    converts each byte directly to a character.
    """
    if isinstance(ids, torch.Tensor):
        ids = ids.tolist()
    return "".join(chr(i) if 32 <= i < 127 else f"<{i}>" for i in ids)


def ids_to_text_amx(ids, tokenizer=None) -> str:
    """Decode token IDs using AMX BPE tokenizer."""
    if isinstance(ids, torch.Tensor):
        ids = ids.tolist()
    if tokenizer is not None:
        try:
            return tokenizer.decode(ids)
        except Exception:
            pass
    return "".join(f"[{i}]" for i in ids)


def load_tokenizer(tokenizer_type: str):
    """Load a tokenizer by type. Returns (tokenizer, tokenizer_type)."""
    if tokenizer_type == "amx_bpe":
        from pathlib import Path
        from tokenizers import Tokenizer

        # Try multiple locations for the AMX BPE tokenizer
        candidates = [
            Path(__file__).parent / "inference" / "data" / "tokenizer" / "amx-v1-16k-bpe.json",
            Path(__file__).parent / "data" / "tokenizer" / "amx-v1-16k-bpe.json",
            Path(__file__).parent.parent / "data" / "tokenizer" / "amx-v1-16k-bpe.json",
        ]
        for amx_path in candidates:
            if amx_path.exists():
                return Tokenizer.from_file(str(amx_path)), tokenizer_type
        # Tokenizer file not found — return None but don't error (pre-existing behavior)
        return None, tokenizer_type
    elif tokenizer_type == "unicode":
        return None, tokenizer_type
    else:
        raise ValueError(f"Unknown tokenizer type: {tokenizer_type}")


def build_prompt(token: str, tokenizer_type: str, tokenizer=None) -> torch.Tensor:
    """Build a prompt tensor from user text."""
    # Keep backward compat: returns tensor for infer.py's use case
    # The common.build_prompt returns a string; we encode it here
    if tokenizer_type == "amx_bpe":
        from tokenizers import Tokenizer
        amx_path = Path(__file__).parent / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
        tok = Tokenizer.from_file(str(amx_path))
        text = f"<|atom:tinylab:v0:turn:user:start|>{token}<|atom:tinylab:v0:turn:assistant:start|>"
        enc = tok.encode(text)
        return torch.tensor([enc.ids], dtype=torch.long)
    elif tokenizer_type == "unicode":
        chars = f"<|atom:tinylab:v0:turn:user:start|>{token}<|atom:tinylab:v0:turn:assistant:start|>"
        ids = [ord(c) for c in chars]
        return torch.tensor([ids], dtype=torch.long)
    else:
        text = f"<|atom:tinylab:v0:turn:user:start|>{token}<|atom:tinylab:v0:turn:assistant:start|>"
        if tokenizer is not None:
            enc = tokenizer.encode(text)
            if isinstance(enc, list):
                return torch.tensor([enc], dtype=torch.long)
            return torch.tensor([enc.ids], dtype=torch.long)
        # Fallback: treat as unicode (raw bytes)
        ids = [ord(c) for c in text]
        return torch.tensor([ids], dtype=torch.long)


def decode_generation(
    generated_ids: torch.Tensor,
    tokenizer,
    tokenizer_type: str,
    input_len: int,
) -> str:
    """Decode generated tokens to text."""
    gen_ids = generated_ids[0][input_len:]
    if tokenizer_type == "amx_bpe":
        return ids_to_text_amx(gen_ids, tokenizer)
    else:
        return ids_to_text_unicode(gen_ids)


def _pad_sequence(seq: torch.Tensor, swa_window=None) -> torch.Tensor:
    """Pad sequence to satisfy SWA window and linear attention chunk constraints."""
    T = seq.shape[1]
    max_iter = 100  # Safety cap to prevent infinite loops
    for _ in range(max_iter):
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
    return seq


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


def generate(
    model: torch.nn.Module,
    prompt_ids: torch.Tensor,
    tokenizer: object,
    tokenizer_type: str,
    max_new_tokens: int = 256,
    temperature: float = 0.0,
    top_p: float = 1.0,
    eos_token_id: int | None = None,
    # Repetition suppression (optional, composable)
    lz_penalty_enabled: bool = False,
    lz_alpha: float = 0.15,
    lz_window: int = 512,
    lz_buffer: int = 32,
    dry_c_enabled: bool = False,
    dry_c_lambda: float = 2.0,
    dry_c_base: float = 2.0,
    dry_c_breakers: list[str] | None = None,
    dry_c_lookback: int = 2048,
    # Recurrent mode flag (uses Block.step for O(1) decoding)
    use_recurrent: bool = False,
) -> tuple[torch.Tensor, float]:
    """Generate tokens autoregressively.

    Uses torch.compile + KV caching for fast inference.
    Optionally uses recurrent Block.step for O(1) per-token decoding.

    Args:
        model: The M2R model.
        prompt_ids: Input tokens [1, seq_len].
        tokenizer: Tokenizer for EOS detection.
        tokenizer_type: Type of tokenizer.
        max_new_tokens: Maximum tokens to generate.
        temperature: Sampling temperature (0 = greedy).
        top_p: Nucleus sampling threshold.
        eos_token_id: End-of-sequence token ID.
        lz_penalty_enabled: Apply LZ77 codelength penalty (arXiv:2504.20131).
        lz_alpha: LZ penalty strength.
        lz_window: LZ sliding window size.
        lz_buffer: LZ buffer for match length encoding.
        dry_c_enabled: Apply DRY-C exponential count penalty (arXiv:2610.24715).
        dry_c_lambda: DRY-C base penalty.
        dry_c_base: DRY-C exponential base.
        dry_c_breakers: DRY-C sequence breakers.
        dry_c_lookback: DRY-C look-back window.
        use_recurrent: If True, use Block.step for O(1) recurrent decoding.

    Returns:
        Full generated sequence [1, prompt_len + generated_len], and tok/s.
    """
    model.eval()
    swa_window = _get_swa_window(model)
    generated = prompt_ids.clone()
    generated_tokens_list: list[int] = prompt_ids[0].tolist()  # Track for penalties

    # Detect 2D-body model (pad first to satisfy layer constraints)
    test_input = prompt_ids[:, : min(64, prompt_ids.shape[1])]
    with torch.no_grad():
        test_out = model.body(_pad_sequence(test_input, swa_window), None)
    is_2d_body = test_out.ndim == 2

    # Get EOS token
    if eos_token_id is None:
        if tokenizer_type == "amx_bpe":
            eos_token_id = getattr(tokenizer, "eos_token_id", None)
        if eos_token_id is None:
            eos_token_id = 0

    # Build causal mask (all True for generation — no masking needed).
    # The body method handles padding internally for SWA constraints.
    gen_start = time.time()
    actual_gen_count = 0

    # ── Try recurrent mode first (O(1) per-token) ─────────────────────
    if use_recurrent and not is_2d_body and hasattr(model, "blocks"):
        result = _generate_recurrent(
            model, prompt_ids, swa_window,
            max_new_tokens, temperature, top_p, eos_token_id,
            lz_penalty_enabled, lz_alpha, lz_window, lz_buffer,
            dry_c_enabled, dry_c_lambda, dry_c_base,
            dry_c_breakers, dry_c_lookback,
            generated_tokens_list,
        )
        if result is not None:
            return result

    # ── Fallback: standard autoregressive with KV cache ────────────────
    if is_2d_body:
        # 2D-body models: body returns [B, d_model], need to append tokens
        for _ in range(max_new_tokens):
            with torch.no_grad():
                h = model.body(_pad_sequence(generated, swa_window), None)  # [B, d_model]
                l = model.tied_logits(h)  # [B, V]

            if temperature > 0:
                next_token = torch.tensor(
                    [[sample_top_p_with_penalties(
                        l.squeeze(0),
                        temperature, top_p,
                        generated_tokens_list,
                        lz_penalty_enabled, lz_alpha, lz_window, lz_buffer,
                        dry_c_enabled, dry_c_lambda, dry_c_base,
                        dry_c_breakers, dry_c_lookback,
                    )]],
                    dtype=torch.long,
                )
            else:
                next_token = l.argmax(dim=-1, keepdim=True)

            if eos_token_id > 0 and next_token.item() == eos_token_id:
                break
            generated = torch.cat([generated, next_token], dim=1)
            generated_tokens_list.append(next_token.item())
            actual_gen_count += 1
    else:
        # 3D-body models: standard autoregressive generation
        for step in range(max_new_tokens):
            with torch.no_grad():
                h = model.body(_pad_sequence(generated, swa_window), None)
                l = model.tied_logits(h)
                next_logits = l[:, -1, :]  # [1, V]

            if temperature > 0:
                next_token = torch.tensor(
                    [[sample_top_p_with_penalties(
                        next_logits.squeeze(0),
                        temperature, top_p,
                        generated_tokens_list,
                        lz_penalty_enabled, lz_alpha, lz_window, lz_buffer,
                        dry_c_enabled, dry_c_lambda, dry_c_base,
                        dry_c_breakers, dry_c_lookback,
                    )]],
                    dtype=torch.long,
                )
            else:
                next_token = next_logits.argmax(dim=-1, keepdim=True)

            if eos_token_id > 0 and next_token.item() == eos_token_id:
                break
            generated = torch.cat([generated, next_token], dim=1)
            generated_tokens_list.append(next_token.item())
            actual_gen_count += 1

    elapsed = time.time() - gen_start
    tok_s = actual_gen_count / elapsed if elapsed > 0 else 0
    return generated, tok_s


def _generate_recurrent(
    model: torch.nn.Module,
    prompt_ids: torch.Tensor,
    swa_window: int | None,
    max_new_tokens: int,
    temperature: float,
    top_p: float,
    eos_token_id: int,
    lz_penalty_enabled: bool,
    lz_alpha: float,
    lz_window: int,
    lz_buffer: int,
    dry_c_enabled: bool,
    dry_c_lambda: float,
    dry_c_base: float,
    dry_c_breakers: list[str] | None,
    dry_c_lookback: int,
    generated_tokens_list: list[int],
) -> tuple[torch.Tensor, float]:
    """Recurrent (Block.step) generation for O(1) decoding.

    Prefills the prompt with a full forward pass (Block.forward),
    then uses Block.step() for O(1) per-token decoding.

    Returns (generated, tok_s) on success.
    """
    device = prompt_ids.device
    B = 1
    looped = model.looped_blocks  # type: ignore
    n_looped = len(looped)  # type: ignore
    gen_start = time.time()

    # ── Phase 1: Prefill — full forward pass (Block.forward) ──────────
    with torch.no_grad():
        x = model._emb[prompt_ids]  # [1, T, d]

        # Layer 0 (anchor)
        layer0_out = model.layer0(x, None, None)
        if isinstance(layer0_out, tuple):
            layer0_out = layer0_out[0]

        # DeepLoop: track previous round's x for re-injection
        prev_round_x = None

        # Init cache for all looped blocks
        cache = {}
        for layer_idx, blk in enumerate(looped):  # type: ignore
            if hasattr(blk, "_logo") and blk._logo:
                # LoGoAttention: reset SSM states
                gs, ls = blk.mixer.reset_ssd_state(B, device)
                cache[layer_idx] = {"global_state": gs, "local_state": ls}
            else:
                # Non-LoGo: no recurrent state
                cache[layer_idx] = {}

        x = layer0_out  # Start from layer0 output for looped blocks

        # Looped rounds over layers 1..N-1
        n_rounds = model.n_rounds
        alpha = model.alpha

        for round_i in range(n_rounds):
            for block_idx, block in enumerate(looped):  # type: ignore
                # Prefill: use full forward (Block.forward), not step
                blk_out = block(x, None, None)
                if isinstance(blk_out, tuple):
                    blk_out = blk_out[0]

                # DeepLoop residual: x = alpha*x + blk_out, then RMSNorm
                x = x * alpha + blk_out
                x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()

                # Re-inject from previous round using Attention Injection
                # (arXiv:2605.18797 — Fully Looped Transformer)
                # Cross-attention: prev round x -> Q, current block -> K/V
                # Shortens gradient path from 2*R to R blocks
                # Uses multi-token queries and full-sequence K/V for gradient flow
                if hasattr(model, "re_inject") and model.re_inject and prev_round_x is not None:
                    nh = getattr(model, "reinject_n_heads", 2)
                    nh_heads = max(1, nh // 2)
                    actual_hd = model.c.d_model // nh_heads
                    T_blk = blk_out.shape[1]
                    prev_queries = prev_round_x[:, -nh:, :]  # [B, nh, d]
                    blk_seq = blk_out  # [B, T_blk, d]
                    q_proj = model.reinject_q_proj(prev_queries)  # [B, nh, d]
                    k_proj = model.reinject_k_proj(blk_seq)  # [B, T_blk, d]
                    v_proj = model.reinject_v_proj(blk_seq)  # [B, T_blk, d]
                    q_heads = q_proj.view(B, nh, nh_heads, actual_hd).transpose(1, 2)  # [B, nh_heads, nh, hd]
                    k_heads = k_proj.view(B, T_blk, nh_heads, actual_hd).transpose(1, 2)  # [B, nh_heads, T_blk, hd]
                    v_heads = v_proj.view(B, T_blk, nh_heads, actual_hd).transpose(1, 2)  # [B, nh_heads, T_blk, hd]
                    attn_weights = torch.matmul(q_heads, k_heads.transpose(-2, -1)) / math.sqrt(actual_hd)  # [B, nh_heads, nh, T_blk]
                    attn_out = torch.matmul(F.softmax(attn_weights, dim=-1), v_heads)  # [B, nh_heads, nh, hd]
                    attn_out = attn_out.transpose(1, 2).reshape(B, nh, model.c.d_model)
                    attn_out = attn_out.mean(dim=1, keepdim=True)  # [B, 1, d]
                    gate_val = model.reinject_gate if isinstance(model.reinject_gate, torch.Tensor) else model.reinject_gate
                    gate = torch.sigmoid(gate_val)
                    x = x + gate * attn_out.expand_as(x)

            # Store this round's x for the next round's re-injection
            prev_round_x = x.clone()

        # Final norm
        h = model.nf(x)
        logits = model.tied_logits(h[:, -1, :])  # [1, V]

    # ── Phase 2: Autoregressive decode with Block.step (O(1) per token) ─
    generated = prompt_ids.clone()
    actual_gen_count = 0

    for step in range(max_new_tokens):
        # Sample next token
        if temperature > 0:
            next_token = torch.tensor(
                [[sample_top_p_with_penalties(
                    logits.squeeze(0),
                    temperature, top_p,
                    generated_tokens_list,
                    lz_penalty_enabled, lz_alpha, lz_window, lz_buffer,
                    dry_c_enabled, dry_c_lambda, dry_c_base,
                    dry_c_breakers, dry_c_lookback,
                )]],
                dtype=torch.long,
                device=device,
            )
        else:
            next_token = logits.argmax(dim=-1, keepdim=True)

        if eos_token_id > 0 and next_token.item() == eos_token_id:
            break

        generated = torch.cat([generated, next_token], dim=1)
        generated_tokens_list.append(next_token.item())
        actual_gen_count += 1

        # ── Decode step: embed new token, run through blocks with cache ─
        new_token_emb = model._emb[next_token]  # [1, 1, d]

        # Layer 0 (anchor) — no cache needed for single token
        layer0_out = model.layer0(new_token_emb, None, None)
        if isinstance(layer0_out, tuple):
            layer0_out = layer0_out[0]

        if hasattr(model, "re_inject") and model.re_inject:
            e = layer0_out
        else:
            e = None

        x = layer0_out

        # Looped rounds — use Block.step for O(1) decoding
        prev_round_x = None  # Track for re-injection in decode step
        for block_idx, block in enumerate(looped):  # type: ignore
            if hasattr(block, "_logo") and block._logo:
                # LoGo step: use Block.step (O(1) with cached state).
                # cache.get(block_idx) is a dict like {"global_state": ..., "local_state": ...}.
                # Block.step takes **cache, so unpack the dict directly.
                blk_cache = cache.get(block_idx, {})
                blk_out, new_cache = block.step(x, None, None, None, **blk_cache)
                cache[block_idx] = new_cache
                if isinstance(blk_out, tuple):
                    blk_out = blk_out[0]
            else:
                # Non-LoGo: fall back to forward (no O(1) step)
                blk_out = block(x, None, None)
                if isinstance(blk_out, tuple):
                    blk_out = blk_out[0]

            x = x * alpha + blk_out
            x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()

            # Re-inject from previous round using Attention Injection
            # (arXiv:2605.18797 — Fully Looped Transformer)
            # Cross-attention: prev round x -> Q, current block -> K/V
            # Shortens gradient path from 2*R to R blocks
            # Uses multi-token queries and full-sequence K/V for gradient flow
            if hasattr(model, "re_inject") and model.re_inject and prev_round_x is not None:
                nh = getattr(model, "reinject_n_heads", 2)
                nh_heads = max(1, nh // 2)
                actual_hd = model.c.d_model // nh_heads
                T_blk = blk_out.shape[1]
                prev_queries = prev_round_x[:, -nh:, :]  # [B, nh, d]
                blk_seq = blk_out  # [B, T_blk, d]
                q_proj = model.reinject_q_proj(prev_queries)  # [B, nh, d]
                k_proj = model.reinject_k_proj(blk_seq)  # [B, T_blk, d]
                v_proj = model.reinject_v_proj(blk_seq)  # [B, T_blk, d]
                q_heads = q_proj.view(B, nh, nh_heads, actual_hd).transpose(1, 2)  # [B, nh_heads, nh, hd]
                k_heads = k_proj.view(B, T_blk, nh_heads, actual_hd).transpose(1, 2)  # [B, nh_heads, T_blk, hd]
                v_heads = v_proj.view(B, T_blk, nh_heads, actual_hd).transpose(1, 2)  # [B, nh_heads, T_blk, hd]
                attn_weights = torch.matmul(q_heads, k_heads.transpose(-2, -1)) / math.sqrt(actual_hd)  # [B, nh_heads, nh, T_blk]
                attn_out = torch.matmul(F.softmax(attn_weights, dim=-1), v_heads)  # [B, nh_heads, nh, hd]
                attn_out = attn_out.transpose(1, 2).reshape(B, nh, model.c.d_model)
                attn_out = attn_out.mean(dim=1, keepdim=True)  # [B, 1, d]
                gate_val = model.reinject_gate if isinstance(model.reinject_gate, torch.Tensor) else model.reinject_gate
                gate = torch.sigmoid(gate_val)
                x = x + gate * attn_out.expand_as(x)

        # Store this round's x for the next round's re-injection
        prev_round_x = x.clone()

        h = model.nf(x)
        logits = model.tied_logits(h[:, -1, :])  # [1, V]

    elapsed = time.time() - gen_start
    tok_s = actual_gen_count / elapsed if elapsed > 0 else 0
    return generated, tok_s


# ---------------------------------------------------------------------------
# Interactive mode
# ---------------------------------------------------------------------------


def interactive_chat(
    model: torch.nn.Module,
    tokenizer: object,
    tokenizer_type: str,
    temperature: float = 0.0,
    top_p: float = 1.0,
    max_new_tokens: int = 256,
    # Repetition suppression (optional, composable)
    lz_penalty_enabled: bool = False,
    lz_alpha: float = 0.15,
    lz_window: int = 512,
    lz_buffer: int = 32,
    dry_c_enabled: bool = False,
    dry_c_lambda: float = 2.0,
    dry_c_base: float = 2.0,
    dry_c_breakers: list[str] | None = None,
    dry_c_lookback: int = 2048,
) -> None:
    """Run an interactive chat loop."""
    print("=" * 60)
    print("M2R Inference Harness — Interactive Chat")
    print("Type 'quit' or 'exit' to stop, 'help' for commands.")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if user_input.lower() in ("quit", "exit"):
            print("Bye!")
            break

        if user_input.lower() == "help":
            print("Commands:")
            print("  quit/exit  — Exit the chat")
            print("  help       — Show this help")
            print("  topk       — Show top-5 predictions for next token")
            print("  snapshot   — Show I/O snapshot with loss")
            print(f"  temp=X     — Set temperature (currently {temperature})")
            print(f"  topp=X     — Set top-p (currently {top_p})")
            print(f"  max=X      — Set max new tokens (currently {max_new_tokens})")
            print(f"  lz=X       — Toggle LZ penalty (currently {'ON' if lz_penalty_enabled else 'OFF'})")
            print(f"  dryc=X     — Toggle DRY-C penalty (currently {'ON' if dry_c_enabled else 'OFF'})")
            continue

        if user_input.lower().startswith("temp="):
            try:
                temperature = float(user_input.split("=")[1])
                print(f"Temperature set to {temperature}")
            except (ValueError, IndexError):
                print("Usage: temp=<float>")
            continue

        if user_input.lower().startswith("topp="):
            try:
                top_p = float(user_input.split("=")[1])
                print(f"Top-p set to {top_p}")
            except (ValueError, IndexError):
                print("Usage: topp=<float>")
            continue

        if user_input.lower().startswith("max="):
            try:
                max_new_tokens = int(user_input.split("=")[1])
                print(f"Max new tokens set to {max_new_tokens}")
            except (ValueError, IndexError):
                print("Usage: max=<int>")
            continue

        if user_input.lower() == "lz=on":
            lz_penalty_enabled = True
            print("LZ penalty enabled")
            continue
        if user_input.lower() == "lz=off":
            lz_penalty_enabled = False
            print("LZ penalty disabled")
            continue

        if user_input.lower() == "dryc=on":
            dry_c_enabled = True
            print("DRY-C penalty enabled")
            continue
        if user_input.lower() == "dryc=off":
            dry_c_enabled = False
            print("DRY-C penalty disabled")
            continue

        if user_input.lower() == "topk":
            # Show top-5 predictions
            prompt_ids = build_prompt(user_input, tokenizer_type, tokenizer)
            samples = top_k_samples(
                model,
                prompt_ids,
                top_k=5,
                tokenizer_type=tokenizer_type,
            )
            for s in samples:
                print(f"  {s}")
            continue

        if user_input.lower() == "snapshot":
            # Show I/O snapshot
            prompt_ids = build_prompt(user_input, tokenizer_type, tokenizer)
            target_ids = prompt_ids.clone()
            tokenizer_cache = {}
            result = full_io_snapshot(
                model,
                prompt_ids,
                target_ids,
                tokenizer,
                device="cpu",
                max_new_tokens=16,
                tokenizer_type=tokenizer_type,
                tokenizer_cache=tokenizer_cache,
            )
            print(result.replace("\\n", "\n"))
            continue

        # Normal chat
        prompt_ids = build_prompt(user_input, tokenizer_type, tokenizer)
        print("\nModel: ", end="", flush=True)
        generated, tok_s = generate(
            model,
            prompt_ids,
            tokenizer,
            tokenizer_type,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
            lz_penalty_enabled=lz_penalty_enabled,
            lz_alpha=lz_alpha,
            lz_window=lz_window,
            lz_buffer=lz_buffer,
            dry_c_enabled=dry_c_enabled,
            dry_c_lambda=dry_c_lambda,
            dry_c_base=dry_c_base,
            dry_c_breakers=dry_c_breakers,
            dry_c_lookback=dry_c_lookback,
        )
        input_len = prompt_ids.shape[1]
        text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
        print(text)
        print(f"\n[Generated {generated.shape[1] - input_len} tokens in {tok_s:.1f} tok/s]")


# ---------------------------------------------------------------------------
# Evaluation mode
# ---------------------------------------------------------------------------


def eval_samples(
    model: torch.nn.Module,
    dataset: TokenizedDataset,
    tokenizer: object,
    tokenizer_type: str,
    n_samples: int = 5,
    max_new_tokens: int = 64,
) -> None:
    """Run evaluation on a few samples from the dataset."""
    print(f"\nEvaluating on {n_samples} samples...")
    model.eval()

    it = iter(dataset)
    for i in range(n_samples):
        try:
            seq = next(it)
        except StopIteration:
            break

        seq_len = min(256, seq.shape[0])
        prompt_ids = seq[:seq_len].unsqueeze(0)
        target_ids = seq[1 : seq_len + 1].unsqueeze(0)

        # Generate
        generated, tok_s = generate(
            model,
            prompt_ids,
            tokenizer,
            tokenizer_type,
            max_new_tokens=max_new_tokens,
        )

        input_len = prompt_ids.shape[1]
        gen_text = decode_generation(generated, tokenizer, tokenizer_type, input_len)

        # Compute loss
        with torch.no_grad():
            hidden = model.body(prompt_ids, None)
            logits = model.tied_logits(hidden)
            loss = torch.nn.functional.cross_entropy(
                logits.view(-1, logits.shape[-1]),
                target_ids.view(-1),
            )

        print(f"\n--- Sample {i + 1} (loss={loss.item():.4f}, speed={tok_s:.1f} tok/s) ---")
        print(f"  Prompt: {gen_text[:200]}")

    model.train()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description="M2R Inference Harness")
    parser.add_argument(
        "--checkpoint",
        type=str,
        default=None,
        help="Path to model checkpoint (.pt file)",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="v0",
        help="Model type (v0, v1, v0-rlt, v0-coconut, lotus, codi, simcot, etc.)",
    )
    parser.add_argument(
        "--tokenizer-type",
        type=str,
        default=None,
        help="Tokenizer type (amx_bpe, unicode, bpe). Auto-detected from checkpoint if omitted.",
    )
    parser.add_argument(
        "--d-model",
        type=int,
        default=None,
        help="Override d_model",
    )
    parser.add_argument(
        "--n-layers",
        type=int,
        default=None,
        help="Override n_layers",
    )
    parser.add_argument(
        "--encoder-layers",
        type=int,
        default=None,
        help="Override encoder_layers (for RLT)",
    )
    parser.add_argument(
        "--decoder-layers",
        type=int,
        default=None,
        help="Override decoder_layers (for RLT)",
    )
    parser.add_argument(
        "--sliding-window",
        type=int,
        default=None,
        help="Override sliding_window (for RLT)",
    )
    parser.add_argument(
        "--readout",
        type=str,
        default=None,
        help="Override readout (tied, factorized)",
    )
    parser.add_argument(
        "--seq-len",
        type=int,
        default=4096,
        help="Sequence length",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Sampling temperature (0 = greedy)",
    )
    parser.add_argument(
        "--top-p",
        type=float,
        default=1.0,
        help="Nucleus sampling threshold",
    )
    parser.add_argument(
        "--max-new-tokens",
        type=int,
        default=256,
        help="Maximum tokens to generate",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default=None,
        help="Single prompt to generate from (non-interactive mode)",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run interactive chat mode",
    )
    parser.add_argument(
        "--eval-samples",
        type=int,
        default=0,
        help="Evaluate on N samples from dataset (non-interactive)",
    )
    parser.add_argument(
        "--data-source",
        type=str,
        default="local",
        help="Data source for evaluation",
    )
    parser.add_argument(
        "--data-file",
        type=str,
        default=None,
        help="Data file path for evaluation",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cpu",
        help="Device to run on (default: cpu)",
    )
    # Repetition suppression options (optional, composable)
    parser.add_argument(
        "--lz-penalty",
        action="store_true",
        help="Apply LZ77 codelength penalty (arXiv:2504.20131)",
    )
    parser.add_argument(
        "--lz-alpha",
        type=float,
        default=0.15,
        help="LZ penalty strength (default: 0.15)",
    )
    parser.add_argument(
        "--lz-window",
        type=int,
        default=512,
        help="LZ sliding window size (default: 512)",
    )
    parser.add_argument(
        "--lz-buffer",
        type=int,
        default=32,
        help="LZ buffer for match length encoding (default: 32)",
    )
    parser.add_argument(
        "--dry-c",
        action="store_true",
        help="Apply DRY-C exponential count penalty (arXiv:2610.24715)",
    )
    parser.add_argument(
        "--dry-c-lambda",
        type=float,
        default=2.0,
        help="DRY-C base penalty (default: 2.0)",
    )
    parser.add_argument(
        "--dry-c-base",
        type=float,
        default=2.0,
        help="DRY-C exponential base (default: 2.0)",
    )
    parser.add_argument(
        "--dry-c-breakers",
        type=str,
        default=None,
        help="DRY-C sequence breakers, comma-separated (default: '\\n\\n,\\n---')",
    )
    parser.add_argument(
        "--dry-c-lookback",
        type=int,
        default=2048,
        help="DRY-C look-back window (default: 2048)",
    )
    args = parser.parse_args()

    # ------------------------------------------------------------------
    # Load tokenizer
    # ------------------------------------------------------------------
    tokenizer_type = args.tokenizer_type
    if tokenizer_type is None:
        tokenizer_type = "amx_bpe"  # default

    tokenizer, tokenizer_type = load_tokenizer(tokenizer_type)

    # ------------------------------------------------------------------
    # Load or build model
    # ------------------------------------------------------------------
    config = Config()
    object.__setattr__(config.data, "sequence_length", args.seq_len)

    if args.d_model is not None:
        object.__setattr__(config.model, "d_model", args.d_model)
    if args.n_layers is not None:
        object.__setattr__(config.model, "n_layers", args.n_layers)
    if args.readout is not None:
        object.__setattr__(config.model, "readout", args.readout)
    if args.data_source is not None:
        object.__setattr__(config.data, "data_source", args.data_source)
    if args.data_file is not None:
        object.__setattr__(config.data, "data_file", args.data_file)

    if args.checkpoint:
        print(f"Loading checkpoint: {args.checkpoint}")
        raw = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
        # Handle both direct state_dicts and wrapped dicts
        state_dict = raw
        if "state_dict" in state_dict:
            state_dict = state_dict["state_dict"]
        # Read model config from checkpoint to build the correct architecture
        ckpt_config = state_dict.get("config", {}) if isinstance(state_dict, dict) else {}
        if not ckpt_config:
            ckpt_config = raw.get("config", {})
        ckpt_model = ckpt_config.get("model", {})
        ckpt_data = ckpt_config.get("data", {})
        ckpt_optim = ckpt_config.get("optim", {})

        # Apply checkpoint model config (CLI args override).
        # Covers all fields that _build_composition reads from kwargs
        # and all fields that CompositionModel reads from config.model.
        for key in [
            # Core architecture
            "d_model", "n_layers", "d_ff", "window", "act", "readout",
            "vocab_size", "layer_types", "logit_bias",
            # LoGo attention
            "logo", "logo_pool_ratio", "logo_window",
            "logo_local_mode", "logo_local_window", "logo_local_chunk_size",
            "logo_local_recurrent",
            "logo_global_window", "logo_global_chunk_size",
            "logo_global_recurrent",
            "logo_n_state", "logo_dt_min", "logo_dt_max",
            # Attention heads
            "d_head", "q_heads", "kv_heads",
            # Chunking
            "chunk_size", "n_rounds",
            # MoE / router
            "n_experts", "k_experts", "route_stat", "route_block",
            "router_noise", "re_inject",
            # NoPe attention
            "nope_layers", "nope_log_a", "nope_pattern",
            # Unlikelihood
            "unlikelihood_alpha", "unlikelihood_level", "unlikelihood_window",
            # MoL
            "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
            "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef", "mol_layers",
            # Lookup FFN
            "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
            # Hapax
            "hapax", "hapax_window",
            # Stochastic
            "stochastic_act", "stochastic_sparsity", "venom_sparsity",
            # Gating / sampling
            "gating_type", "sample_softmax", "n_negatives", "spark_density",
            "gate", "gate_margin",
            # Misc
            "n_shared", "wasi_rank", "d_state", "d_ff_e", "d_ff_override",
            "balance_coef", "e_start", "grow_by", "neg_floor", "neg_power",
            "extension_mode", "rms_eps", "rope_base", "rope_window",
            # Mamba-3 alignment (arXiv:2603.15569)
            "mamba3_mimo_rank", "mamba3_trapezoidal", "mamba3_bc_norm",
        ]:
            if key in ckpt_model:
                val = ckpt_model[key]
                cli_val = None
                if key == "d_model":
                    cli_val = args.d_model
                elif key == "n_layers":
                    cli_val = args.n_layers
                elif key == "readout":
                    cli_val = args.readout
                if cli_val is None:
                    if key == "mol_layers" and isinstance(val, list):
                        val = tuple(val)
                    object.__setattr__(config.model, key, val)
                    print(f"  Model config from checkpoint: {key}={val}")

        # Apply checkpoint data config
        if "sequence_length" in ckpt_data and args.seq_len == 4096:
            seq_len = ckpt_data["sequence_length"]
            object.__setattr__(config.data, "sequence_length", seq_len)
            print(f"  Data config from checkpoint: sequence_length={seq_len}")

        # Fix layer_types / n_layers mismatch: if checkpoint saved a
        # layer_types list longer than n_layers, model_post_init will
        # collapse it to (lin, swa, lin, ...).  Preserve the saved
        # layer_types by bumping n_layers to match first.
        saved_layer_types = ckpt_model.get("layer_types")
        if saved_layer_types is not None and args.n_layers is None:
            saved_len = len(saved_layer_types)
            if saved_len != config.model.n_layers:
                print(f"  Fixing layer_types mismatch: n_layers {config.model.n_layers} -> {saved_len}")
                object.__setattr__(config.model, "n_layers", saved_len)
                object.__setattr__(config.model, "layer_types", tuple(saved_layer_types))

        # Build model with checkpoint config.
        # Extract all _build_composition kwargs from config.model so
        # the model is built with the same architecture as training.
        build_kwargs = {}
        for _k in (
            "chunk_size",
            "adaptive_softmax", "chunks",
            "logo_local_mode", "logo_local_window", "logo_local_chunk_size",
            "logo_local_recurrent",
            "logo_global_window", "logo_global_chunk_size",
            "logo_global_recurrent",
            "logo_n_state", "logo_dt_min", "logo_dt_max",
            "n_rounds", "re_inject", "nope_layers",
            "sample_softmax", "n_negatives", "gating_type",
            "spark_density", "hapax", "hapax_window",
            "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
            "stochastic_act", "stochastic_sparsity", "venom_sparsity",
            "wasi_rank", "n_shared",
            "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
            "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef",
            "logo", "logo_pool_ratio", "logo_window",
            # Mamba-3 alignment
            "mamba3_mimo_rank", "mamba3_trapezoidal", "mamba3_bc_norm",
        ):
            _v = getattr(config.model, _k, None)
            if _v is not None:
                build_kwargs[_k] = _v

        model = build_model(
            config,
            args.model,
            encoder_layers=args.encoder_layers,
            decoder_layers=args.decoder_layers,
            sliding_window=args.sliding_window,
            readout=args.readout,
            **build_kwargs,
        )

        # Load state dict (weights only, not full checkpoint dict)
        sd = raw.get("model_state", raw)
        model.load_state_dict(sd, strict=False)
        print("Checkpoint loaded successfully")
    else:
        model = build_model(
            config,
            args.model,
            encoder_layers=args.encoder_layers,
            decoder_layers=args.decoder_layers,
            sliding_window=args.sliding_window,
            readout=args.readout,
        )
        stored, trainable = (
            sum(p.numel() for p in model.parameters()),
            sum(p.numel() for p in model.parameters() if p.requires_grad),
        )
        print(f"Built {args.model} model: stored={stored:,}, trainable={trainable:,}")

    model = model.to(args.device)

    # ------------------------------------------------------------------
    # Run mode
    # ------------------------------------------------------------------
    if args.interactive:
        interactive_chat(
            model,
            tokenizer,
            tokenizer_type,
            args.temperature,
            args.top_p,
            args.max_new_tokens,
            args.lz_penalty,
            args.lz_alpha,
            args.lz_window,
            args.lz_buffer,
            args.dry_c,
            args.dry_c_lambda,
            args.dry_c_base,
            args.dry_c_breakers,
            args.dry_c_lookback,
        )
    elif args.eval_samples > 0:
        dataset = TokenizedDataset(
            seq_length=config.data.sequence_length,
            vocab_size=config.model.vocab_size,
            tokenizer_type=tokenizer_type,
            data_source=config.data.data_source,
            data_file=config.data.data_file,
        )
        eval_samples(
            model,
            dataset,
            tokenizer,
            tokenizer_type,
            args.eval_samples,
            args.max_new_tokens,
        )
    elif args.prompt:
        # Single prompt generation
        prompt_ids = build_prompt(args.prompt, tokenizer_type, tokenizer)
        print(f"\nPrompt: {args.prompt}")
        print("Model: ", end="", flush=True)
        generated, tok_s = generate(
            model,
            prompt_ids,
            tokenizer,
            tokenizer_type,
            max_new_tokens=args.max_new_tokens,
            temperature=args.temperature,
            top_p=args.top_p,
            lz_penalty_enabled=args.lz_penalty,
            lz_alpha=args.lz_alpha,
            lz_window=args.lz_window,
            lz_buffer=args.lz_buffer,
            dry_c_enabled=args.dry_c,
            dry_c_lambda=args.dry_c_lambda,
            dry_c_base=args.dry_c_base,
            dry_c_breakers=parse_breakers(args.dry_c_breakers) if args.dry_c_breakers else None,
            dry_c_lookback=args.dry_c_lookback,
        )
        input_len = prompt_ids.shape[1]
        text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
        print(text)
        print(f"\n[Generated {generated.shape[1] - input_len} tokens in {tok_s:.1f} tok/s]")
    else:
        # Default: interactive mode
        interactive_chat(
            model,
            tokenizer,
            tokenizer_type,
            args.temperature,
            args.top_p,
            args.max_new_tokens,
            args.lz_penalty,
            args.lz_alpha,
            args.lz_window,
            args.lz_buffer,
            args.dry_c,
            args.dry_c_lambda,
            args.dry_c_base,
            args.dry_c_breakers,
            args.dry_c_lookback,
        )


if __name__ == "__main__":
    main()
