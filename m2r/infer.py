"""Inference harness for M2R models.

Usage::

    # Chat with a checkpoint (greedy decode)
    python -m m2r.infer --checkpoint checkpoints/v0-rlt-best.pt --tokenizer-type amx_bpe

    # Chat with a checkpoint (sampled decode)
    python -m m2r.infer --checkpoint checkpoints/v0-rlt-best.pt --temperature 0.7 --top-p 0.95

    # Generate text from a prompt (no checkpoint, random model)
    python -m m2r.infer --model v0-rlt --prompt "What is 2+2?"

    # Interactive chat mode
    python -m m2r.infer --checkpoint checkpoints/v0-rlt-best.pt --interactive

    # Quick evaluation on a few samples
    python -m m2r.infer --checkpoint checkpoints/v0-rlt-best.pt --eval-samples 5

"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

# Multi-core threading BEFORE any torch imports
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))

import torch  # noqa: E402

from .config import Config  # noqa: E402
from .data.dataset import TokenizedDataset  # noqa: E402
from .train import (  # noqa: E402
    build_model,
    ids_to_text_unicode,
    ids_to_text_amx,
    full_io_snapshot,
    top_k_samples,
)

# ---------------------------------------------------------------------------
# Tokenizer helpers
# ---------------------------------------------------------------------------


def load_tokenizer(tokenizer_type: str) -> object:
    """Load a tokenizer by type. Returns (tokenizer, tokenizer_type)."""
    if tokenizer_type == "amx_bpe":
        from tokenizers import Tokenizer

        amx_path = Path(__file__).parent / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
        return Tokenizer.from_file(str(amx_path)), tokenizer_type
    elif tokenizer_type == "unicode":
        return None, tokenizer_type
    elif tokenizer_type == "bpe":
        from transformers import AutoTokenizer

        return AutoTokenizer.from_pretrained(
            "nvidia/NVIDIA-Nemotron-Nano-9B-v2",
            trust_remote_code=True,
        ), tokenizer_type
    else:
        raise ValueError(f"Unknown tokenizer type: {tokenizer_type}")


def build_prompt(token: str, tokenizer_type: str, tokenizer: object) -> torch.Tensor:
    """Build a prompt tensor from user text."""
    if tokenizer_type == "amx_bpe":
        # Encode with turn:user marker
        text = f"<|atom:m2rlab:v0:turn:user|>{token}<|atom:m2rlab:v0:turn:assistant|>"
        enc = tokenizer.encode(text)
        return torch.tensor([enc.ids], dtype=torch.long)
    elif tokenizer_type == "unicode":
        # For unicode, encode characters as UTF-8 bytes (matches training)
        chars = f"<|atom:m2rlab:v0:turn:user|>{token}<|atom:m2rlab:v0:turn:assistant|>"
        ids = []
        for ch in chars:
            try:
                for b in ch.encode("utf-8"):
                    ids.append(b)
            except (UnicodeEncodeError, UnicodeDecodeError):
                pass
        return torch.tensor([ids], dtype=torch.long)
    else:
        text = f"<|atom:m2rlab:v0:turn:user|>{token}<|atom:m2rlab:v0:turn:assistant|>"
        enc = tokenizer.encode(text)
        # transformers AutoTokenizer returns list; tokenizers.Tokenizer returns TokenizerOutput
        if isinstance(enc, list):
            return torch.tensor([enc], dtype=torch.long)
        return torch.tensor([enc.ids], dtype=torch.long)


def decode_generation(
    generated_ids: torch.Tensor,
    tokenizer: object,
    tokenizer_type: str,
    input_len: int,
) -> str:
    """Decode generated tokens to text."""
    gen_ids = generated_ids[0][input_len:]
    if tokenizer_type == "amx_bpe":
        return ids_to_text_amx(gen_ids, tokenizer)
    elif tokenizer_type == "bpe":
        # Decode using the BPE tokenizer (NVIDIA Nemotron)
        flat = gen_ids.tolist()
        return tokenizer.decode(flat)
    else:
        return ids_to_text_unicode(gen_ids)


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------


def _get_swa_window(model: torch.nn.Module) -> int | None:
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


def _pad_sequence(seq: torch.Tensor, swa_window: int | None, last_token: int | None = None) -> torch.Tensor:
    """Pad sequence to satisfy SWA window and linear attention chunk constraints.

    For autoregressive generation, pads with the last real token (not zeros)
    so the GRU memory in 2D-body models sees a real token at the end position.
    """
    T = seq.shape[1]
    while True:
        # Linear attention constraint: T % C == 0 where C = min(64, max(1, T//2))
        C = min(64, max(1, T // 2))
        if T % C != 0:
            pad = C - (T % C)
            pad_val = last_token if last_token is not None else 0
            pad_ids = torch.full((1, pad), pad_val, dtype=seq.dtype, device=seq.device)
            seq = torch.cat([seq, pad_ids], dim=1)
            T = seq.shape[1]
            continue
        # SWA constraint: T % window == 0
        if swa_window is not None and T % swa_window != 0:
            pad = swa_window - (T % swa_window)
            pad_val = last_token if last_token is not None else 0
            pad_ids = torch.full((1, pad), pad_val, dtype=seq.dtype, device=seq.device)
            seq = torch.cat([seq, pad_ids], dim=1)
            T = seq.shape[1]
            continue
        return seq


def generate(
    model: torch.nn.Module,
    prompt_ids: torch.Tensor,
    tokenizer: object,
    tokenizer_type: str,
    max_new_tokens: int = 256,
    temperature: float = 0.0,
    top_p: float = 1.0,
    eos_token_id: int | None = None,
    banned_tokens: tuple[int, ...] | None = None,
    repetition_penalty: float = 1.1,
    collapse_threshold: int = 3,
) -> tuple[torch.Tensor, float]:
    """Generate tokens autoregressively with collapse mitigation.

    Args:
        model: The M2R model.
        prompt_ids: Input tokens [1, seq_len].
        tokenizer: Tokenizer for EOS detection.
        tokenizer_type: Type of tokenizer.
        max_new_tokens: Maximum tokens to generate.
        temperature: Sampling temperature (0 = greedy).
        top_p: Nucleus sampling threshold.
        eos_token_id: End-of-sequence token ID.
        banned_tokens: Tuple of token IDs to ban during generation.
        repetition_penalty: Penalty for repeated tokens (>1.0 applies penalty).
        collapse_threshold: Stop if same token repeats this many times.

    Returns:
        Full generated sequence [1, prompt_len + generated_len], and tok/s.
    """
    model.eval()
    swa_window = _get_swa_window(model)
    generated = prompt_ids.clone()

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

    # Build banned-tokens mask for use in _apply_ban
    vocab_size = model.c.vocab_size if hasattr(model, "c") else 16384
    if banned_tokens:
        banned_mask = torch.zeros((vocab_size,), dtype=torch.float32)
        for bt in banned_tokens:
            if 0 <= bt < vocab_size:
                banned_mask[bt] = float("-inf")
        has_banned = True
    else:
        banned_mask = None
        has_banned = False

    gen_start = time.time()
    actual_gen_count = 0
    # Track consecutive repeats for collapse detection
    consecutive_count = 0
    last_token = None

    def _apply_ban(logits_1d):
        """Apply banned-tokens mask to logits.

        If all tokens would be banned (resulting in softmax nan), falls back
        to greedy on the original logits so generation doesn't crash.
        """
        if not has_banned:
            return logits_1d
        masked = logits_1d + banned_mask
        # Check if all masked logits are -inf (all tokens banned)
        if not torch.isfinite(masked).any():
            # All tokens banned — return original logits to avoid softmax(nan)
            return logits_1d
        return masked

    def _apply_repetition_penalty(logits, tokens, penalty):
        """Apply repetition penalty to logits for previously generated tokens."""
        if penalty == 1.0:
            return logits
        tokens_flat = tokens.view(-1)
        for t in tokens_flat:
            t = t.item()
            if 0 <= t < logits.shape[0]:
                if logits[t] < 0:
                    logits[t] /= penalty
                else:
                    logits[t] *= penalty
        return logits

    if is_2d_body:
        # 2D-body models: body returns [B, d_model], need to append tokens
        last_real_token = int(prompt_ids[0, -1].item())
        for _ in range(max_new_tokens):
            with torch.no_grad():
                # Use seq_body if available (FastSimCoT with sequence loss)
                body_fn = getattr(model, "seq_body", model.body)
                h = body_fn(_pad_sequence(generated, swa_window, last_real_token), None)  # [B, d_model]
                l = model.tied_logits(h)  # [B, V]

            logits = l.squeeze(0)

            # Apply repetition penalty
            if repetition_penalty > 1.0 and generated.shape[1] > 0:
                logits = _apply_repetition_penalty(logits, generated, repetition_penalty)

            # Apply banned tokens
            logits = _apply_ban(logits)

            if temperature > 0:
                # Top-p sampling
                logits = logits / temperature
                probs = torch.softmax(logits, dim=-1)
                sorted_probs, sorted_indices = torch.sort(probs, descending=True)
                cum_probs = torch.cumsum(sorted_probs, dim=-1)
                cutoff_idx = torch.searchsorted(cum_probs, top_p, right=True)
                top_p_indices = sorted_indices[: cutoff_idx + 1]
                top_p_probs = probs[top_p_indices]
                top_p_probs = top_p_probs / top_p_probs.sum()
                next_token = torch.multinomial(top_p_probs, 1).unsqueeze(0)
            else:
                next_token = logits.argmax(dim=-1, keepdim=True).unsqueeze(0)

            last_real_token = int(next_token.item())

            # Collapse detection
            if last_token is not None and last_real_token == last_token:
                consecutive_count += 1
            else:
                consecutive_count = 0
                last_token = last_real_token

            if consecutive_count >= collapse_threshold:
                print(f"\\n[Collapsed: token {last_real_token} repeated {consecutive_count + 1} times, stopping early]", file=sys.stderr)
                break

            generated = torch.cat([generated, next_token], dim=1)
            actual_gen_count += 1
            if eos_token_id > 0 and last_real_token == eos_token_id:
                break
    else:
        # 3D-body models: standard autoregressive generation
        last_real_token = int(prompt_ids[0, -1].item())
        for step in range(max_new_tokens):
            with torch.no_grad():
                h = model.body(_pad_sequence(generated, swa_window, last_real_token), None)
                l = model.tied_logits(h)
                next_logits = l[:, -1, :]  # [1, V]

            logits = next_logits.squeeze(0)

            # Apply repetition penalty
            if repetition_penalty > 1.0 and generated.shape[1] > 0:
                logits = _apply_repetition_penalty(logits, generated, repetition_penalty)

            # Apply banned tokens
            logits = _apply_ban(logits)

            if temperature > 0:
                logits = logits / temperature
                probs = torch.softmax(logits, dim=-1)
                sorted_probs, sorted_indices = torch.sort(probs, descending=True)
                cum_probs = torch.cumsum(sorted_probs, dim=-1)
                cutoff_idx = torch.searchsorted(cum_probs, top_p, right=True)
                top_p_indices = sorted_indices[: cutoff_idx + 1]
                top_p_probs = probs[top_p_indices]
                top_p_probs = top_p_probs / top_p_probs.sum()
                next_token = torch.multinomial(top_p_probs, 1).unsqueeze(0)
            else:
                next_token = logits.argmax(dim=-1, keepdim=True).unsqueeze(0)

            last_real_token = int(next_token.item())

            # Collapse detection
            if last_token is not None and last_real_token == last_token:
                consecutive_count += 1
            else:
                consecutive_count = 0
                last_token = last_real_token

            if consecutive_count >= collapse_threshold:
                print(f"\\n[Collapsed: token {last_real_token} repeated {consecutive_count + 1} times, stopping early]", file=sys.stderr)
                break

            if eos_token_id > 0 and last_real_token == eos_token_id:
                break
            generated = torch.cat([generated, next_token], dim=1)
            actual_gen_count += 1

    elapsed = time.time() - gen_start
    tok_s = actual_gen_count / elapsed if elapsed > 0 else 0
    model.train()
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
        "--banned-tokens",
        type=str,
        default=None,
        help="Token IDs to ban during generation. Format: 'start-end' (e.g. '256-16383'), 'a,b,c', or 'pua-safe'.",
    )
    parser.add_argument(
        "--repetition-penalty",
        type=float,
        default=1.1,
        help="Repetition penalty for generated tokens (>1.0 applies penalty, 1.0 = no penalty)",
    )
    parser.add_argument(
        "--collapse-threshold",
        type=int,
        default=3,
        help="Stop generation if same token repeats this many times (collapse detection)",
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
    args = parser.parse_args()

    # Parse banned tokens
    banned_tokens = None
    if args.banned_tokens:
        raw = args.banned_tokens
        if raw == "pua-safe":
            pua_bytes = {128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 176, 243}
            banned_non_pua = sorted(set(range(128, 256)) - pua_bytes)
            banned_high = list(range(256, 16384))
            banned_tokens = tuple(banned_non_pua + banned_high)
        elif "-" in raw and "," not in raw:
            start, end = raw.split("-")
            banned_tokens = tuple(range(int(start), int(end) + 1))
        else:
            banned_tokens = tuple(int(x) for x in raw.split(","))
        print(f"Banned tokens: {len(banned_tokens)} IDs ({banned_tokens[0]}..{banned_tokens[-1] if banned_tokens else 'N/A'})", file=sys.stderr)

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

    model = build_model(
        config,
        args.model,
        encoder_layers=args.encoder_layers,
        decoder_layers=args.decoder_layers,
        sliding_window=args.sliding_window,
        readout=args.readout,
    )

    if args.checkpoint:
        print(f"Loading checkpoint: {args.checkpoint}")
        state_dict = torch.load(args.checkpoint, map_location="cpu", weights_only=True)
        # Handle both direct state_dicts and wrapped dicts
        if "state_dict" in state_dict:
            state_dict = state_dict["state_dict"]
        model.load_state_dict(state_dict, strict=False)
        print("Checkpoint loaded successfully")
    else:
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
            banned_tokens=banned_tokens,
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
        )


if __name__ == "__main__":
    main()
