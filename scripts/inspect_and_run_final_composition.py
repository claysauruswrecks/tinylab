#!/usr/bin/env python3
"""Inspect final_composition checkpoint + run inference with the harness.

Checks:
1. Checkpoint structure (keys, state dict, config)
2. Gradient flow: verify all params have .grad (or would have with a forward+backward)
3. NaN/Inf detection in weights and biases
4. Model build + forward pass sanity
5. Inference: greedy + sampled generation with questions
"""
import argparse
import os
import sys
import math
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")

import torch

# Add tinylab to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from tinylab.config import Config
from tinylab.train import build_model
from tinylab.infer import generate, build_prompt, decode_generation, ids_to_text_unicode


DEFAULT_CKPT_DIR = Path(__file__).parent.parent / "checkpoints"


def resolve_ckpt_path(path_arg: str | None) -> Path:
    """Resolve checkpoint path from env var, CLI flag, or latest file in checkpoints/."""
    # 1. CLI flag takes priority
    if path_arg:
        p = Path(path_arg)
        if p.exists():
            return p
        raise FileNotFoundError(f"Checkpoint not found: {p}")

    # 2. ENV var
    env = os.environ.get("INSPECT_CKPT")
    if env:
        p = Path(env)
        if p.exists():
            return p
        raise FileNotFoundError(f"Checkpoint from INSPECT_CKPT not found: {p}")

    # 3. Latest file in checkpoints/ (try final_ first, then ckpt_)
    ckpts = sorted(DEFAULT_CKPT_DIR.glob("final_composition_*.pt"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not ckpts:
        ckpts = sorted(DEFAULT_CKPT_DIR.glob("ckpt_composition_*.pt"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not ckpts:
        raise FileNotFoundError(f"No final_composition_*.pt or ckpt_composition_*.pt found in {DEFAULT_CKPT_DIR}")


def section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def inspect_checkpoint(ckpt_path):
    """Inspect checkpoint file structure."""
    section("CHECKPOINT INSPECTION")
    print(f"Path: {ckpt_path}")
    print(f"Size: {ckpt_path.stat().st_size / 1e6:.1f} MB")

    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    print(f"\nTop-level keys: {list(ckpt.keys())}")

    # Extract state dict
    sd = ckpt.get("model_state", ckpt.get("state_dict", ckpt))
    print(f"\nState dict keys: {len(sd)} tensors")

    # Config
    if "config" in ckpt:
        c = ckpt["config"]
        section("CONFIG")
        for section_name in ["model", "train", "optim", "data", "pipeline"]:
            if hasattr(c, section_name):
                obj = getattr(c, section_name)
                print(f"\n--- {section_name.upper()} ---")
                for k in sorted(dir(obj)):
                    if not k.startswith("_"):
                        v = getattr(obj, k)
                        if not callable(v):
                            print(f"  {k}: {v}")

    # Training state
    if "training_state" in ckpt:
        ts = ckpt["training_state"]
        section("TRAINING STATE")
        for k, v in ts.items():
            print(f"  {k}: {v}")

    return ckpt, sd


def inspect_weights(sd):
    """Check for NaN/Inf in weights and analyze gradient-relevant tensors."""
    section("WEIGHT INSPECTION (NaN/Inf/Grad Flow)")

    issues = []
    total_params = 0
    total_grad_params = 0

    for name, val in sorted(sd.items()):
        if not isinstance(val, torch.Tensor):
            continue

        total_params += 1
        has_nan = torch.isnan(val).any().item()
        has_inf = torch.isinf(val).any().item()

        # Track tensors that should have gradients
        is_param_like = any(k in name for k in [
            "weight", "bias", "emb", "_emb", "alpha", "reinject",
            "logit_bias", "embeddings"
        ])

        if is_param_like:
            # Check magnitude statistics
            abs_val = val.abs()
            mean_val = abs_val.mean().item()
            std_val = val.std().item()
            max_val = abs_val.max().item()
            min_val = val.min().item()
            numel = val.numel()

            # Check for collapsed weights (all zeros or near-zero)
            near_zero = (abs_val < 1e-7).sum().item()
            zero_pct = near_zero / numel * 100

            if has_nan:
                issues.append(f"  ** NaN in {name} **")
            if has_inf:
                issues.append(f"  ** Inf in {name} **")
            if zero_pct > 99:
                issues.append(f"  ** Near-zero ({zero_pct:.1f}%) in {name} **")

            # Print first few param-like tensors for sampling
            if "emb" in name or "reinject" in name or "logit_bias" in name:
                print(f"  {name}: shape={list(val.shape)}, mean={mean_val:.4f}, std={std_val:.4f}, "
                      f"min={min_val:.4f}, max={max_val:.4f}, zero%={zero_pct:.1f}")

    if issues:
        print("\n  ISSUES FOUND:")
        for i in issues:
            print(i)
    else:
        print(f"\n  No NaN/Inf/near-zero issues found across {total_params} tensors.")

    return total_params


def build_and_load(sd, ckpt_path):
    """Build model from checkpoint config and load weights."""
    section("MODEL BUILD + LOAD")

    # Build config from checkpoint
    config = Config()
    raw = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    state_dict = raw.get("model_state", raw)
    ckpt_config = state_dict.get("config", {}) if isinstance(state_dict, dict) else {}
    if not ckpt_config:
        ckpt_config = raw.get("config", {})
    ckpt_model = ckpt_config.get("model", {})
    ckpt_data = ckpt_config.get("data", {})

    # Apply checkpoint model config
    for key in [
        "d_model", "n_layers", "d_ff", "window", "act", "readout",
        "vocab_size", "layer_types", "logit_bias",
        "logo", "logo_pool_ratio", "logo_window",
        "logo_local_mode", "logo_local_window", "logo_local_chunk_size",
        "logo_local_recurrent",
        "logo_global_window", "logo_global_chunk_size",
        "logo_global_recurrent",
        "logo_anchor_local_mode", "logo_looped_local_mode",
        "logo_n_state", "logo_dt_min", "logo_dt_max",
        "logo_reinject_chunk_size",
        "logo_gate", "logo_ctx_norm", "logo_hymba",
        "d_head", "q_heads", "kv_heads",
        "chunk_size", "n_rounds",
        "n_experts", "k_experts", "re_inject",
        "nope_layers", "nope_log_a",
        "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
        "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef", "mol_layers",
        "sample_softmax", "n_negatives", "gating_type", "spark_density",
        "adaptive_softmax", "chunks",
        "hapax", "hapax_window",
        "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
        "stochastic_act", "stochastic_sparsity", "venom_sparsity",
        "wasi_rank", "n_shared",
        "rms_eps", "rope_base", "rope_window",
        "mamba3_mimo_rank", "mamba3_trapezoidal", "mamba3_bc_norm",
    ]:
        if key in ckpt_model:
            val = ckpt_model[key]
            if key == "mol_layers" and isinstance(val, list):
                val = tuple(val)
            object.__setattr__(config.model, key, val)

    if "sequence_length" in ckpt_data:
        object.__setattr__(config.data, "sequence_length", ckpt_data["sequence_length"])

    # Build model
    build_kwargs = {}
    for _k in (
        "chunk_size", "adaptive_softmax", "chunks",
        "logo_local_mode", "logo_local_window", "logo_local_chunk_size",
        "logo_local_recurrent", "logo_global_window", "logo_global_chunk_size",
        "logo_global_recurrent", "n_rounds", "re_inject", "nope_layers",
        "sample_softmax", "n_negatives", "gating_type", "spark_density",
        "hapax", "hapax_window", "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
        "stochastic_act", "stochastic_sparsity", "venom_sparsity", "wasi_rank", "n_shared",
        "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
        "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef",
        "logo", "logo_pool_ratio", "logo_window",
        "mamba3_mimo_rank", "mamba3_trapezoidal", "mamba3_bc_norm",
        # LoGo DeepLoop / Compositional fields
        "logo_anchor_local_mode", "logo_looped_local_mode",
        "logo_n_state", "logo_dt_min", "logo_dt_max",
        "logo_reinject_chunk_size",
        "logo_gate", "logo_ctx_norm", "logo_hymba",
    ):
        _v = getattr(config.model, _k, None)
        if _v is not None:
            build_kwargs[_k] = _v

    model = build_model(config, "composition", **build_kwargs)
    sd_load = raw.get("model_state", raw)
    model.load_state_dict(sd_load, strict=False)
    model.eval()

    stored = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Model built: {stored:,} params, {trainable:,} trainable")

    # Print model structure summary
    print(f"\n  n_rounds: {model.n_rounds}")
    print(f"  n_blocks (total): {model.n_blocks}")
    print(f"  n_looped: {model.n_looped}")
    print(f"  N (unrolled depth): {model.N}")
    print(f"  alpha (DeepLoop): {model.alpha:.4f}")
    print(f"  alpha_reinject: {getattr(model, 'alpha_reinject', None)}")
    print(f"  reinject_proj: {getattr(model, 'reinject_proj', None)}")
    print(f"  reinject_gate: {getattr(model, 'reinject_gate', None)}")
    print(f"  re_inject: {model.re_inject}")
    print(f"  mol_enabled: {model.mol_enabled}")
    print(f"  logo: {model.blocks[0]._logo if hasattr(model.blocks[0], '_logo') else 'N/A'}")
    print(f"  vocab_size: {config.model.vocab_size}")
    print(f"  d_model: {config.model.d_model}")
    print(f"  d_ff: {config.model.d_ff}")

    return model


def check_gradient_flow(model):
    """Run a forward+backward step to verify gradients flow through all layers."""
    section("GRADIENT FLOW CHECK")

    # Create dummy input
    B, T = 1, 64
    vocab_size = model.c.vocab_size
    idx = torch.randint(0, vocab_size, (B, T), device="cpu")
    mask = torch.ones(B, T, dtype=torch.bool)

    # Forward + backward
    model.train()
    logits = model(idx, mask)  # [B, vocab]
    loss = torch.nn.functional.cross_entropy(logits, idx[:, -1])
    loss.backward()

    model.eval()

    # Check gradients
    no_grad = []
    zero_grad = []
    good_grad = []
    nan_grad = []

    for name, p in model.named_parameters():
        if p.grad is None:
            no_grad.append(name)
        elif torch.isnan(p.grad).any():
            nan_grad.append(name)
        elif p.grad.abs().mean() < 1e-9:
            zero_grad.append(name)
        else:
            good_grad.append(name)

    print(f"  Total params: {len(list(model.named_parameters()))}")
    print(f"  Good gradients: {len(good_grad)}")
    print(f"  Zero gradients: {len(zero_grad)}")
    print(f"  No gradients: {len(no_grad)}")
    print(f"  NaN gradients: {len(nan_grad)}")

    if no_grad:
        print("\n  Params with NO gradient:")
        for n in no_grad[:10]:
            print(f"    {n}")

    if zero_grad:
        print("\n  Params with NEAR-ZERO gradient:")
        for n in zero_grad[:10]:
            print(f"    {n}")

    if nan_grad:
        print("\n  ** Params with NaN gradient: **")
        for n in nan_grad:
            print(f"    {n}")

    # Show gradient distribution per block with per-parameter detail
    print("\n  Gradient stats per block:")
    for i, blk in enumerate(model.blocks):
        block_grads = []
        per_param = []
        for name, p in blk.named_parameters():
            if p.grad is not None and p.grad.abs().mean() > 0:
                g = p.grad.abs().mean().item()
                block_grads.append(g)
                per_param.append((name.split('.')[-1], g))
        if block_grads:
            mean_g = sum(block_grads)/len(block_grads)
            max_g = max(block_grads)
            min_g = min(block_grads)
            print(f"    Block {i}: mean_grad={mean_g:.2e}, min_grad={min_g:.2e}, max_grad={max_g:.2e}, n_params={len(block_grads)}")
            # Show per-parameter breakdown for looped blocks
            if i >= 1:  # only for looped blocks
                for pname, g in sorted(per_param, key=lambda x: -x[1]):
                    marker = "  <-- LOOPED" if i >= 1 else ""
                    print(f"      {pname}: {g:.2e}{marker}")
        else:
            print(f"    Block {i}: NO GRADIENTS")

    return no_grad, zero_grad, nan_grad


def run_inference(model, tokenizer, tokenizer_type):
    """Run inference with various questions."""
    section("INFERENCE — GREEDY (temp=0.0)")

    questions = [
        "What is 2 + 2?",
        "List the first five prime numbers.",
        "What is the capital of France?",
        "Explain quantum computing in one sentence.",
        "Write a haiku about silicon.",
    ]

    strategies = [
        ("No penalties", {}),
        ("LZ penalty", dict(lz_penalty_enabled=True, lz_alpha=0.15, lz_window=512, lz_buffer=32)),
        ("DRY-C penalty", dict(dry_c_enabled=True, dry_c_lambda=2.0, dry_c_base=2.0)),
        ("LZ + DRY-C", dict(lz_penalty_enabled=True, lz_alpha=0.15, lz_window=512, lz_buffer=32,
                            dry_c_enabled=True, dry_c_lambda=2.0, dry_c_base=2.0)),
    ]

    for q in questions:
        print(f"\n{'─'*60}")
        print(f"  Q: {q}")
        for name, kwargs in strategies:
            prompt_ids = build_prompt(q, tokenizer_type, tokenizer)
            generated, tok_s = generate(
                model, prompt_ids, tokenizer, tokenizer_type,
                max_new_tokens=640, temperature=0.0,
                **kwargs,
            )
            input_len = prompt_ids.shape[1]
            text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
            print(f"\n  [{name}] ({tok_s:.1f} tok/s)")
            print(f"  A: {text}")


def run_sampled_inference(model, tokenizer, tokenizer_type):
    """Run inference with temperature sampling."""
    section("INFERENCE — SAMPLED (temp=0.7, top_p=0.95)")

    questions = [
        "What is 2 + 2?",
        "What is the meaning of life?",
        "Write a short poem about numbers.",
    ]

    strategies = [
        ("No penalties", {}),
        ("LZ penalty", dict(lz_penalty_enabled=True, lz_alpha=0.15, lz_window=512, lz_buffer=32)),
        ("DRY-C penalty", dict(dry_c_enabled=True, dry_c_lambda=2.0, dry_c_base=2.0)),
        ("LZ + DRY-C", dict(lz_penalty_enabled=True, lz_alpha=0.15, lz_window=512, lz_buffer=32,
                            dry_c_enabled=True, dry_c_lambda=2.0, dry_c_base=2.0)),
    ]

    for q in questions:
        print(f"\n{'─'*60}")
        print(f"  Q: {q}")
        for name, kwargs in strategies:
            prompt_ids = build_prompt(q, tokenizer_type, tokenizer)
            generated, tok_s = generate(
                model, prompt_ids, tokenizer, tokenizer_type,
                max_new_tokens=640, temperature=0.7, top_p=0.95,
                **kwargs,
            )
            input_len = prompt_ids.shape[1]
            text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
            print(f"\n  [{name}] ({tok_s:.1f} tok/s)")
            print(f"  A: {text}")

    section("INFERENCE — SAMPLED (temp=0.3, top_p=0.90)")

    questions = [
        "What is 2 + 2?",
        "What is the meaning of life?",
        "Write a short poem about numbers.",
    ]

    strategies = [
        ("No penalties", {}),
        ("LZ penalty", dict(lz_penalty_enabled=True, lz_alpha=0.15, lz_window=512, lz_buffer=32)),
        ("DRY-C penalty", dict(dry_c_enabled=True, dry_c_lambda=2.0, dry_c_base=2.0)),
        ("LZ + DRY-C", dict(lz_penalty_enabled=True, lz_alpha=0.15, lz_window=512, lz_buffer=32,
                            dry_c_enabled=True, dry_c_lambda=2.0, dry_c_base=2.0)),
    ]

    for q in questions:
        print(f"\n{'─'*60}")
        print(f"  Q: {q}")
        for name, kwargs in strategies:
            prompt_ids = build_prompt(q, tokenizer_type, tokenizer)
            generated, tok_s = generate(
                model, prompt_ids, tokenizer, tokenizer_type,
                max_new_tokens=640, temperature=0.3, top_p=0.90,
                **kwargs,
            )
            input_len = prompt_ids.shape[1]
            text = decode_generation(generated, tokenizer, tokenizer_type, input_len)
            print(f"\n  [{name}] ({tok_s:.1f} tok/s)")
            print(f"  A: {text}")


def _pad_to_window(seq: torch.Tensor, window: int) -> torch.Tensor:
    """Pad sequence length to a multiple of the SWA window."""
    T = seq.shape[1]
    if T % window == 0:
        return seq
    pad = window - (T % window)
    pad_token = torch.full((1, pad), 0, dtype=seq.dtype, device=seq.device)
    return torch.cat([seq, pad_token], dim=1)


def run_topk(model, tokenizer, tokenizer_type):
    """Show top-5 predictions for a prompt."""
    section("TOP-5 NEXT-TOKEN PREDICTIONS")

    prompt_text = "What is 2 + 2"
    prompt_ids = build_prompt(prompt_text, tokenizer_type, tokenizer)

    # Pad to satisfy SWA window constraint
    window = getattr(model.c, "window", 64)
    prompt_ids = _pad_to_window(prompt_ids, window)

    model.eval()
    with torch.no_grad():
        hidden = model.body(prompt_ids, None)
        logits = model.tied_logits(hidden)
        probs = torch.softmax(logits[:, -1, :], dim=-1)
        topk_vals, topk_ids = torch.topk(probs[0], k=5)

    print(f"\n  Prompt: '{prompt_text}'")
    print(f"  Top-5 predictions:")
    for i, (val, tid) in enumerate(zip(topk_vals, topk_ids)):
        char = chr(tid.item()) if 32 <= tid.item() < 127 else f"<{tid.item()}>"
        print(f"    {i+1}. [{tid.item():3d}] {char!r}  p={val.item():.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inspect and run inference on a CompositionModel checkpoint.")
    parser.add_argument("ckpt", nargs="?", default=None, help="Path to checkpoint file (overrides INSPECT_CKPT env var).")
    args = parser.parse_args()

    CKPT_PATH = resolve_ckpt_path(args.ckpt)
    print(f"Using checkpoint: {CKPT_PATH}")
    print()

    torch.set_grad_enabled(True)

    # 1. Inspect checkpoint
    ckpt, sd = inspect_checkpoint(CKPT_PATH)

    # 2. Inspect weights
    total_params = inspect_weights(sd)

    # 3. Build and load model
    model = build_and_load(sd, CKPT_PATH)

    # 4. Gradient flow check
    no_grad, zero_grad, nan_grad = check_gradient_flow(model)

    # 5. Run inference
    tokenizer, tokenizer_type = None, "unicode"
    run_inference(model, tokenizer, tokenizer_type)
    run_sampled_inference(model, tokenizer, tokenizer_type)

    # 6. Top-5 predictions
    run_topk(model, tokenizer, tokenizer_type)

    print("\n" + "="*60)
    print("  DONE")
    print("="*60)
