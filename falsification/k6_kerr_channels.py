#!/usr/bin/env python3
"""K6: Kerr channels — complex exponential phase rotation.

From the plan (§12 H5):
  Replace the MLP of a small looped byte model with Kerr channel mixing.
  h = γ · exp(i(ω + κ·amp(h)²)) · h + Bx

  The key insight: the phase is ω + κ·amp², where amp is the magnitude
  of the hidden state. This creates a nonlinear phase shift that depends
  on the signal strength — like a Kerr medium in optics.

  Compare at equal parameter count. Expected: within 0.05 bpb at 30%
  fewer parameters. Kill: gap >0.1 bpb.

Usage:
    uv run python falsification/k6_kerr_channels.py
"""

from __future__ import annotations

import os
import sys

# Ensure project root is on path for falsification.threading_utils import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import math
import random
import sys
import time
from pathlib import Path

# Set threading BEFORE importing torch
from falsification.threading_utils import setup_threading
setup_threading(12)

import torch
import torch.nn as nn
import torch.nn.functional as F

# Set PyTorch thread count
from falsification.threading_utils import set_torch_threads
set_torch_threads(12)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def generate_text(size: int) -> bytes:
    """Generate synthetic text for testing."""
    random.seed(42)
    text = (
        "The quick brown fox jumps over the lazy dog. A journey of a "
        "thousand miles begins with a single step. Knowledge is power, "
        "but wisdom is knowing how to use it. The sky is blue because "
        "of Rayleigh scattering. Water boils at one hundred degrees at "
        "sea level. The earth orbits the sun once every three hundred "
        "sixty five days. The moon reflects sunlight in a periodic cycle. "
        "Stars burn hydrogen in their cores through nuclear fusion. "
        "The ocean covers most of the earth surface. "
    ) * 500
    return text[:size].encode("utf-8")


# ---------------------------------------------------------------------------
# Kerr channel layer — complex exponential phase rotation
# ---------------------------------------------------------------------------

class KerrChannel(nn.Module):
    """Kerr channel: h = γ · exp(i(ω + κ·amp(h)²)) · h + Bx.

    The state is complex-valued. The phase is ω + κ·amp², where amp
    is the magnitude of the hidden state. This creates intensity-dependent
    phase rotation (like optical Kerr effect).

    Parameters:
        omega: Base phase per channel [d]
        kappa: Nonlinear coefficient per channel [d]
        gamma: Decay factor per channel [d]
        B: Input projection [d_in, d]
    """

    def __init__(self, d_in: int, d_out: int):
        super().__init__()
        self.d_in = d_in
        self.d_out = d_out

        # Complex state: real and imaginary parts
        # We store as separate real tensors for simplicity
        self.omega = nn.Parameter(torch.randn(d_out) * 0.1)
        self.kappa = nn.Parameter(torch.randn(d_out) * 0.01)
        self.gamma = nn.Parameter(torch.ones(d_out) * 0.95)

        # Input projection (real -> complex via two projections)
        self.B_real = nn.Linear(d_in, d_out, bias=False)
        self.B_imag = nn.Linear(d_in, d_out, bias=False)

    def forward(self, h_real: torch.Tensor, h_imag: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass with complex Kerr dynamics.

        Args:
            h_real: Real part of hidden state [B, T, d]
            h_imag: Imaginary part of hidden state [B, T, d]

        Returns:
            new_h_real: [B, T, d]
            new_h_imag: [B, T, d]
        """
        # Compute amplitude squared
        amp_sq = h_real**2 + h_imag**2

        # Phase = ω + κ·amp²
        phase = self.omega[None, None, :] + self.kappa[None, None, :] * amp_sq

        # Complex exponential: exp(i·phase) = cos(phase) + i·sin(phase)
        cos_phase = torch.cos(phase)
        sin_phase = torch.sin(phase)

        # Complex multiplication: γ · exp(i·phase) · h
        # (a + bi)(c + di) = (ac - bd) + (ad + bc)i
        new_h_real = self.gamma[None, None, :] * (
            h_real * cos_phase - h_imag * sin_phase
        )
        new_h_imag = self.gamma[None, None, :] * (
            h_real * sin_phase + h_imag * cos_phase
        )

        return new_h_real, new_h_imag


class KerrLoopModel(nn.Module):
    """Looped byte model with Kerr channel mixing.

    Embedding -> Kerr channels -> norm -> tied readout.
    The hidden state is complex-valued (real + imaginary parts).
    """

    def __init__(self, d: int = 128, n_blocks: int = 3):
        super().__init__()
        self.d = d
        self.n_blocks = n_blocks
        self.embed = nn.Embedding(256, d)

        # Kerr channels
        self.kerr_blocks = nn.ModuleList([KerrChannel(d, d) for _ in range(n_blocks)])

        # Input projection for residual
        self.input_proj = nn.ModuleList([
            nn.Linear(d, d, bias=False) for _ in range(n_blocks)
        ])

        self.norm = nn.LayerNorm(2 * d)  # Concatenate real + imag
        self.readout_weight = nn.Parameter(torch.randn(256, 2 * d) * ((2 * d) ** -0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)  # [B, T, d]
        B, T, d = x.shape

        # Initialize complex state (real + imaginary)
        h_real = x
        h_imag = torch.zeros_like(x)

        for kerr, proj in zip(self.kerr_blocks, self.input_proj):
            # Kerr dynamics
            h_real, h_imag = kerr(h_real, h_imag)

            # Add input projection (residual)
            h_real = h_real + proj(x)

        # Concatenate real and imaginary for readout
        h_concat = torch.cat([h_real, h_imag], dim=-1)  # [B, T, 2d]
        h_concat = self.norm(h_concat)

        logits = h_concat @ self.readout_weight.t()  # [B, T, 256]
        return logits


class MLPBaseline(nn.Module):
    """MLP baseline for comparison (same parameter budget)."""

    def __init__(self, d: int = 128, n_blocks: int = 3):
        super().__init__()
        self.d = d
        self.n_blocks = n_blocks
        self.embed = nn.Embedding(256, d)

        # MLP blocks (hidden layer + activation)
        self.mlp_blocks = nn.ModuleList([
            nn.Sequential(
                nn.Linear(d, d * 2),
                nn.GELU(),
                nn.Linear(d * 2, d),
            )
            for _ in range(n_blocks)
        ])

        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d**-0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)  # [B, T, d]

        for mlp in self.mlp_blocks:
            x = x + mlp(x)  # Residual

        x = self.norm(x)
        logits = x @ self.readout_weight.t()
        return logits


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------

def train_and_eval(
    model: nn.Module,
    train_tokens: torch.Tensor,
    test_tokens: torch.Tensor,
    seq_len: int = 32,
    epochs: int = 3,
    lr: float = 0.003,
) -> dict:
    """Train model and evaluate bpb."""
    device = next(model.parameters()).device
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    train_sub = train_tokens[:10000]

    for epoch in range(epochs):
        total_loss = 0.0
        num_batches = 0
        for start in range(0, len(train_sub) - seq_len, seq_len):
            x = train_sub[start : start + seq_len].unsqueeze(0)
            y = train_sub[start + 1 : start + seq_len + 1].unsqueeze(0)

            optimizer.zero_grad()
            logits = model(x)
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            num_batches += 1

    # Evaluate
    total_lp = 0.0
    tokens = 0
    for start in range(0, len(test_tokens) - seq_len, seq_len):
        x = test_tokens[start : start + seq_len].unsqueeze(0)
        y = test_tokens[start + 1 : start + seq_len + 1].unsqueeze(0)

        with torch.no_grad():
            logits = model(x)
            probs = F.softmax(logits, dim=-1)
            for t in range(seq_len):
                p = probs[0, t, y[0, t]].item()
                total_lp += math.log(max(p, 1e-30))
                tokens += 1

    bpb = -total_lp / (tokens * math.log(2))
    return {"bpb": bpb, "tokens": tokens}


def run_k6() -> dict:
    """Run K6: Kerr channels test.

    Returns:
        Results dict with Kerr and MLP bpb, parameter counts.
    """
    print("  Generating text...")
    raw = generate_text(2 * 1024 * 1024)  # 2 MB
    train = raw[: len(raw) // 2]
    test = raw[len(raw) // 2 :]

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    device = torch.device("cpu")
    train_tokens = train_tokens.to(device)
    test_tokens = test_tokens.to(device)

    d_model = 128
    n_blocks = 3

    results = {}

    # Train Kerr model
    print("\n  Training Kerr model...")
    t0 = time.time()
    kerr_model = KerrLoopModel(d=d_model, n_blocks=n_blocks).to(device)
    kerr_params = sum(p.numel() for p in kerr_model.parameters())
    print(f"    Kerr params: {kerr_params:,}")

    kerr_results = train_and_eval(kerr_model, train_tokens, test_tokens)
    kerr_elapsed = time.time() - t0
    print(f"    Kerr bpb = {kerr_results['bpb']:.4f} ({kerr_elapsed:.1f}s)")

    # Train MLP baseline
    print("\n  Training MLP baseline...")
    t0 = time.time()
    mlp_model = MLPBaseline(d=d_model, n_blocks=n_blocks).to(device)
    mlp_params = sum(p.numel() for p in mlp_model.parameters())
    print(f"    MLP params: {mlp_params:,}")

    mlp_results = train_and_eval(mlp_model, train_tokens, test_tokens)
    mlp_elapsed = time.time() - t0
    print(f"    MLP bpb = {mlp_results['bpb']:.4f} ({mlp_elapsed:.1f}s)")

    gap = abs(kerr_results["bpb"] - mlp_results["bpb"])
    param_ratio = kerr_params / mlp_params

    return {
        **results,
        "kerr": {**kerr_results, "n_params": kerr_params, "elapsed_s": kerr_elapsed},
        "mlp": {**mlp_results, "n_params": mlp_params, "elapsed_s": mlp_elapsed},
        "gap": gap,
        "param_ratio": param_ratio,
    }


def main() -> None:
    print("=" * 70)
    print("K6: Kerr channels — complex exponential phase rotation")
    print("=" * 70)

    t0 = time.time()
    results = run_k6()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Kerr bpb:  {results['kerr']['bpb']:.4f} ({results['kerr']['n_params']:,} params)")
    print(f"  MLP bpb:   {results['mlp']['bpb']:.4f} ({results['mlp']['n_params']:,} params)")
    print(f"  Gap:       {results['gap']:.4f}")
    print(f"  Param ratio (Kerr/MLP): {results['param_ratio']:.2f}")
    print(f"  Time: {elapsed:.1f}s")

    # Kill criterion: gap >0.1 bpb
    kill = results["gap"] > 0.1

    print(f"\n  Kill criterion (gap >0.1 bpb): {'PASS' if not kill else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k6_kerr_channels.json"

    output = {
        "test": "k6_kerr_channels",
        "description": "Kerr channels — complex exponential phase rotation",
        "kerr_bpb": results["kerr"]["bpb"],
        "kerr_params": results["kerr"]["n_params"],
        "mlp_bpb": results["mlp"]["bpb"],
        "mlp_params": results["mlp"]["n_params"],
        "gap": results["gap"],
        "param_ratio": results["param_ratio"],
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — Kerr channels are {results['gap']:.4f} bpb worse than MLP (> 0.1).")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Kerr channels are within {results['gap']:.4f} bpb of MLP.")
        sys.exit(0)


if __name__ == "__main__":
    main()