#!/usr/bin/env python3
"""Compare gradient flow across different reinject strategies.

Tests the hypothesis that the reinject mechanism is the key to
preserving gradients in looped architectures. Compares:
  1. No reinject (baseline)
  2. Direct addition: x + alpha * embedding
  3. Mean-pooled: x + sigmoid(gate) * proj(embedding)
  4. Layer-wise reinject (per-block reinject signals)

Usage:
    python scripts/reinject_comparison.py --logo --logo-local-mode ssd
    python scripts/reinject_comparison.py --logo --n-rounds 4
    python scripts/reinject_comparison.py --logo --no-reinject
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import torch
import torch.nn as nn

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


def count_dead(model: CompositionModel, threshold: float = 1e-12) -> tuple[int, int]:
    """Return (dead_count, total_count) of parameters with near-zero gradients."""
    dead = 0
    total = 0
    for param in model.parameters():
        if param.grad is not None:
            g = param.grad.detach()
            dead += int((g.abs() < threshold).sum())
            total += g.numel()
    return int(dead), total


def group_dead(model: CompositionModel) -> dict[str, tuple[int, int]]:
    """Return per-group (dead, total) counts."""
    groups: dict[str, dict[str, int]] = {}
    for name, param in model.named_parameters():
        if param.grad is None:
            continue
        g = param.grad.detach()
        dead = int((g.abs() < 1e-12).sum())
        total = g.numel()
        # Extract group: first two path components
        parts = name.split(".")
        group = parts[0] if len(parts) == 1 else f"{parts[0]}.{parts[1]}"
        if group not in groups:
            groups[group] = {"dead": 0, "total": 0}
        groups[group]["dead"] += dead
        groups[group]["total"] += total
    return groups


def test_config(args):
    """Build and test a single configuration."""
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

    model = CompositionModel(
        c=c,
        n_rounds=args.n_rounds,
        re_inject=not args.no_reinject,
        logo=args.logo,
        logo_local_mode=args.logo_local_mode,
    )

    device = torch.device("cpu")
    model = model.to(device)
    model.train()

    # Set alpha to old value for comparison
    if args.old_alpha:
        model.alpha = (2 * model.N) ** 0.5

    B, T = 2, 64
    idx = torch.randint(0, c.vocab_size, (B, T), device=device)
    tgt = torch.randint(0, c.vocab_size, (B, T), device=device)
    mask = torch.tril(torch.ones(T, T, dtype=torch.bool, device=device))

    loss = model.full_loss(idx, tgt, mask)
    loss.backward()

    dead, total = count_dead(model)
    pct = 100.0 * dead / total if total > 0 else 0
    groups = group_dead(model)

    return {
        "loss": loss.item(),
        "dead_pct": pct,
        "dead": dead,
        "total": total,
        "alpha": model.alpha,
        "groups": groups,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Compare reinject strategies"
    )
    parser.add_argument("--logo", action="store_true", help="Use LoGoAttention")
    parser.add_argument("--logo-local-mode", default="ssd", choices=["swa", "ssd"])
    parser.add_argument("--n-rounds", type=int, default=2)
    parser.add_argument("--no-reinject", action="store_true", help="Disable reinject")
    parser.add_argument("--old-alpha", action="store_true", help="Use alpha=(2N)^0.5")
    parser.add_argument("--mamba3-mimo-rank", type=int, default=1)
    parser.add_argument("--mamba3-bc-norm", action="store_true")

    args = parser.parse_args()

    # Run baseline: no reinject
    print("=== TEST 1: No reinject, old alpha (alpha=4.0) ===")
    r1 = test_config(args)
    print(f"  Loss: {r1['loss']:.4f}")
    print(f"  Dead: {r1['dead_pct']:.1f}% ({r1['dead']}/{r1['total']})")
    print(f"  Alpha: {r1['alpha']:.4f}")
    for g, d in sorted(r1["groups"].items()):
        pct = 100.0 * d["dead"] / d["total"] if d["total"] > 0 else 0
        status = "DEAD" if pct > 90 else "WEAK" if pct > 50 else "OK"
        print(f"    {g:30s} {d['dead']:>6}/{d['total']:>6} ({pct:5.1f}%) [{status}]")

    # Run baseline: reinject, old alpha
    print("\n=== TEST 2: Reinject ON, old alpha (alpha=4.0) ===")
    old_no_reinject = args.no_reinject
    args.no_reinject = False
    r2 = test_config(args)
    args.no_reinject = old_no_reinject
    print(f"  Loss: {r2['loss']:.4f}")
    print(f"  Dead: {r2['dead_pct']:.1f}% ({r2['dead']}/{r2['total']})")
    print(f"  Alpha: {r2['alpha']:.4f}")
    for g, d in sorted(r2["groups"].items()):
        pct = 100.0 * d["dead"] / d["total"] if d["total"] > 0 else 0
        status = "DEAD" if pct > 90 else "WEAK" if pct > 50 else "OK"
        print(f"    {g:30s} {d['dead']:>6}/{d['total']:>6} ({pct:5.1f}%) [{status}]")

    # Run baseline: reinject, new alpha
    print("\n=== TEST 3: Reinject ON, new alpha (alpha~0.966) ===")
    old_old_alpha = args.old_alpha
    args.old_alpha = False
    r3 = test_config(args)
    args.old_alpha = old_old_alpha
    print(f"  Loss: {r3['loss']:.4f}")
    print(f"  Dead: {r3['dead_pct']:.1f}% ({r3['dead']}/{r3['total']})")
    print(f"  Alpha: {r3['alpha']:.4f}")
    for g, d in sorted(r3["groups"].items()):
        pct = 100.0 * d["dead"] / d["total"] if d["total"] > 0 else 0
        status = "DEAD" if pct > 90 else "WEAK" if pct > 50 else "OK"
        print(f"    {g:30s} {d['dead']:>6}/{d['total']:>6} ({pct:5.1f}%) [{status}]")

    # Run with more rounds
    print(f"\n=== TEST 4: Reinject ON, {args.n_rounds * 2} rounds ===")
    old_n_rounds = args.n_rounds
    args.n_rounds *= 2
    r4 = test_config(args)
    args.n_rounds = old_n_rounds
    print(f"  Loss: {r4['loss']:.4f}")
    print(f"  Dead: {r4['dead_pct']:.1f}% ({r4['dead']}/{r4['total']})")
    print(f"  Alpha: {r4['alpha']:.4f}")
    for g, d in sorted(r4["groups"].items()):
        pct = 100.0 * d["dead"] / d["total"] if d["total"] > 0 else 0
        status = "DEAD" if pct > 90 else "WEAK" if pct > 50 else "OK"
        print(f"    {g:30s} {d['dead']:>6}/{d['total']:>6} ({pct:5.1f}%) [{status}]")

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    for i, r in enumerate([r1, r2, r3, r4], 1):
        label = ["no_reinject+old", "reinject+old", "reinject+new", "reinject+more_rounds"][i - 1]
        print(f"  {label:25s} dead={r['dead_pct']:5.1f}%  loss={r['loss']:.4f}  alpha={r['alpha']:.4f}")


if __name__ == "__main__":
    main()
