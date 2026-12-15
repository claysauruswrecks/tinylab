#!/usr/bin/env python3
"""Inspect a M2R training checkpoint.

Usage::

    # Inspect a saved checkpoint
    python scripts/inspect_checkpoint.py checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261211_2221.pt

    # Inspect with custom sequence length
    python scripts/inspect_checkpoint.py checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261211_2221.pt --seq-len 128

    # Run generation test
    python scripts/inspect_checkpoint.py checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261211_2221.pt --generate --prompt hello --max-tokens 20

    # Run forward + backward + gradient check
    python scripts/inspect_checkpoint.py checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261211_2221.pt --grad-check

    # Full inspection suite
    python scripts/inspect_checkpoint.py checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261211_2221.pt --all
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F

# ── Defaults ──────────────────────────────────────────────────────────────

DEFAULT_DEVICE = "cpu"
DEFAULT_SEQ_LEN = 64
DEFAULT_MAX_TOKENS = 16


# ── Helpers ───────────────────────────────────────────────────────────────

def ids_to_text_unicode(ids) -> str:
    """Decode token IDs using unicode tokenizer."""
    if isinstance(ids, torch.Tensor):
        ids = ids.tolist()
    return "".join(chr(i) if 32 <= i < 127 else f"<{i}>" for i in ids)


def print_section(title: str) -> None:
    width = 60
    print(f"\n{'=' * width}")
    print(f"  {title}")
    print(f"{'=' * width}")


def print_kv(key: str, value, indent: int = 2) -> None:
    prefix = " " * indent
    if isinstance(value, (dict,)):
        print(f"{prefix}{key}:")
        for k, v in sorted(value.items()):
            print_kv(k, v, indent + 2)
    elif isinstance(value, (list, tuple)):
        print(f"{prefix}{key}: [{len(value)} items]")
        for i, v in enumerate(value):
            print_kv(f"[{i}]", v, indent + 2)
    else:
        print(f"{prefix}{key}: {value}")


# ── Section 1: Checkpoint metadata ────────────────────────────────────────

def inspect_metadata(raw: dict) -> None:
    """Print checkpoint top-level metadata."""
    print_section("CHECKPOINT METADATA")

    for key in ["step", "best_val_loss", "tokens_seen", "run_name"]:
        val = raw.get(key, "N/A")
        if isinstance(val, (dict, list)):
            print(f"  {key}: {type(val).__name__} ({len(val)} items)")
        else:
            print(f"  {key}: {val}")

    # Model state size
    sd = raw.get("model_state", raw)
    total_params = 0
    total_bytes = 0
    for k, v in sd.items():
        if isinstance(v, torch.Tensor):
            n = v.numel()
            total_params += n
            total_bytes += n * v.element_size()
    print(f"\n  Model state keys: {len(sd)}")
    print(f"  Total parameters: {total_params:,}")
    print(f"  Total size: {total_bytes / 1024 / 1024:.1f} MB")


# ── Section 2: Config verification ───────────────────────────────────────

def inspect_config(raw: dict) -> None:
    """Print config from checkpoint."""
    print_section("CONFIG (from checkpoint)")

    cfg = raw.get("config", {})
    for section in ["model", "data", "optim", "train"]:
        if section in cfg:
            print(f"\n  [{section}]")
            for k, v in sorted(cfg[section].items()):
                if isinstance(v, (dict, list, tuple)):
                    if len(str(v)) < 120:
                        print(f"    {k}: {v}")
                    else:
                        print(f"    {k}: {type(v).__name__} ({len(v)} items)")
                else:
                    print(f"    {k}: {v}")


# ── Section 3: Model architecture ────────────────────────────────────────

def inspect_architecture(model: torch.nn.Module) -> None:
    """Print model architecture details."""
    print_section("MODEL ARCHITECTURE")

    # Parameter count
    try:
        total = sum(p.numel() for p in model.parameters())
    except Exception:
        total = 0
    try:
        trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    except Exception:
        trainable = total
    print(f"  Total parameters: {total:,}")
    print(f"  Trainable parameters: {trainable:,}")
    print(f"  Frozen parameters: {total - trainable:,}")

    # Model type
    model_type = type(model).__name__
    print(f"\n  Model class: {model_type}")

    # CompositionModel-specific
    if model_type == "CompositionModel":
        alpha = getattr(model, "alpha", "N/A")
        beta = getattr(model, "beta", "N/A")
        N = getattr(model, "N", "N/A")
        re_inject = getattr(model, "re_inject", "N/A")
        n_rounds = getattr(model, "n_rounds", "N/A")
        unrolled_depth = getattr(model, "N", "N/A")

        print(f"\n  CompositionModel:")
        print(f"    alpha (scaling): {alpha}")
        print(f"    beta (reinjection): {beta}")
        print(f"    N (unrolled depth): {unrolled_depth}")
        print(f"    re_inject: {re_inject}")
        print(f"    n_rounds: {n_rounds}")

        # Blocks
        if hasattr(model, "blocks"):
            print(f"\n  Blocks ({len(model.blocks)}):")
            for i, block in enumerate(model.blocks):
                mixer = block.mixer
                mixer_type = type(mixer).__name__
                print(f"    Block {i}: {mixer_type}")
                if "LoGo" in mixer_type:
                    # SSD details
                    if hasattr(mixer, "ssd_global"):
                        g = mixer.ssd_global
                        print(f"      ssd_global: chunk_size={getattr(g, 'chunk_size', 'N/A')}, "
                              f"mimo_rank={getattr(g, 'mimo_rank', 'N/A')}")
                    if hasattr(mixer, "_local_ssd"):
                        l = mixer._local_ssd
                        print(f"      _local_ssd: chunk_size={getattr(l, 'chunk_size', 'N/A')}, "
                              f"mimo_rank={getattr(l, 'mimo_rank', 'N/A')}")
                    if hasattr(mixer, "local_wq"):
                        wq = mixer.local_wq
                        if isinstance(wq, torch.nn.Linear):
                            wq = wq.weight
                        print(f"      local_swa: wq={tuple(wq.shape)}, "
                              f"wk={tuple(mixer.local_wk.weight.shape)}, "
                              f"wv={tuple(mixer.local_wv.weight.shape)}")

    # Layer types
    if hasattr(model, "c"):
        c = model.c
        layer_types = getattr(c, "layer_types", None)
        if layer_types:
            print(f"\n  layer_types: {layer_types}")

    # Named parameters by prefix
    print(f"\n  Parameter groups:")
    groups = {}
    for name, param in model.named_parameters():
        prefix = name.split(".")[0]
        if prefix not in groups:
            groups[prefix] = 0
        groups[prefix] += param.numel()
    for prefix, count in sorted(groups.items(), key=lambda x: -x[1]):
        print(f"    {prefix}: {count:,} params")


# ── Section 4: Forward pass ──────────────────────────────────────────────

def inspect_forward(model: torch.nn.Module, seq_len: int, device: str) -> None:
    """Run forward pass and check output."""
    print_section("FORWARD PASS")

    model.eval()
    x = torch.randint(0, model.c.vocab_size, (1, seq_len), device=device)

    t0 = time.time()
    with torch.no_grad():
        out = model(x, None)
    elapsed = time.time() - t0

    print(f"  Input shape:  {tuple(x.shape)}")
    print(f"  Output shape: {tuple(out.shape)}")
    print(f"  Output dtype: {out.dtype}")
    print(f"  Output range: [{out.min():.4f}, {out.max():.4f}]")
    print(f"  Output mean:  {out.mean():.6f}")
    print(f"  Latency:      {elapsed * 1000:.1f} ms")
    print(f"  Tok/s:        {seq_len / elapsed:,.0f}")

    # Check for NaN/Inf
    has_nan = torch.isnan(out).any()
    has_inf = torch.isinf(out).any()
    print(f"  NaN: {has_nan}, Inf: {has_inf}")

    if has_nan or has_inf:
        print("  ** WARNING: NaN or Inf detected in output **")


# ── Section 5: Loss + backward ───────────────────────────────────────────

def inspect_backward(model: torch.nn.Module, seq_len: int, device: str) -> None:
    """Run loss + backward and check gradients."""
    print_section("BACKWARD PASS")

    model.train()
    x = torch.randint(0, model.c.vocab_size, (1, seq_len), device=device)

    loss = model.loss(x, x, None)
    print(f"  Loss: {loss.item():.6f}")

    has_nan = torch.isnan(loss)
    has_inf = torch.isinf(loss)
    print(f"  NaN: {has_nan}, Inf: {has_inf}")

    if not has_nan and not has_inf:
        loss.backward()

        total = 0
        with_grad = 0
        no_grad = 0
        zero_grad = 0
        max_grad = 0.0
        mean_grad = 0.0
        grad_count = 0

        for p in model.parameters():
            total += 1
            if p.grad is not None:
                with_grad += 1
                g_norm = p.grad.norm().item()
                max_grad = max(max_grad, g_norm)
                mean_grad += p.grad.abs().mean().item()
                grad_count += 1
            else:
                no_grad += 1

        if grad_count > 0:
            mean_grad /= grad_count

        print(f"\n  Gradients:")
        print(f"    Params with grad: {with_grad}/{total}")
        print(f"    Params without:   {no_grad}/{total}")
        print(f"    Max grad norm:    {max_grad:.6f}")
        print(f"    Mean grad abs:    {mean_grad:.6f}")

        # Check for NaN/Inf gradients
        bad_grad = 0
        for p in model.parameters():
            if p.grad is not None and (torch.isnan(p.grad).any() or torch.isinf(p.grad).any()):
                bad_grad += 1
        if bad_grad > 0:
            print(f"    ** WARNING: {bad_grad} params have NaN/Inf gradients **")
    else:
        print("  Skipping backward (loss is NaN/Inf)")


# ── Section 6: Generation ────────────────────────────────────────────────

def _pad_to_window(seq: torch.Tensor, window: int) -> torch.Tensor:
    """Pad sequence length to a multiple of the SWA window."""
    T = seq.shape[1]
    if T % window == 0:
        return seq
    pad = window - (T % window)
    pad_token = torch.full((1, pad), 0, dtype=seq.dtype, device=seq.device)
    return torch.cat([seq, pad_token], dim=1)


def inspect_generate(model: torch.nn.Module, prompt: str, max_tokens: int,
                     device: str, tokenizer_type: str = "unicode") -> None:
    """Run generation test.

    CompositionModel with SWA requires sequence length to be a multiple
    of the window size (default 64). We pad the prompt and re-pad after
    each generation step to maintain this constraint. Padding tokens are
    zeros and do not affect the generated output.
    """
    print_section("GENERATION TEST")

    model.eval()

    # Determine the SWA window from the model config
    window = getattr(model.c, "window", 64)

    # Build prompt tensor
    if tokenizer_type == "unicode":
        chars = f"<|atom:tinylab:v0:turn:user:start|>{prompt}<|atom:tinylab:v0:turn:assistant:start|>"
        prompt_ids = torch.tensor([[ord(c) for c in chars]], dtype=torch.long, device=device)
    else:
        prompt_ids = torch.randint(0, model.c.vocab_size, (1, 8), device=device)

    # Pad prompt to satisfy SWA window constraint
    prompt_ids = _pad_to_window(prompt_ids, window)
    prompt_real_len = prompt_ids.shape[1]

    t0 = time.time()
    with torch.no_grad():
        # Simple autoregressive generation
        generated = prompt_ids.clone()
        for _ in range(max_tokens):
            logits = model(generated, None)
            # CompositionModel returns [B, vocab], others return [B, T, vocab]
            if logits.ndim == 3:
                last_logits = logits[:, -1:, :]
                next_token = torch.argmax(F.softmax(last_logits, dim=-1), dim=-1, keepdim=True)
            else:
                last_logits = logits[:, None, :]
                next_token = torch.argmax(F.softmax(last_logits, dim=-1), dim=-1, keepdim=True)
            # next_token is [B, 1, 1] — squeeze to [B, 1]
            next_token = next_token.squeeze(1)
            generated = torch.cat([generated, next_token], dim=1)
            # Re-pad to satisfy SWA window constraint after each extension
            generated = _pad_to_window(generated, window)
            # Stop at EOS (if any)
            if next_token.item() == 0:
                break
    elapsed = time.time() - t0

    # Decode — only show tokens after the original prompt (not padding)
    gen_ids = generated[0][prompt_real_len:].tolist()
    text = ids_to_text_unicode(gen_ids)

    print(f"  Prompt: {prompt}")
    print(f"  Input tokens:  {prompt_real_len} (padded to window={window})")
    print(f"  Generated:     {len(gen_ids)} tokens")
    print(f"  Latency:       {elapsed * 1000:.1f} ms")
    print(f"  Tok/s:         {len(gen_ids) / elapsed:,.0f}")
    print(f"  Output text:   {text}")


# ── Section 6.5: Weight inspection ────────────────────────────────────────

def inspect_weights(model: torch.nn.Module) -> None:
    """Print weight statistics for each module."""
    print_section("WEIGHT STATISTICS")

    for name, param in model.named_parameters():
        # Handle old checkpoint params that may be modules (e.g. in_proj)
        data = param.data if isinstance(param, torch.nn.Parameter) else param
        if isinstance(data, torch.Tensor) and data.numel() > 1000:  # Skip small params
            mean = param.data.mean().item()
            std = param.data.std().item()
            abs_mean = param.data.abs().mean().item()
            n_zeros = (param.data == 0).sum().item()
            sparsity = n_zeros / param.numel()
            print(f"  {name:50s}  mean={mean:+.6f}  std={std:.6f}  abs_mean={abs_mean:.6f}  sparsity={sparsity:.1%}")


# ── Section 7: Checkpoint alignment ──────────────────────────────────────

def inspect_alignment(raw: dict, model: torch.nn.Module) -> None:
    """Check checkpoint keys vs model keys — flag extras and missing."""
    print_section("CHECKPOINT ALIGNMENT")

    saved_keys = set(raw["model_state"].keys())
    fresh_keys = set(model.state_dict().keys())

    missing = sorted(fresh_keys - saved_keys)
    unexpected = sorted(saved_keys - fresh_keys)

    print(f"  Checkpoint keys: {len(saved_keys)}")
    print(f"  Fresh model keys: {len(fresh_keys)}")
    print(f"  Missing from checkpoint: {len(missing)}")
    print(f"  Extra in checkpoint: {len(unexpected)}")

    # Categorize missing
    if missing:
        print(f"\n  ** Missing from checkpoint (random init): **")
        missing_groups = {}
        for k in missing:
            parts = k.split(".")
            group = f"{parts[0]}.{parts[1]}" if len(parts) >= 2 else parts[0]
            missing_groups.setdefault(group, []).append(k)
        for group in sorted(missing_groups):
            keys = missing_groups[group]
            print(f"    {group}: {len(keys)} keys")
            for k in keys[:3]:
                print(f"      {k}")
            if len(keys) > 3:
                print(f"      ... and {len(keys) - 3} more")

    # Categorize extras
    if unexpected:
        print(f"\n  ** Extra in checkpoint (dropped): **")
        extra_groups = {}
        for k in unexpected:
            parts = k.split(".")
            group = f"{parts[0]}.{parts[1]}" if len(parts) >= 2 else parts[0]
            extra_groups.setdefault(group, []).append(k)
        for group in sorted(extra_groups):
            keys = extra_groups[group]
            print(f"    {group}: {len(keys)} keys")
            for k in keys[:3]:
                print(f"      {k}")
            if len(keys) > 3:
                print(f"      ... and {len(keys) - 3} more")

    # Param-level summary
    saved_params = sum(v.numel() for v in raw["model_state"].values() if isinstance(v, torch.Tensor))
    missing_params = sum(
        v.numel() for k, v in raw["model_state"].items()
        if k not in fresh_keys and isinstance(v, torch.Tensor)
    )
    fresh_params = sum(p.numel() for p in model.parameters())
    print(f"\n  Checkpoint params: {saved_params:,}")
    print(f"  Fresh model params: {fresh_params:,}")
    print(f"  Dropped params: {missing_params:,} ({missing_params / saved_params * 100:.1f}%)")

    # Verdict
    if not unexpected and not missing:
        print(f"\n  ** PERFECT MATCH — all keys align **")
    elif not unexpected and missing:
        print(f"\n  ** OK — missing keys are expected (e.g. reinject disabled) **")
    elif unexpected:
        print(f"\n  ** WARNING — {len(unexpected)} extra keys in checkpoint **")
        print(f"  These params were saved by an older model version and will be dropped.")


# ── Main ──────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Inspect a M2R checkpoint")
    parser.add_argument("checkpoint", type=str, help="Path to checkpoint file")
    parser.add_argument("--seq-len", type=int, default=DEFAULT_SEQ_LEN,
                        help=f"Sequence length for forward/backward tests (default: {DEFAULT_SEQ_LEN})")
    parser.add_argument("--device", type=str, default=DEFAULT_DEVICE,
                        help=f"Device (default: {DEFAULT_DEVICE})")
    parser.add_argument("--generate", action="store_true", help="Run generation test")
    parser.add_argument("--prompt", type=str, default="hello",
                        help=f"Prompt for generation (default: '{DEFAULT_MAX_TOKENS}')")
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS,
                        help=f"Max tokens to generate (default: {DEFAULT_MAX_TOKENS})")
    parser.add_argument("--grad-check", action="store_true", help="Run gradient check")
    parser.add_argument("--weights", action="store_true", help="Print weight statistics")
    parser.add_argument("--all", action="store_true", help="Run all inspection sections")
    parser.add_argument("--tokenizer-type", type=str, default="unicode",
                        help="Tokenizer type: unicode or amx_bpe")
    args = parser.parse_args()

    ckpt_path = Path(args.checkpoint)
    if not ckpt_path.exists():
        print(f"ERROR: checkpoint not found: {ckpt_path}")
        sys.exit(1)

    device = torch.device(args.device)

    # Load checkpoint
    print(f"Loading checkpoint: {ckpt_path}")
    raw = torch.load(ckpt_path, map_location="cpu", weights_only=False)

    # Build config and model
    from tinylab.train.config import Config
    from tinylab.train.models import _build_composition

    cfg = Config.from_dict(raw["config"])

    model_kwargs = {
        "logo": True,
        "logo_local_mode": cfg.model.logo_local_mode,
        "logo_anchor_local_mode": cfg.model.logo_anchor_local_mode,
        "logo_looped_local_mode": cfg.model.logo_looped_local_mode,
        "logo_local_chunk_size": cfg.model.logo_local_chunk_size,
        "logo_global_chunk_size": cfg.model.logo_global_chunk_size,
        "logo_reinject_chunk_size": cfg.model.logo_reinject_chunk_size,
        "logo_n_state": cfg.model.logo_n_state,
        "logo_dt_min": cfg.model.logo_dt_min,
        "logo_dt_max": cfg.model.logo_dt_max,
        "logo_gate": cfg.model.logo_gate,
        "logo_ctx_norm": cfg.model.logo_ctx_norm,
        "logo_hymba": cfg.model.logo_hymba,
        "logo_local_recurrent": cfg.model.logo_local_recurrent,
        "logo_global_recurrent": cfg.model.logo_global_recurrent,
        "n_rounds": cfg.model.n_rounds,
        "re_inject": cfg.model.re_inject,
    }

    model = _build_composition(cfg, **model_kwargs)
    sd = raw["model_state"]
    missing, unexpected = model.load_state_dict(sd, strict=False)

    if missing:
        print(f"WARNING: {len(missing)} missing keys in state dict")
    if unexpected:
        print(f"WARNING: {len(unexpected)} unexpected keys in state dict")

    model = model.to(device)

    # Run inspection sections
    inspect_metadata(raw)
    inspect_config(raw)
    inspect_alignment(raw, model)
    inspect_architecture(model)
    inspect_forward(model, args.seq_len, device)

    if args.grad_check or args.all:
        inspect_backward(model, args.seq_len, device)

    if args.generate or args.all:
        inspect_generate(model, args.prompt, args.max_tokens, device, args.tokenizer_type)

    if args.weights or args.all:
        inspect_weights(model)

    print(f"\n{'=' * 60}")
    print(f"  Inspection complete.")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
