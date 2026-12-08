#!/usr/bin/env python3
"""Trace gradient flow through CompositionModel to find where signal dies.

This script builds a CompositionModel (optionally loads a checkpoint),
runs a forward + backward pass, and prints per-layer, per-component
gradient statistics. It isolates each gradient path to find the exact
bottleneck.

Usage:
    # Fresh model, logo=True, logo_local_mode=ssd:
    python scripts/trace_gradient_flow.py --logo --logo-local-mode ssd

    # Load a checkpoint and trace:
    python scripts/trace_gradient_flow.py --checkpoint checkpoints/final_composition__d256__5l256__lr0p01__uni__131072__20261207_1908.pt

    # Compare re-inject modes:
    python scripts/trace_gradient_flow.py --re-inject-mode mean  # pooled (default)
    python scripts/trace_gradient_flow.py --re-inject-mode direct  # x + alpha*e
    python scripts/trace_gradient_flow.py --re-inject-mode off

    # Ablate components:
    python scripts/trace_gradient_flow.py --no-mlp      # skip MLP, test mixer-only
    python scripts/trace_gradient_flow.py --no-attn     # skip attention, test MLP-only
    python scripts/trace_gradient_flow.py --no-reinject # disable reinject

    # Sweep scaling exponents:
    python scripts/trace_gradient_flow.py --p 0.0125
    python scripts/trace_gradient_flow.py --p 0.15
    python scripts/trace_gradient_flow.py --p 0.5
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

# Add tinylab to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


# ── Helpers ──────────────────────────────────────────────────────────────

def hook_factory(name: str, grads: dict):
    """Register a forward hook that stores intermediate activations."""
    def hook(module, inp, out):
        if isinstance(out, torch.Tensor):
            grads[name] = out.clone().detach()
        elif isinstance(out, tuple):
            grads[name] = out[0].clone().detach()
    return hook


def register_hooks(model: CompositionModel, grads: dict):
    """Register forward hooks on every interesting submodule."""
    # Embedding: wrap in a no-op module to hook into it
    class EmbHook(nn.Module):
        def __init__(self, name):
            super().__init__()
            self.name = name
        def forward(self, x):
            return x
    emb_hook = EmbHook("emb_out")
    model.register_module("_emb_hook", emb_hook)
    # We hook the embedding lookup result instead: hook the body method
    # Actually, let's hook the first linear-like operation: layer0.n1

    # Layer 0
    model.layer0.n1.register_forward_hook(hook_factory("layer0.n1_out", grads))
    model.layer0.mixer.register_forward_hook(hook_factory("layer0.mixer_out", grads))
    if hasattr(model.layer0, "g") and model.layer0.g is not None:
        model.layer0.g.register_forward_hook(hook_factory("layer0.mlp_out", grads))

    # Looped blocks
    for i, block in enumerate(model.looped_blocks):
        prefix = f"block{i}"
        block.n1.register_forward_hook(hook_factory(f"{prefix}.n1_out", grads))
        block.mixer.register_forward_hook(hook_factory(f"{prefix}.mixer_out", grads))
        if hasattr(block, "g") and block.g is not None:
            block.g.register_forward_hook(hook_factory(f"{prefix}.mlp_out", grads))
        elif block.mlp is not None:
            block.mlp.register_forward_hook(hook_factory(f"{prefix}.mlp_out", grads))
        elif block.moe is not None:
            block.moe.register_forward_hook(hook_factory(f"{prefix}.moe_out", grads))

    # Reinjection
    if model.re_inject:
        model.reinject_proj.register_forward_hook(hook_factory("reinject_proj_out", grads))

    # Final norm
    model.nf.register_forward_hook(hook_factory("nf_out", grads))


def print_section(title: str):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")


def stats(name: torch.Tensor | None, label: str = ""):
    """Print mean, std, min, max for a tensor. Returns mean grad if tensor has grad."""
    if name is None or name.numel() == 0:
        print(f"  {label:40s} NONE")
        return None
    mean = float(name.mean())
    std = float(name.std()) if name.numel() > 1 else 0.0
    mn = float(name.min())
    mx = float(name.max())
    return mean, std, mn, mx


def grad_stats(param: nn.Parameter, label: str = ""):
    """Print gradient statistics for a single parameter."""
    if param.grad is None:
        print(f"  {label:50s} GRAD=None")
        return None
    g = param.grad.detach()
    mean, std, mn, mx = stats(g, "")
    dead = int((g.abs() < 1e-12).sum())
    total = g.numel()
    pct = 100.0 * dead / total if total > 0 else 0
    status = "DEAD" if pct > 90 else "WEAK" if pct > 50 else "OK"
    print(f"  {label:50s} mean={mean:10.6e}  std={std:10.6e}  dead={dead}/{total} ({pct:5.1f}%) [{status}]")
    return mean, std, dead, total, pct


# ── Main ─────────────────────────────────────────────────────────────────

def build_model(c: ModelConfig, **kwargs) -> CompositionModel:
    """Build a CompositionModel with the given config and overrides."""
    return CompositionModel(
        c=c,
        n_rounds=kwargs.get("n_rounds", 2),
        re_inject=kwargs.get("re_inject", True),
        logo=kwargs.get("logo", False),
        logo_local_mode=kwargs.get("logo_local_mode", "ssd"),
    )


def trace_fresh_model(args):
    """Trace gradient flow in a freshly initialized model."""
    print_section("FRESH MODEL GRADIENT TRACE")

    c = ModelConfig(
        d_model=256,
        d_ff=128 * 4,
        n_layers=5,
        vocab_size=256,
        q_heads=4,
        d_head=32,
        kv_heads=2,
        window=256,
        rms_eps=1e-5,
        logo=args.logo,
        logo_local_mode=args.logo_local_mode,
        mamba3_mimo_rank=args.mamba3_mimo_rank,
        mamba3_bc_norm=args.mamba3_bc_norm,
    )

    model = build_model(
        c,
        n_rounds=args.n_rounds,
        re_inject=args.reinject,
        logo=args.logo,
        logo_local_mode=args.logo_local_mode,
        mamba3_mimo_rank=args.mamba3_mimo_rank,
        mamba3_bc_norm=args.mamba3_bc_norm,
    )

    device = torch.device("cpu")
    model = model.to(device)
    model.train()

    # Create dummy batch
    B, T = 2, 64
    idx = torch.randint(0, c.vocab_size, (B, T), device=device)
    tgt = torch.randint(0, c.vocab_size, (B, T), device=device)
    mask = torch.tril(torch.ones(T, T, dtype=torch.bool, device=device))

    # Register hooks
    grads = {}
    register_hooks(model, grads)

    # Forward
    loss = model.full_loss(idx, tgt, mask)
    print(f"\n  Loss: {loss.item():.6f}")

    # Backward
    loss.backward()

    # ── Report 1: Activation statistics ──
    print_section("1. ACTIVATION STATISTICS (forward pass)")
    for name in ["layer0.n1_out", "layer0.mixer_out", "layer0.mlp_out",
                  "nf_out"]:
        if name in grads:
            mean, std, mn, mx = stats(grads[name], name)
            print(f"  {name:40s} mean={mean:10.6e}  std={std:10.6e}  min={mn:10.6e}  max={mx:10.6e}")

    # Per-block activations
    for i in range(model.n_looped):
        for phase in ["n1_out", "mixer_out", "mlp_out"]:
            key = f"block{i}.{phase}"
            if key in grads:
                mean, std, mn, mx = stats(grads[key], key)
                print(f"  {key:40s} mean={mean:10.6e}  std={std:10.6e}  min={mn:10.6e}  max={mx:10.6e}")

    # ── Report 2: Gradient flow per parameter group ──
    print_section("2. GRADIENT FLOW PER PARAMETER GROUP")
    print("\n  --- Embedding ---")
    grad_stats(model._emb, "emb.weight")

    print("\n  --- Layer 0 ---")
    for name, param in model.layer0.named_parameters():
        grad_stats(param, f"layer0.{name}")

    print("\n  --- Looped Blocks ---")
    for i, block in enumerate(model.looped_blocks):
        print(f"\n  Block {i}:")
        for name, param in block.named_parameters():
            grad_stats(param, f"  block{i}.{name}")

    print("\n  --- Reinjection ---")
    if model.re_inject:
        grad_stats(model.reinject_proj.weight, "reinject_proj.weight")
        grad_stats(model.reinject_gate, "reinject_gate")

    print("\n  --- Final Norm ---")
    grad_stats(model.nf.weight, "nf.weight")

    # ── Report 3: Dead gradient summary ──
    print_section("3. DEAD GRADIENT SUMMARY")
    total_params = 0
    total_dead = 0
    for name, param in model.named_parameters():
        if param.grad is not None:
            g = param.grad.detach()
            dead = int((g.abs() < 1e-12).sum())
            total = g.numel()
            total_params += total
            total_dead += dead

    pct = 100.0 * total_dead / total_params if total_params > 0 else 0
    print(f"  Total parameters: {total_params:,}")
    print(f"  Dead parameters (< 1e-12): {total_dead:,} ({pct:.1f}%)")
    print(f"  Status: {'HEALTHY' if pct < 10 else 'WARNING' if pct < 50 else 'CRITICAL'}")

    # ── Report 4: Skip vs branch analysis ──
    print_section("4. SKIP vs BRANCH ANALYSIS")
    print(f"\n  Model config:")
    print(f"    n_looped = {model.n_looped}")
    print(f"    n_rounds = {model.n_rounds}")
    print(f"    N (unrolled depth) = {model.N}")
    print(f"    alpha (skip scaling) = {model.alpha:.6f}")
    print(f"    re_inject = {model.re_inject}")

    if model.re_inject:
        gate_val = torch.sigmoid(model.reinject_gate).item()
        print(f"    reinject_gate (sigmoid) = {gate_val:.6f}")
        print(f"    reinject_proj.weight std = {model.reinject_proj.weight.data.std():.6f}")

    # ── Report 5: Per-round gradient check ──
    print_section("5. PER-ROUND ACTIVATION EVOLUTION")
    print("  Tracking how activations evolve across rounds:")
    for round_i in range(model.n_rounds):
        for i in range(model.n_looped):
            key = f"block{i}.mixer_out"
            if key in grads:
                g = grads[key]
                nan = int(torch.isnan(g).sum())
                inf = int(torch.isinf(g).sum())
                mean, std, mn, mx = stats(g, "")
                suffix = f"  NaN={nan} Inf={inf}" if nan > 0 or inf > 0 else ""
                print(f"    Round {round_i}, Block {i}: mean={mean:10.6e}  std={std:10.6e}{suffix}")

    return model


def trace_checkpoint(args):
    """Load a checkpoint and trace gradient flow."""
    print_section("CHECKPOINT GRADIENT TRACE")

    ckpt_path = Path(args.checkpoint)
    if not ckpt_path.exists():
        print(f"ERROR: checkpoint not found: {ckpt_path}")
        sys.exit(1)

    state = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    ckpt_config = state.get("config", {})
    model_cfg_dict = ckpt_config.get("model", ckpt_config)

    print(f"\n  Checkpoint: {ckpt_path.name}")
    print(f"  Tokens seen: {ckpt_config.get('tokens_seen', 'N/A')}")
    print(f"  Step: {ckpt_config.get('step', 'N/A')}")

    # Print key config values
    print(f"\n  Key config values:")
    for key in ["d_model", "d_ff", "n_layers", "vocab_size", "q_heads", "d_head",
                "kv_heads", "window", "n_rounds", "logo", "logo_local_mode",
                "mamba3_mimo_rank", "mamba3_bc_norm", "re_inject"]:
        val = model_cfg_dict.get(key, "NOT SET")
        print(f"    {key:25s} = {val}")

    # Build config from checkpoint values (ModelConfig is frozen, so set all at once)
    cfg_kwargs = {k: v for k, v in model_cfg_dict.items() if hasattr(ModelConfig(), k)}
    # Override with command-line args if provided
    if args.logo is not None:
        cfg_kwargs["logo"] = args.logo
    if args.logo_local_mode:
        cfg_kwargs["logo_local_mode"] = args.logo_local_mode
    c = ModelConfig(**cfg_kwargs)

    model = build_model(
        c,
        n_rounds=model_cfg_dict.get("n_rounds", 2),
        re_inject=model_cfg_dict.get("re_inject", True),
        logo=c.logo,
        logo_local_mode=c.logo_local_mode,
        mamba3_mimo_rank=model_cfg_dict.get("mamba3_mimo_rank", 1),
        mamba3_bc_norm=model_cfg_dict.get("mamba3_bc_norm", False),
    )

    device = torch.device("cpu")
    model = model.to(device)
    model.train()

    # Load state dict (check model_state first, then model_state_dict, then state_dict)
    sd = state.get("model_state", state.get("model_state_dict", state.get("state_dict", {})))
    result = model.load_state_dict(sd, strict=False)
    print(f"\n  Load result:")
    print(f"    Missing keys: {len(result.missing_keys)}")
    if result.missing_keys:
        for k in result.missing_keys[:10]:
            print(f"      - {k}")
        if len(result.missing_keys) > 10:
            print(f"      ... and {len(result.missing_keys) - 10} more")
    print(f"    Unexpected keys: {len(result.unexpected_keys)}")
    if result.unexpected_keys:
        for k in result.unexpected_keys[:10]:
            print(f"      - {k}")
        if len(result.unexpected_keys) > 10:
            print(f"      ... and {len(result.unexpected_keys) - 10} more")

    # Create dummy batch
    B, T = 2, 64
    idx = torch.randint(0, c.vocab_size, (B, T), device=device)
    tgt = torch.randint(0, c.vocab_size, (B, T), device=device)
    mask = torch.tril(torch.ones(T, T, dtype=torch.bool, device=device))

    # Register hooks
    grads = {}
    register_hooks(model, grads)

    # Forward with error catching
    try:
        loss = model.full_loss(idx, tgt, mask)
        print(f"\n  Loss: {loss.item():.6f}")
    except Exception as e:
        print(f"\n  ERROR during forward: {e}")
        print("  Trying with no_grad to check for numerical issues...")
        with torch.no_grad():
            try:
                h = model.body(idx, mask)
                print(f"  Body output: mean={h.mean():.6e} std={h.std():.6e}")
                logits = model.tied_logits(h[:, -1, :])
                print(f"  Logits: mean={logits.mean():.6e} std={logits.std():.6e}")
                loss = torch.nn.functional.cross_entropy(logits, tgt[:, -1])
                print(f"  Loss (no_grad): {loss.item():.6f}")
            except Exception as e2:
                print(f"  Also failed in no_grad: {e2}")
        return

    # Check for NaN/Inf
    if torch.isnan(loss) or torch.isinf(loss):
        print_section("NUMERICAL ISSUES DETECTED")
        for name in ["emb_out", "layer0.n1_out", "layer0.mixer_out", "layer0.mlp_out",
                      "nf_out"]:
            if name in grads:
                g = grads[name]
                nan = int(torch.isnan(g).sum())
                inf = int(torch.isinf(g).sum())
                print(f"  {name:40s} NaN={nan:,}  Inf={inf:,}  mean={g.mean():.6e}")
        for i in range(model.n_looped):
            for phase in ["n1_out", "mixer_out", "mlp_out"]:
                key = f"block{i}.{phase}"
                if key in grads:
                    g = grads[key]
                    nan = int(torch.isnan(g).sum())
                    inf = int(torch.isinf(g).sum())
                    print(f"  {key:40s} NaN={nan:,}  Inf={inf:,}  mean={g.mean():.6e}")

    # Backward
    try:
        loss.backward()
    except Exception as e:
        print(f"\n  ERROR during backward: {e}")
        return

    # ── Report 1: Activation statistics ──
    print_section("1. ACTIVATION STATISTICS (forward pass)")
    for name in ["layer0.n1_out", "layer0.mixer_out", "layer0.mlp_out",
                  "nf_out"]:
        if name in grads:
            g = grads[name]
            nan = int(torch.isnan(g).sum())
            inf = int(torch.isinf(g).sum())
            mean, std, mn, mx = stats(g, "")
            suffix = f"  NaN={nan} Inf={inf}" if nan > 0 or inf > 0 else ""
            print(f"  {name:40s} mean={mean:10.6e}  std={std:10.6e}  min={mn:10.6e}  max={mx:10.6e}{suffix}")

    # Per-block activations
    for i in range(model.n_looped):
        for phase in ["n1_out", "mixer_out", "mlp_out"]:
            key = f"block{i}.{phase}"
            if key in grads:
                g = grads[key]
                nan = int(torch.isnan(g).sum())
                inf = int(torch.isinf(g).sum())
                mean, std, mn, mx = stats(g, "")
                suffix = f"  NaN={nan} Inf={inf}" if nan > 0 or inf > 0 else ""
                print(f"  {key:40s} mean={mean:10.6e}  std={std:10.6e}  min={mn:10.6e}  max={mx:10.6e}{suffix}")

    # ── Report 2: Gradient flow per parameter group ──
    print_section("2. GRADIENT FLOW PER PARAMETER GROUP")
    print("\n  --- Embedding ---")
    grad_stats(model._emb, "emb.weight")

    print("\n  --- Layer 0 ---")
    for name, param in model.layer0.named_parameters():
        grad_stats(param, f"layer0.{name}")

    print("\n  --- Looped Blocks ---")
    for i, block in enumerate(model.looped_blocks):
        print(f"\n  Block {i}:")
        for name, param in block.named_parameters():
            grad_stats(param, f"  block{i}.{name}")

    print("\n  --- Reinjection ---")
    if model.re_inject:
        grad_stats(model.reinject_proj.weight, "reinject_proj.weight")
        grad_stats(model.reinject_gate, "reinject_gate")

    print("\n  --- Final Norm ---")
    grad_stats(model.nf.weight, "nf.weight")

    # ── Report 3: Dead gradient summary ──
    print_section("3. DEAD GRADIENT SUMMARY")
    total_params = 0
    total_dead = 0
    for name, param in model.named_parameters():
        if param.grad is not None:
            g = param.grad.detach()
            dead = int((g.abs() < 1e-12).sum())
            total = g.numel()
            total_params += total
            total_dead += dead

    pct = 100.0 * total_dead / total_params if total_params > 0 else 0
    print(f"  Total parameters: {total_params:,}")
    print(f"  Dead parameters (< 1e-12): {total_dead:,} ({pct:.1f}%)")
    print(f"  Status: {'HEALTHY' if pct < 10 else 'WARNING' if pct < 50 else 'CRITICAL'}")

    # ── Report 4: Skip vs branch analysis ──
    print_section("4. SKIP vs BRANCH ANALYSIS")
    print(f"\n  Model config:")
    print(f"    n_looped = {model.n_looped}")
    print(f"    n_rounds = {model.n_rounds}")
    print(f"    N (unrolled depth) = {model.N}")
    print(f"    alpha (skip scaling) = {model.alpha:.6f}")
    print(f"    re_inject = {model.re_inject}")

    if model.re_inject:
        gate_val = torch.sigmoid(model.reinject_gate).item()
        print(f"    reinject_gate (sigmoid) = {gate_val:.6f}")
        print(f"    reinject_proj.weight std = {model.reinject_proj.weight.data.std():.6f}")

    return model


def sweep_scaling(args):
    """Sweep scaling exponents to find the optimal p value."""
    print_section("SCALING EXPONENT SWEEP")
    print("  Testing different p values for alpha = (2N)^p")
    print("  This isolates the scaling effect from other factors.\n")

    results = []
    for p in args.p_values:
        c = ModelConfig(
            d_model=256,
            d_ff=128 * 4,
            n_layers=5,
            vocab_size=256,
            q_heads=4,
            d_head=32,
            kv_heads=2,
            window=256,
            rms_eps=1e-5,
            logo=args.logo,
            logo_local_mode=args.logo_local_mode,
        )

        model = build_model(
            c,
            n_rounds=args.n_rounds,
            re_inject=args.reinject,
            logo=args.logo,
            logo_local_mode=args.logo_local_mode,
        )

        device = torch.device("cpu")
        model = model.to(device)
        model.train()

        # Override alpha
        model.alpha = (2 * model.N) ** p

        B, T = 2, 64
        idx = torch.randint(0, c.vocab_size, (B, T), device=device)
        tgt = torch.randint(0, c.vocab_size, (B, T), device=device)
        mask = torch.tril(torch.ones(T, T, dtype=torch.bool, device=device))

        loss = model.full_loss(idx, tgt, mask)
        loss.backward()

        # Count dead gradients
        total_dead = 0
        total_params = 0
        min_grad_std = float("inf")
        for name, param in model.named_parameters():
            if param.grad is not None:
                g = param.grad.detach()
                dead = int((g.abs() < 1e-12).sum())
                total = g.numel()
                total_params += total
                total_dead += dead
                if g.std() > 0 and g.std() < min_grad_std:
                    min_grad_std = g.std().item()

        pct_dead = 100.0 * total_dead / total_params if total_params > 0 else 0
        alpha = model.alpha
        results.append({
            "p": p,
            "alpha": alpha,
            "loss": loss.item(),
            "dead_pct": pct_dead,
            "min_grad_std": min_grad_std,
        })
        print(f"  p={p:8.4f}  alpha={alpha:8.4f}  loss={loss.item():8.4f}  dead={pct_dead:5.1f}%  min_std={min_grad_std:.6e}")

    print(f"\n  Best p: {min(results, key=lambda r: r['dead_pct'])['p']:.4f} "
          f"(lowest dead gradient %)")

    # Save results as JSON
    out_path = Path(args.output) if args.output else Path(__file__).parent / "scaling_sweep.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Results saved to: {out_path}")

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Trace gradient flow in CompositionModel"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # fresh
    p_fresh = sub.add_parser("fresh", help="Trace a fresh model")
    p_fresh.add_argument("--logo", action="store_true", help="Use LoGoAttention")
    p_fresh.add_argument("--logo-local-mode", default="ssd", choices=["swa", "ssd"],
                         help="Local branch mode")
    p_fresh.add_argument("--n-rounds", type=int, default=2, help="Number of rounds")
    p_fresh.add_argument("--reinject", action="store_true", default=True, help="Enable reinject")
    p_fresh.add_argument("--mamba3-mimo-rank", type=int, default=1, help="Mamba3 MIMO rank")
    p_fresh.add_argument("--mamba3-bc-norm", action="store_true", help="Enable BC norm")

    # checkpoint
    p_ckpt = sub.add_parser("checkpoint", help="Trace a checkpoint")
    p_ckpt.add_argument("checkpoint", help="Path to checkpoint file")
    p_ckpt.add_argument("--logo", action="store_true", default=None, help="Override logo flag")
    p_ckpt.add_argument("--logo-local-mode", default=None, choices=["swa", "ssd"],
                        help="Override local mode")

    # sweep
    p_sweep = sub.add_parser("sweep", help="Sweep scaling exponents")
    p_sweep.add_argument("--p-values", nargs="+", type=float, default=[0.0125, 0.05, 0.1, 0.15, 0.25, 0.5],
                         help="p values to test")
    p_sweep.add_argument("--logo", action="store_true", help="Use LoGoAttention")
    p_sweep.add_argument("--logo-local-mode", default="ssd", choices=["swa", "ssd"])
    p_sweep.add_argument("--n-rounds", type=int, default=2, help="Number of rounds")
    p_sweep.add_argument("--reinject", action="store_true", default=True)
    p_sweep.add_argument("--output", help="Output JSON path")

    args = parser.parse_args()

    if args.command == "fresh":
        trace_fresh_model(args)
    elif args.command == "checkpoint":
        trace_checkpoint(args)
    elif args.command == "sweep":
        sweep_scaling(args)


if __name__ == "__main__":
    main()
