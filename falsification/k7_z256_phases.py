#!/usr/bin/env python3
"""K7: Z256 phases with straight-through estimator — 8-bit quantized phases.

Tests whether 8-bit quantized phases with STE are within 0.03 bpb of float phases.
From §12 H4, §14 K11.

From the plan:
  - Train looped model with Z256 phases + STE, compare to float phases
  - Expected: Within 0.03 bpb of float phases
  - Kill criterion: Gap >0.05 bpb

Usage:
    uv run python falsification/k7_z256_phases.py
"""

from __future__ import annotations


# Set threading BEFORE importing torch
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import math
import random
import sys
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F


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
# Z256 phase quantization with straight-through estimator
# ---------------------------------------------------------------------------

class Z256Quantize(torch.autograd.Function):
    """Straight-through estimator for Z256 phase quantization.

    Forward: quantize angle to 8-bit (256 levels)
    Backward: pass gradient through unchanged (straight-through)
    """

    @staticmethod
    def forward(ctx, angle: torch.Tensor) -> torch.Tensor:
        """Quantize angle to Z256: round to nearest of 256 levels."""
        # Map angle to [0, 256)
        levels = (angle / (2 * math.pi) * 256).round() % 256
        # Map back to angle
        quantized = levels / 256 * 2 * math.pi
        return quantized

    @staticmethod
    def backward(ctx, grad_output):
        # Straight-through: pass gradient unchanged
        return grad_output


def z256_quantize(angle: torch.Tensor) -> torch.Tensor:
    """Quantize angle to Z256 phase using STE."""
    return Z256Quantize.apply(angle)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class PhaseBlock(nn.Module):
    """Block with phase rotation (for looped model).

    Each token has a phase angle that gets rotated by a learned amount.
    The rotated phase modulates the output.
    """

    def __init__(self, d: int, use_z256: bool = False) -> None:
        super().__init__()
        self.d = d
        self.use_z256 = use_z256
        # Phase rotation amount per channel
        self.phase_rot = nn.Parameter(torch.randn(d) * 0.1)
        # Magnitude decay
        self.gamma = nn.Parameter(torch.tensor(0.95))
        # Input mixing
        self.input_proj = nn.Linear(d, d, bias=False)

    def forward(self, x: torch.Tensor, phases: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass.

        Args:
            x: Input [B, T, d].
            phases: Current phase angles [B, T, d].

        Returns:
            output: [B, T, d]
            new_phases: [B, T, d] updated phases
        """
        # Rotate phases
        if self.use_z256:
            quantized_rot = z256_quantize(self.phase_rot[None, None, :])
            new_phases = (phases + quantized_rot) % (2 * math.pi)
        else:
            new_phases = (phases + self.phase_rot[None, None, :]) % (2 * math.pi)

        # Phase-modulated output
        cos_phase = torch.cos(new_phases)
        sin_phase = torch.sin(new_phases)

        # Magnitude decay
        mag = self.gamma
        modulated = x * mag * cos_phase

        # Add input mixing
        output = modulated + self.input_proj(x)

        return output, new_phases


class LoopByteModel(nn.Module):
    """Simple looped byte model with phase rotation.

    Embedding -> phase blocks -> norm -> tied readout.
    """

    def __init__(self, d: int = 128, n_blocks: int = 3, use_z256: bool = False) -> None:
        super().__init__()
        self.d = d
        self.n_blocks = n_blocks
        self.use_z256 = use_z256
        self.embed = nn.Embedding(256, d)
        self.blocks = nn.ModuleList([
            PhaseBlock(d, use_z256=use_z256) for _ in range(n_blocks)
        ])
        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d ** -0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)  # [B, T, d]
        B, T, d = x.shape

        # Initialize phases
        phases = torch.zeros(B, T, d, device=x.device)

        for block in self.blocks:
            x, phases = block(x, phases)

        x = self.norm(x)
        logits = x @ self.readout_weight.t()  # [B, T, 256]
        return logits


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------

def run_k7() -> dict:
    """Run K7: Z256 phases with STE test.

    Returns:
        Results dict with float and Z256 bpb.
    """
    print("  Generating text...")
    raw = generate_text(2 * 1024 * 1024)  # 2 MB for speed
    train = raw[:len(raw) // 2]
    test = raw[len(raw) // 2:]

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    device = torch.device("cpu")
    train_tokens = train_tokens.to(device)
    test_tokens = test_tokens.to(device)

    seq_len = 32
    d_model = 128
    n_blocks = 3

    results = {}

    for name, use_z256 in [("float32", False), ("Z256", True)]:
        print(f"\n  [1/2] Training {name} model...")
        t0 = time.time()

        model = LoopByteModel(d=d_model, n_blocks=n_blocks, use_z256=use_z256).to(device)
        optimizer = torch.optim.Adam(model.parameters(), lr=0.003)

        train_sub = train_tokens[:10000]

        for epoch in range(3):
            total_loss = 0.0
            num_batches = 0
            for start in range(0, len(train_sub) - seq_len, seq_len):
                x = train_sub[start:start + seq_len].unsqueeze(0)
                y = train_sub[start + 1:start + seq_len + 1].unsqueeze(0)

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
            x = test_tokens[start:start + seq_len].unsqueeze(0)
            y = test_tokens[start + 1:start + seq_len + 1].unsqueeze(0)

            with torch.no_grad():
                logits = model(x)
                probs = F.softmax(logits, dim=-1)
                for t in range(seq_len):
                    p = probs[0, t, y[0, t]].item()
                    total_lp += math.log(max(p, 1e-30))
                    tokens += 1

        bpb = -total_lp / (tokens * math.log(2))
        elapsed = time.time() - t0
        results[name] = {"bpb": bpb, "tokens": tokens, "elapsed_s": elapsed}
        print(f"    {name:>8s}: bpb = {bpb:.4f} ({elapsed:.1f}s)")

    gap = abs(results["Z256"]["bpb"] - results["float32"]["bpb"])

    return {**results, "gap": gap}


def main() -> None:
    print("=" * 70)
    print("K7: Z256 phases with straight-through estimator")
    print("=" * 70)

    t0 = time.time()
    results = run_k7()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Float32 bpb:  {results['float32']['bpb']:.4f}")
    print(f"  Z256 bpb:     {results['Z256']['bpb']:.4f}")
    print(f"  Gap:          {results['gap']:.4f}")
    print(f"  Time:         {elapsed:.1f}s")

    # Kill criterion: gap >0.05 bpb
    kill = results["gap"] > 0.05

    print(f"\n  Kill criterion (gap >0.05 bpb): {'PASS' if not kill else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k7_z256_phases.json"

    output = {
        "test": "k7_z256_phases",
        "description": "Z256 phases with straight-through estimator",
        "float32_bpb": results["float32"]["bpb"],
        "z256_bpb": results["Z256"]["bpb"],
        "gap": results["gap"],
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — Z256 gap is {results['gap']:.4f} bpb (> 0.05).")
        print("  The integer algebra claim fails for training.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Z256 gap is {results['gap']:.4f} bpb (<= 0.05).")
        sys.exit(0)


if __name__ == "__main__":
    main()
